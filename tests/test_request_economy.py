"""Fewer requests and a lighter prefix: batching reminder, source hints in the feedback, short descriptions."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from infrastructure.runtime.messages import ModelResponse
from infrastructure.runtime.model import ScriptedModel
from infrastructure.verification.driver import feedback, source_hints
from tests.verification_support import call, make_agent, tools


class SourceHintTests(unittest.TestCase):
    def test_the_lines_mentioning_the_missing_name_are_given(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'frontend/src/components').mkdir(parents=True)
            (root / 'frontend/src/components/Header.tsx').write_text(
                'export function Header() {\n  return <button>My Orders</button>;\n}\n', encoding='utf-8')
            (root / 'backend/src').mkdir(parents=True)
            (root / 'backend/src/app.ts').write_text('const x = 1;\n', encoding='utf-8')
            failure = {'stage': 'acceptance', 'covers': ['SCN-A'], 'title': 'SCN-A: t', 'page_alerts': [],
                'errors': ["  - waiting for getByRole('link', { name: 'Orders', exact: true })"]}
            hints = source_hints(failure, root)
            self.assertEqual(hints, ['frontend/src/components/Header.tsx:2: return <button>My Orders</button>;'])
            report = {'round': 2, 'clean_state': False, 'stage': 'acceptance', 'status': 'failed', 'failures': [failure],
                'disputed': [], 'stages': [], 'stopped_services': [], 'evidence': 'e'}
            self.assertIn('Header.tsx:2', feedback(report, repeated=False, remaining={}, workspace=root))
            self.assertEqual(source_hints(failure, None), [])


class SingleCallTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_run_of_single_call_responses_earns_one_reminder(self):
        from infrastructure.runtime.loop import SINGLE_STEPS
        with TemporaryDirectory() as tmp:
            reads = [tools(call('read_file', f'r{index}', path='package.json')) for index in range(SINGLE_STEPS + 1)]
            model = ScriptedModel([*reads, ModelResponse('done')])
            agent, _, _ = make_agent(Path(tmp), model)
            try:
                await agent.loop.run('Look around.')
                notices = [m.content for m in agent.state.messages if m.role == 'tool' and 'single tool call' in m.content]
                self.assertEqual(len(notices), 1)
                self.assertTrue(any(event.kind == 'single_calls' for event in agent.loop.events))
            finally:
                await agent.aclose()


class DescriptionTests(unittest.IsolatedAsyncioTestCase):
    async def test_reference_descriptions_are_shortened_in_the_task(self):
        from infrastructure.application_agent import DESCRIPTION_CHARS
        with TemporaryDirectory() as tmp:
            agent, _, _ = make_agent(Path(tmp), ScriptedModel([]))
            try:
                long_text = ' '.join(['word'] * 1000)

                async def describe(registry, identity, question=None):
                    return {'description': long_text}
                agent.catalog.images = {'IMG-1': ('reference/a.png', {'page': 'home'})}
                import infrastructure.runtime.images as images
                original = images.view_image
                images.view_image = describe
                try:
                    text = await agent.describe_references()
                finally:
                    images.view_image = original
                if text:  # Only when the profile describes reference images.
                    self.assertLess(len(text), DESCRIPTION_CHARS + 400)
                    self.assertIn('[...]', text)
            finally:
                await agent.aclose()


class ReasoningByKindTests(unittest.IsolatedAsyncioTestCase):
    async def test_usage_is_counted_by_kind_of_request_and_survives_a_resume(self):
        from infrastructure.runtime.messages import Usage
        from infrastructure.runtime.persistence import restore_session, session_payload
        with TemporaryDirectory() as tmp:
            agent, _, _ = make_agent(Path(tmp), ScriptedModel([]))
            try:
                budget = agent.loop.budget
                budget.record_usage(Usage(1000, 300, None, 200))
                budget.record_usage(Usage(2000, 100, None, 80), 'test_review')
                budget.record_usage(Usage(500, 50, None, None), 'test_review')
                kinds = budget.report()['reported_tokens']['by_kind']
                self.assertEqual(kinds['main'], {'requests': 1, 'input': 1000, 'output': 300, 'reasoning': 200})
                self.assertEqual(kinds['test_review'], {'requests': 2, 'input': 2500, 'output': 150, 'reasoning': 80})
                from scripts import analyze_run
                line = analyze_run.one_line(analyze_run.decompose({'budget': budget.report()}))
                self.assertIn('test_review: 2 req, out 150 (reasoning 80)', line)
                payload = session_payload(agent.state, budget, {}, {})
                budget.usage_by_kind = {}
                restore_session(payload, agent.state, budget)
                self.assertEqual(budget.usage_by_kind, kinds)
            finally:
                await agent.aclose()

    async def test_the_tests_get_their_own_reasoning_only_when_the_profile_says_so(self):
        from dataclasses import replace
        from infrastructure.runtime.model import OpenAIModel
        with TemporaryDirectory() as tmp:
            agent, _, _ = make_agent(Path(tmp), ScriptedModel([]))
            try:
                self.assertEqual(agent.profile.acceptance.test_reasoning, 'inherit')
                self.assertIs(agent.test_model(), agent.loop.model)               # Shipped profile: unchanged.
                agent.loop.model = OpenAIModel(replace(agent.profile.llm, api_key='k'))
                agent.profile = replace(agent.profile, llm=replace(agent.profile.llm, api_key='k'),
                    acceptance=replace(agent.profile.acceptance, test_reasoning='none'))
                tests_model = agent.test_model()
                self.assertIsNot(tests_model, agent.loop.model)
                self.assertEqual(tests_model.settings.reasoning, 'none')
                self.assertEqual(agent.loop.model.settings.reasoning, agent.profile.llm.reasoning)
                self.assertIs(agent.test_model(), tests_model)                    # Created once.
            finally:
                await agent.aclose()


class RepeatedLineTests(unittest.TestCase):
    def test_later_copies_of_a_long_line_are_shortened_and_the_first_stays_whole(self):
        from infrastructure.runtime.requirements import REPEAT_MARK, shorten_repeats
        long_line = 'Given the visitor searched Chengdu to Guangzhou on 2026-07-21 ' + 'x' * 100
        text = f'a:\n  - {long_line}\n  - short\n  - short\nb:\n    - {long_line}\n'
        shortened = shorten_repeats(text)
        self.assertEqual(shortened.count(long_line), 1)
        self.assertIn('    - ' + long_line[:48] + REPEAT_MARK, shortened)       # The copy keeps its indentation.
        self.assertEqual(shortened.count('short'), 2)                           # Short lines are never touched.
        self.assertEqual(shorten_repeats('no repeats\n'), 'no repeats\n')

    def test_the_inline_requirements_carry_the_shortened_text_and_say_so(self):
        import yaml
        from infrastructure.runtime.requirements import REPEAT_MARK, RequirementCatalog
        given = 'The visitor has used Origin Chengdu, Destination Guangzhou, Departure date 2026-07-21 and Search flights.'
        given += ' Flight list shows every seeded flight of that day.'
        root = {'id': 'ROOT', 'name': 'Travel', 'description': 'Book flights.', 'children': [
            {'id': f'REQ-{i}', 'name': f'Area {i}', 'description': f'Area {i}.', 'scenarios': [
                {'id': f'SCN-{i}', 'steps': [{'id': f'ST-{i}', 'Given': given, 'When': 'w', 'Then': 't'}]}]}
            for i in range(1, 4)]}
        with TemporaryDirectory() as tmp:
            (Path(tmp) / 'requirements.yaml').write_text(yaml.safe_dump(root, width=1000), encoding='utf-8')
            context = RequirementCatalog(tmp).initial_context()
        self.assertEqual(context['original_yaml'].count(given), 1)
        self.assertEqual(context['original_yaml'].count(REPEAT_MARK), 2)
        self.assertIn('shortened after its first, complete copy', context['notice'])


if __name__ == '__main__':
    unittest.main()
