import asyncio
import json
import unittest

import httpx
from openai import AsyncOpenAI

from infrastructure.runtime.config import ModelSettings, load_profile
from infrastructure.runtime.messages import Message, ModelResponse, ToolCall, Usage
from infrastructure.runtime.model import OpenAIModel, ProviderError, ScriptedModel
from infrastructure.runtime.probe import probe


class ModelTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_sdk_native_protocol_and_reasoning_replay_with_mock_http(self):
        requests = []
        def handle(request):
            requests.append(json.loads(request.content))
            return httpx.Response(200, json={'id': 'response', 'object': 'chat.completion', 'created': 0,
                'model': 'deepseek-flash', 'choices': [{'index': 0, 'finish_reason': 'tool_calls',
                    'message': {'role': 'assistant', 'content': None, 'reasoning_content': 'retained reasoning',
                        'tool_calls': [{'id': 'call', 'type': 'function',
                            'function': {'name': 'read_file', 'arguments': '{"path":"app.ts"}'}}]}}],
                'usage': {'prompt_tokens': 10, 'completion_tokens': 5, 'total_tokens': 15,
                    'prompt_tokens_details': {'cached_tokens': 4}, 'completion_tokens_details': {'reasoning_tokens': 2}}})
        sdk = AsyncOpenAI(api_key='test-only', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)))
        model = OpenAIModel(ModelSettings(), client=sdk)
        try:
            schema = [{'type': 'function', 'function': {'name': 'read_file', 'parameters': {'type': 'object'}}}]
            result = await model.respond([Message('user', 'Inspect')], schema)
            await model.respond([result.message(), Message('tool', '{}', tool_call_id='call')], schema)
            self.assertEqual(result.usage, Usage(10, 5, 4, 2))
            self.assertEqual(requests[1]['messages'][0]['reasoning_content'], 'retained reasoning')
            self.assertEqual(requests[0]['tools'], schema)
            self.assertEqual(requests[0]['tool_choice'], 'auto')
            self.assertFalse(requests[0]['stream'])
            self.assertNotIn('response_format', requests[0])
        finally:
            await model.aclose()
        self.assertTrue(sdk.is_closed())

    async def test_provider_error_does_not_echo_response_secrets(self):
        sdk = AsyncOpenAI(api_key='secret-key', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(lambda req:
                httpx.Response(401, json={'error': {'message': 'secret-key', 'type': 'auth'}}))))
        model = OpenAIModel(ModelSettings(), client=sdk)
        try:
            with self.assertRaises(ProviderError) as caught:
                await model.respond([Message('user', 'Task')], [])
            self.assertIn('401', str(caught.exception))
            self.assertNotIn('secret-key', str(caught.exception))
        finally:
            await model.aclose()

    async def test_stuck_request_is_abandoned_at_the_deadline_and_retried(self):
        calls = []
        async def handle(request):
            calls.append(request)
            if len(calls) == 1:
                await asyncio.sleep(60)  # A relay that never finishes the response.
            return httpx.Response(200, json={'id': 'r', 'object': 'chat.completion', 'created': 0, 'model': 'm',
                'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': 'done'}}]})
        sdk = AsyncOpenAI(api_key='test-only', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)))
        model = OpenAIModel(ModelSettings(timeout_seconds=0.2, max_retries=1), client=sdk)
        try:
            result = await asyncio.wait_for(model.respond([Message('user', 'Task')], []), 10)
            self.assertEqual(result.content, 'done')
            self.assertEqual(len(calls), 2)
            self.assertEqual(result.usage.retries, 1)
        finally:
            await model.aclose()

    async def test_a_rate_limit_is_waited_out_beyond_the_ordinary_retries(self):
        from infrastructure.runtime import model as module
        calls = []
        def handle(request):
            calls.append(request)
            if len(calls) <= 2:
                return httpx.Response(429, headers={'retry-after': '0'}, json={'error': {'message': 'slow down'}})
            return httpx.Response(200, json={'id': 'r', 'object': 'chat.completion', 'created': 0, 'model': 'm',
                'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': 'done'}}]})
        sdk = AsyncOpenAI(api_key='test-only', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)))
        model = OpenAIModel(ModelSettings(max_retries=0), client=sdk)
        try:
            result = await asyncio.wait_for(model.respond([Message('user', 'Task')], []), 10)
            self.assertEqual(result.content, 'done')
            self.assertEqual(len(calls), 3)                     # Two 429 waited out although max_retries is 0.
        finally:
            await model.aclose()
        calls.clear()
        saved = module.RATE_LIMIT_WAITS
        module.RATE_LIMIT_WAITS = (0.01, 0.01)
        sdk = AsyncOpenAI(api_key='test-only', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(
                lambda request: calls.append(request) or httpx.Response(429, json={'error': {'message': 'no'}}))))
        model = OpenAIModel(ModelSettings(max_retries=0), client=sdk)
        try:
            with self.assertRaises(ProviderError) as caught:
                await asyncio.wait_for(model.respond([Message('user', 'Task')], []), 10)
            self.assertIn('429', str(caught.exception))
            self.assertEqual(len(calls), 3)                     # The waits are bounded: then the run is told.
        finally:
            module.RATE_LIMIT_WAITS = saved
            await model.aclose()

    async def test_deadline_without_retries_is_a_provider_error(self):
        async def handle(request):
            await asyncio.sleep(60)
        sdk = AsyncOpenAI(api_key='test-only', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)))
        model = OpenAIModel(ModelSettings(timeout_seconds=0.2, max_retries=0), client=sdk)
        try:
            with self.assertRaises(ProviderError) as caught:
                await asyncio.wait_for(model.respond([Message('user', 'Task')], []), 10)
            self.assertIn('DeadlineExceeded', str(caught.exception))
        finally:
            await model.aclose()

    async def test_probe_requires_native_call_and_result_replay(self):
        model = ScriptedModel([ModelResponse(tool_calls=(ToolCall('p', 'probe_echo',
            '{"value":"arc-probe"}'),), finish_reason='tool_calls'), ModelResponse('arc-probe')])
        result = await probe(load_profile(environment={}), model=model)
        self.assertEqual(result['native_tools'], 'verified')
        self.assertEqual(result['usage'], 'missing')
        self.assertEqual(model.requests[1][0][-1].role, 'tool')
        self.assertTrue(model.closed)

    async def test_text_claim_is_not_a_successful_probe(self):
        model = ScriptedModel([ModelResponse('I support native tools')])
        with self.assertRaises(ProviderError):
            await probe(load_profile(environment={}), model=model)
        self.assertTrue(model.closed)
