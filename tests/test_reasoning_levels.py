"""v1.51: more reasoning only where one request decides much (the draft, the repair after a round without
progress). The provider measured 2026-11-30 (scripts/probe_reasoning.py): low ~1 040 reasoning tokens,
medium ~1 750, high ~1 760 on the same problem."""

import asyncio
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import unittest

from infrastructure.runtime.config import ModelSettings, load_profile
from infrastructure.runtime.model import OpenAIModel

PROFILE = Path(__file__).resolve().parents[1] / 'profiles' / 'arcbench-app' / 'config.yaml'


class ReasoningSettingsTests(unittest.TestCase):
    def test_the_shipped_profile_reasons_high_in_three_places_and_the_environment_overrides(self):
        profile = load_profile(PROFILE, environment={})
        self.assertEqual((profile.draft_reasoning, profile.repair_reasoning, profile.acceptance.review_reasoning),
            ('high', 'high', 'high'))
        self.assertEqual((profile.llm.reasoning, profile.acceptance.test_reasoning), ('low', 'inherit'))
        profile = load_profile(PROFILE, environment={'DRAFT_REASONING': 'medium', 'REPAIR_REASONING': 'Medium',
            'REVIEW_REASONING': 'inherit'})
        self.assertEqual((profile.draft_reasoning, profile.repair_reasoning, profile.acceptance.review_reasoning),
            ('medium', 'medium', 'inherit'))
        with self.assertRaises(ValueError):
            load_profile(PROFILE, environment={'DRAFT_REASONING': 'very high'})


class ReasoningModelsTests(unittest.IsolatedAsyncioTestCase):
    def agent(self, review='inherit', **changes):
        from infrastructure.application_agent import ApplicationAgent
        base = load_profile(PROFILE, environment={'DRAFT_REASONING': 'inherit', 'REPAIR_REASONING': 'inherit'})
        profile = replace(base, llm=ModelSettings(api_key='test-only'),
            acceptance=replace(base.acceptance, review_reasoning=review), **changes)
        lead = OpenAIModel(profile.llm)
        agent = ApplicationAgent.__new__(ApplicationAgent)
        agent.profile, agent._repair_model, agent._review_model, agent._test_model = profile, None, None, None
        agent.loop = SimpleNamespace(model=lead, budget=None)
        agent.tools = None
        return agent, lead

    async def test_the_draft_client_takes_the_draft_reasoning(self):
        from infrastructure.runtime.draft import DraftWriter
        agent, lead = self.agent(draft_reasoning='medium')
        writer = DraftWriter(agent)
        self.assertEqual(writer.model.settings.reasoning, 'medium')
        self.assertGreater(writer.model.settings.max_output_tokens, 0)
        await writer.model.aclose()
        agent, lead = self.agent()
        writer = DraftWriter(agent)
        self.assertEqual(writer.model.settings.reasoning, 'low')            # inherit
        await asyncio.gather(writer.model.aclose(), lead.aclose())

    async def test_a_repair_model_exists_only_when_its_reasoning_differs(self):
        agent, lead = self.agent(repair_reasoning='medium')
        model = agent.repair_model()
        self.assertEqual(model.settings.reasoning, 'medium')
        self.assertIs(agent.repair_model(), model)                           # One client for the run.
        await model.aclose()
        for setting in ('inherit', 'low'):
            agent, other = self.agent(repair_reasoning=setting)
            self.assertIsNone(agent.repair_model())
            await other.aclose()
        await lead.aclose()

    async def test_reviews_get_their_own_model_and_generation_keeps_the_tests_model(self):
        agent, lead = self.agent(review='high')
        review = agent.review_model()
        self.assertIsNot(review, agent.test_model())
        self.assertIs(agent.test_model(), lead)                              # Generation: inherit, the lead's.
        self.assertEqual(review.settings.reasoning, 'high')
        await review.aclose()
        agent, other = self.agent(review='inherit')
        self.assertIs(agent.review_model(), agent.test_model())
        await asyncio.gather(lead.aclose(), other.aclose())


class TypecheckAfterEditsTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_code_edit_gets_the_hosts_typecheck_once_per_response(self):
        import json
        from tempfile import TemporaryDirectory
        from infrastructure.runtime.messages import ModelResponse
        from infrastructure.runtime.model import ScriptedModel
        from tests.verification_support import call, make_agent, tools
        with TemporaryDirectory() as tmp:
            responses = [
                tools(call('write_files', 'w1', files=[{'path': 'frontend/src/A.tsx', 'content': 'export const a = 1;\n'},
                    {'path': 'frontend/src/B.tsx', 'content': 'export const b = 2;\n'}]),
                    call('read_file', 'r1', path='package.json')),
                tools(call('write_file', 'w2', path='NOTES.md', content='notes\n')),
                ModelResponse('done')]
            agent, _, _ = make_agent(Path(tmp), ScriptedModel(responses), typecheck_after_edits=True)
            runs = []

            async def typecheck(kind, *args, **kwargs):
                runs.append(kind)
                return {'status': 'failed', 'summary': {'projects': [{'project': 'frontend/tsconfig.json',
                    'status': 'failed', 'output_tail': "src/A.tsx(1,1): error TS2307: Cannot find module './x'"}]}}
            agent.tools.checks.run = typecheck
            await agent.loop.run('Task')
            results = [json.loads(m.content) for m in agent.state.messages if m.role == 'tool']
            self.assertEqual(runs, ['typecheck'])                            # Once, after the response's last call.
            self.assertNotIn('typecheck', results[0]['result'])               # The write itself.
            self.assertIn('TS2307', json.dumps(results[1]['result']['typecheck']))   # The response's last result.
            self.assertNotIn('typecheck', json.dumps(results[2]))            # A Markdown edit is not compiled.


if __name__ == '__main__':
    unittest.main()
