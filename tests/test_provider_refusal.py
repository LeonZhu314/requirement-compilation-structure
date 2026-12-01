"""A provider 400 states its reason (without secrets) and the conversation is compacted and sent once more."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import httpx
from openai import AsyncOpenAI

from infrastructure.runtime.config import ModelSettings
from infrastructure.runtime.messages import Message, ModelResponse, ToolCall, ToolResult
from infrastructure.runtime.model import OpenAIModel, ProviderError, ScriptedModel
from tests.verification_support import make_agent


class ReasonTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_refusal_says_why_without_the_key(self):
        sdk = AsyncOpenAI(api_key='ak_secretsecret123', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(lambda request: httpx.Response(400, json={
                'error': {'message': 'Invalid tool_call id in messages[12]; key ak_secretsecret123 at https://x.y/z'}}))))
        model = OpenAIModel(ModelSettings(api_key='ak_secretsecret123'), client=sdk)
        try:
            with self.assertRaises(ProviderError) as caught:
                await model.respond([Message('user', 'Task')], [])
            text = str(caught.exception)
            self.assertEqual(caught.exception.status, 400)
            self.assertIn('Invalid tool_call id in messages[12]', text)
            self.assertNotIn('ak_secretsecret123', text)
            self.assertNotIn('https://x.y', text)
        finally:
            await model.aclose()


class TransientTests(unittest.IsolatedAsyncioTestCase):
    async def test_an_upstream_network_failure_reported_as_400_is_retried(self):
        calls = []

        def handle(request):
            calls.append(request)
            if len(calls) == 1:
                return httpx.Response(400, json={'error': {'message': 'Upstream HTTP 400: Post "https://u/v": read tcp '
                    '1.2.3.4:5->6.7.8.9:443: read: connection reset by peer'}})
            return httpx.Response(200, json={'id': 'r', 'object': 'chat.completion', 'created': 0, 'model': 'm',
                'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': 'ok'}}]})
        sdk = AsyncOpenAI(api_key='test-only', base_url='https://mock.invalid/v1', max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)))
        model = OpenAIModel(ModelSettings(max_retries=2), client=sdk)
        try:
            result = await model.respond([Message('user', 'Task')], [])
            self.assertEqual(result.content, 'ok')
            self.assertEqual(len(calls), 2)
        finally:
            await model.aclose()


class Refusing(ScriptedModel):
    """Refuses the first request with a 400, as a provider refusing the conversation."""
    def __init__(self, responses, refusals=1):
        super().__init__(responses)
        self.refusals = refusals

    async def respond(self, messages, tools):
        if self.refusals:
            self.refusals -= 1
            self.requests.append(None)
            raise ProviderError('BadRequestError (status=400, attempts=1): invalid messages', 400)
        return await super().respond(messages, tools)


class RecoveryTests(unittest.IsolatedAsyncioTestCase):
    def history(self, agent):
        for index in range(12):
            call = ToolCall(f'c{index}', 'read_file', '{"path":"app.ts"}')
            agent.state.messages += [Message('assistant', tool_calls=(call,)), ToolResult(call.id, call.name, 'x' * 3000).message()]

    async def test_a_refused_conversation_is_compacted_and_sent_once_more(self):
        with TemporaryDirectory() as tmp:
            model = Refusing([ModelResponse('done')])
            agent, _, _ = make_agent(Path(tmp), model)
            try:
                self.history(agent)
                before = len(agent.state.messages)
                result = await agent.loop.run('Continue.')
                self.assertEqual(result.status, 'proposed')
                self.assertLess(len(agent.state.messages), before)               # Compacted before the retry.
                self.assertTrue(any(event.kind == 'provider_refused' for event in agent.loop.events))
            finally:
                await agent.aclose()

    async def test_a_second_refusal_ends_the_turn(self):
        with TemporaryDirectory() as tmp:
            model = Refusing([ModelResponse('done')], refusals=2)
            agent, _, _ = make_agent(Path(tmp), model)
            try:
                self.history(agent)
                result = await agent.loop.run('Continue.')
                self.assertEqual(result.status, 'provider_error')
            finally:
                await agent.aclose()


if __name__ == '__main__':
    unittest.main()
