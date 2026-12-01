"""Native Chat Completions transport and a deterministic offline client."""

import asyncio
import random
import re
from collections import deque
from copy import deepcopy
from typing import Protocol

from openai import APIConnectionError, AsyncOpenAI, OpenAIError

from .messages import Message, ModelResponse, ToolCall, Usage


class ProviderError(RuntimeError):
    """Terminal transport or provider protocol error; never a file-repair observation."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def reason(error, secrets=()):
    """The provider's own explanation, without credentials or URLs (a 400 said nothing on a real run)."""
    body = getattr(error, 'body', None)
    text = body.get('message') or body.get('error') or '' if isinstance(body, dict) else ''
    if isinstance(text, dict):
        text = text.get('message') or ''
    text = str(text or getattr(error, 'message', '') or '')
    for secret in secrets:
        if secret:
            text = text.replace(secret, '[redacted]')
    text = re.sub(r'https?://\S+', '[url]', text)
    text = re.sub(r'\b(?:sk|ak|key)[-_][A-Za-z0-9_-]{8,}', '[redacted]', text)
    return ' '.join(text.split())[:300]


TRANSIENT = re.compile(r'upstream|connection reset|connection refused|timed? ?out|temporarily|EOF', re.IGNORECASE)


# Waits after a 429 (rate limit), on top of max_retries: about 8 minutes in all. Jitter keeps parallel requests
# (draft pages, test generation) from coming back together.
RATE_LIMIT_WAITS = (15, 30, 60, 120, 240)
MAX_RATE_LIMIT_WAIT = 300


def retry_after(error):
    """Seconds a 429 response asks to wait (Retry-After), if it says so."""
    headers = getattr(getattr(error, 'response', None), 'headers', None) or {}
    try:
        return max(0.0, float(headers.get('retry-after')))
    except (TypeError, ValueError):
        return None


def retryable(error):
    """Deadline, connection failures, throttling and server errors are retried; client errors are not, except a
    400 that only reports a network failure upstream (real run: "Upstream HTTP 400: ... connection reset by peer")."""
    if isinstance(error, (asyncio.TimeoutError, APIConnectionError)):
        return True
    status = getattr(error, 'status_code', None) or 0
    if status == 400 and TRANSIENT.search(reason(error)):
        return True
    return status in {408, 409, 429} or status >= 500


class ModelClient(Protocol):
    async def respond(self, messages: list[Message], tools: list[dict]) -> ModelResponse: ...
    async def aclose(self) -> None: ...


class ScriptedModel:
    """Scripted responses or callables, with captured requests for offline checks."""
    def __init__(self, responses):
        self.responses = deque(responses)
        self.requests = []
        self.closed = False

    async def respond(self, messages, tools):
        if self.closed:
            raise RuntimeError('Model is closed')
        self.requests.append(deepcopy((messages, tools)))
        if not self.responses:
            raise ProviderError('Script exhausted')
        response = self.responses.popleft()
        return response(messages, tools) if callable(response) else response

    async def aclose(self):
        self.closed = True


class OpenAIModel:
    def __init__(self, settings, *, client=None):
        self.settings = settings
        if client is None and not settings.api_key:
            raise ValueError('OPENAI_API_KEY is required to contact the provider')
        # Retries happen in respond(), each attempt under its own deadline.
        self.client = client or AsyncOpenAI(api_key=settings.api_key, base_url=settings.base_url,
            timeout=settings.timeout_seconds, max_retries=0)

    async def respond(self, messages, tools):
        cfg = self.settings
        arguments = {'model': cfg.model, 'messages': [m.to_wire() for m in messages],
            'stream': False, 'max_completion_tokens': cfg.max_output_tokens}
        if cfg.prompt_cache_key:
            arguments['prompt_cache_key'] = cfg.prompt_cache_key
        if tools:
            arguments.update(tools=tools, tool_choice='auto')
        reasoning = 'low' if cfg.reasoning == 'auto' else cfg.reasoning
        if reasoning != 'provider':
            if cfg.model.lower().startswith('deepseek'):
                arguments['extra_body'] = {'thinking': {'type': 'disabled' if reasoning == 'none' else 'enabled'}}
                if reasoning != 'none':
                    arguments['reasoning_effort'] = reasoning
            else:
                arguments['reasoning_effort'] = reasoning
        retries = throttled = 0
        while True:
            try:
                # The SDK timeout bounds each read, not the request: a relay that keeps the connection
                # open with blank lines left one real request waiting four hours. The deadline bounds
                # the whole attempt; a stuck attempt is abandoned and retried.
                raw_response = await asyncio.wait_for(
                    self.client.chat.completions.with_raw_response.create(**arguments), cfg.timeout_seconds)
                response = raw_response.parse()
                retries += getattr(raw_response, 'retries_taken', 0) or 0
                break
            except (asyncio.TimeoutError, OpenAIError) as error:
                status = getattr(error, 'status_code', None)
                if status == 429 and throttled < len(RATE_LIMIT_WAITS):
                    # A throttled provider recovers in minutes, not seconds: on Arcbench (v1.49) three attempts
                    # within 6 s ended a run at minute 6, while the draft's parallel requests were throttled.
                    wait = retry_after(error)
                    wait = RATE_LIMIT_WAITS[throttled] if wait is None else wait
                    throttled += 1
                    retries += 1
                    await asyncio.sleep(min(wait, MAX_RATE_LIMIT_WAIT) * random.uniform(1.0, 1.25))
                    continue
                if retryable(error) and retries - throttled < cfg.max_retries:
                    retries += 1
                    await asyncio.sleep(min(2 ** retries, 30))
                    continue
                # SDK exception text can contain credentials, URLs or response bodies.
                name = 'DeadlineExceeded' if isinstance(error, asyncio.TimeoutError) else type(error).__name__
                # Only a 400 explains the request itself; other bodies (401, 403...) may echo credentials.
                said = reason(error, (cfg.api_key, getattr(self.client, 'api_key', ''))) if status == 400 else ''
                raise ProviderError(f'{name} (status={status}, attempts={retries + 1})'
                    + (f': {said}' if said else '; check endpoint, credentials and native-tool support'),
                    status) from None
        try:
            choice = response.choices[0]
            message = choice.message
            calls = tuple(ToolCall(c.id, c.function.name, c.function.arguments) for c in message.tool_calls or ())
            raw = response.usage
            usage = Usage(raw.prompt_tokens, raw.completion_tokens,
                getattr(getattr(raw, 'prompt_tokens_details', None), 'cached_tokens', None),
                getattr(getattr(raw, 'completion_tokens_details', None), 'reasoning_tokens', None),
                retries) if raw else Usage(retries=retries)
            result = ModelResponse(message.content or '', calls,
                'refusal' if getattr(message, 'refusal', None) else choice.finish_reason,
                usage, getattr(message, 'reasoning_content', None))
            result.message()  # Validate identifiers before any tool can execute.
            return result
        except (AttributeError, IndexError, TypeError, ValueError):
            raise ProviderError('Invalid provider response: expected content or native function calls with unique ids') from None

    async def aclose(self):
        await self.client.close()
