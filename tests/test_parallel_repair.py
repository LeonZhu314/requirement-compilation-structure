"""Failures of one verification round repaired in parallel, one session per group of feature areas."""

import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from infrastructure.runtime.artifacts import ArtifactStore
from infrastructure.runtime.delegation import SharedFiles, acceptance_rules, repair_groups
from infrastructure.runtime.messages import ModelResponse, ToolCall
from infrastructure.runtime.model import ScriptedModel
from tests.verification_support import call, make_agent


class Delayed(ScriptedModel):
    async def respond(self, messages, schemas):
        await asyncio.sleep(0.05)
        return await super().respond(messages, schemas)


def patch(identity, path, old, new):
    return ToolCall(identity, 'apply_patch', json.dumps({'changes': [{'path': path, 'old_content': old,
        'new_content': new}]}))


def failure(scenario, title='t'):
    return {'stage': 'acceptance', 'key': f'{scenario} {title}', 'title': f'{scenario}: {title}', 'covers': [scenario],
        'errors': ['TimeoutError: locator.click: Timeout 8000ms exceeded.'], 'page_alerts': [],
        'page': '- button "Register"'}


def large_requirements(count):
    return {'id': 'ROOT', 'name': 'Shop', 'description': 'A shop.', 'children': [
        {'id': f'REQ-{area}', 'name': f'Area {area}', 'description': f'Area {area}.', 'scenarios': [
            {'id': f'SCN-{area}-{index}', 'steps': [{'id': f'ST-{area}-{index}', 'Given': 'g', 'When': 'w',
                'Then': 't'}]} for index in range(count // 4)]} for area in range(1, 5)]}


class GroupTests(unittest.TestCase):
    def test_neighbouring_areas_are_grouped_and_balanced(self):
        failures = [{'area': area} for area in ['REQ-1.1'] * 3 + ['REQ-1.2'] + ['REQ-2.1'] * 2 + ['REQ-10.1'] * 2]
        groups = repair_groups(failures, lambda f: f['area'])     # 8 failures: 2 sessions of about 4.
        self.assertEqual([[f['area'] for f in group] for group in groups],
            [['REQ-1.1'] * 3 + ['REQ-1.2'], ['REQ-2.1'] * 2 + ['REQ-10.1'] * 2])
        self.assertEqual(len(repair_groups(failures, lambda f: 'one area')), 1)
        # The number of sessions grows with the failures, up to the ceiling.
        many = lambda count: [{'a': i} for i in range(count)]
        self.assertEqual([len(repair_groups(many(n), lambda f: f'REQ-{f["a"]}')) for n in (4, 9, 20, 60)], [2, 3, 5, 8])

    def test_sub_agents_get_the_acceptance_rules_not_the_lead_process(self):
        workflow = (Path(__file__).parents[1] / 'profiles/arcbench-app/workflow.md').read_text(encoding='utf-8')
        rules = acceptance_rules(workflow)
        self.assertIn('aria-label', rules)
        self.assertIn('<select>', rules)
        self.assertNotIn('delegate_tasks', rules)
        self.assertNotIn('verify_application', rules)
        self.assertEqual(acceptance_rules('no rules here'), '')
        # Conventions of the real tests reach the sub-agents too.
        for convention in ('reload shows the same view', 'session cookie', 'aria-pressed', 'exactly one number',
                'reachable with Tab', 'widgets.tsx', 'is a <nav>', '<section aria-labelledby>', 'appears once per page',
                'one link per', 'without a stated role it is a region', 'is not rendered',
                'a section named the same matches too', 'type="password">', 'Never invent a role or a name',
                'role="menu" (MenuButton)', 'as a visible heading', 'inside the form or region',
                'One control per action', 'white-space: pre-wrap', 'Names are compared ignoring case', 'no added period or symbol', 'A heading name appears once per page', 'named by the word the requirements use',
                'role="tabpanel" named by that tab', 'The menu of a section', 'adding again an item'):
            self.assertIn(convention, rules)


class SharedFilesTests(unittest.TestCase):
    def test_rewrite_of_a_file_changed_since_it_was_read_is_refused(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'api.ts').write_text('a = 1;\nb = 2;\n', encoding='utf-8')
            artifacts = ArtifactStore(root / '.state')
            first, second = SharedFiles(root, artifacts, ()), SharedFiles(root, artifacts, ())
            first.read('api.ts')
            second.read('api.ts')
            second.patch([{'path': 'api.ts', 'old_content': 'b = 2;', 'new_content': 'b = 20;'}])
            with self.assertRaisesRegex(ValueError, 'FILE_CHANGED'):
                first.write('api.ts', 'a = 10;\nb = 2;\n')
            with self.assertRaisesRegex(ValueError, 'FILE_CHANGED'):
                first.write_many([{'path': 'new.ts', 'content': 'x'}, {'path': 'api.ts', 'content': 'y'}])
            self.assertFalse((root / 'new.ts').exists())  # Nothing written when one rewrite is stale.
            first.patch([{'path': 'api.ts', 'old_content': 'a = 1;', 'new_content': 'a = 10;'}])
            self.assertEqual((root / 'api.ts').read_text(encoding='utf-8'), 'a = 10;\nb = 20;\n')
            first.write('new.ts', 'created')            # A new file needs no earlier read.
            first.read('api.ts')
            first.write('api.ts', 'rewritten after reading\n')
            first.write('api.ts', 'rewritten again after its own write\n')


class ParallelRepairTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = TemporaryDirectory()
        self.agent, _, _ = make_agent(Path(self.tmp.name), ScriptedModel([]), parallel_repair=True)
        self.workspace = self.agent.state.workspace
        (self.workspace / 'backend/src/api/shared.ts').write_text('a = 1;\nb = 2;\n', encoding='utf-8')

    async def asyncTearDown(self):
        await self.agent.aclose()
        self.tmp.cleanup()

    async def test_each_group_of_areas_is_repaired_at_once_in_the_same_file(self):
        seen = []

        def capture(response):
            def answer(messages, schemas):
                seen.append((messages[0].content, messages[1].content))
                return response
            return answer
        path = 'backend/src/api/shared.ts'
        models = iter([
            Delayed([capture(ModelResponse(tool_calls=(patch('p', path, 'a = 1;', 'a = 10;'),), finish_reason='tool_calls')),
                ModelResponse('SCN-A-1, SCN-A-2: the register handler ignored a; fixed.')]),
            Delayed([capture(ModelResponse(tool_calls=(ToolCall('w', 'write_file', json.dumps({'path': path,
                    'content': 'stale rewrite\n'})),), finish_reason='tool_calls')),
                ModelResponse(tool_calls=(patch('q', path, 'b = 2;', 'b = 20;'),), finish_reason='tool_calls'),
                ModelResponse('SCN-B-1: profile used b; fixed.')])])
        self.agent.tools.model_factory = lambda: next(models)
        report = {'round': 1, 'stage': 'acceptance',
            'failures': [failure('SCN-A-1'), failure('SCN-A-2'), failure('SCN-B-1'), failure('SCN-B-1', 'second')]}
        summary = await self.agent.repair_in_parallel(report)
        self.assertEqual((self.workspace / path).read_text(encoding='utf-8'), 'a = 10;\nb = 20;\n')
        self.assertIn('Parallel repair', summary)
        self.assertIn('2 developers', summary)
        self.assertIn('SCN-B-1: profile used b; fixed.', summary)
        self.assertIn(path, summary)
        systems, prompts = zip(*seen)
        self.assertIn('aria-label', systems[0])                         # The acceptance conventions.
        self.assertIn('SCN-A-2', prompts[0])
        self.assertNotIn('SCN-B-1', prompts[0])
        self.assertIn('Register with a unique username', prompts[0])    # Requirement text of the area.
        self.assertIn('button "Register"', prompts[0])                  # The page when it failed.
        self.assertIn('Show the profile', prompts[1])
        self.assertEqual(self.agent.state.requests, 5)
        self.assertEqual(self.agent.state.lead_requests(), 0)
        # A round is repaired once; few failures or a single area stay with the lead.
        self.assertEqual(await self.agent.repair_in_parallel(report), '')
        self.assertEqual(await self.agent.repair_in_parallel({'round': 2, 'stage': 'acceptance',
            'failures': [failure('SCN-A-1'), failure('SCN-B-1'), failure('SCN-B-1', 'x')]}), '')
        self.assertEqual(await self.agent.repair_in_parallel({'round': 3, 'stage': 'build',
            'failures': [failure('SCN-A-1')] * 3 + [failure('SCN-B-1')] * 3}), '')


class ParallelRepairOffTests(unittest.IsolatedAsyncioTestCase):
    async def test_the_shipped_profile_lets_the_lead_repair(self):
        with TemporaryDirectory() as tmp:
            agent, _, _ = make_agent(Path(tmp), ScriptedModel([]))
            try:
                self.assertFalse(agent.profile.acceptance.parallel_repair)
                agent.tools.model_factory = lambda: self.fail('no repair session may start')
                report = {'round': 1, 'stage': 'acceptance',
                    'failures': [failure('SCN-A-1'), failure('SCN-A-2'), failure('SCN-B-1'), failure('SCN-B-1', 'x')]}
                self.assertEqual(await agent.repair_in_parallel(report), '')
            finally:
                await agent.aclose()


class LargeApplicationTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_large_application_is_told_to_delegate_and_reminded_once(self):
        with TemporaryDirectory() as tmp:
            lead = ScriptedModel([ModelResponse('done')])
            agent, _, _ = make_agent(Path(tmp), lead, requirements=large_requirements(20), delegation_scenarios=20)
            try:
                await agent.run()
                first = lead.requests[0][0][1].content
                self.assertIn('This application is large (20 scenarios in 4 feature areas)', first)
                results = [await agent.tools.execute(call('write_file', f'w{i}', path=f'frontend/src/p{i}.ts',
                    content='x')) for i in range(3)]
                self.assertEqual(['reminder' in r.value for r in results], [False, True, False])
            finally:
                await agent.aclose()

    async def test_the_shipped_profile_announces_no_delegation(self):
        with TemporaryDirectory() as tmp:
            lead = ScriptedModel([ModelResponse('done')])
            agent, _, _ = make_agent(Path(tmp), lead, requirements=large_requirements(20))
            try:
                self.assertEqual(agent.profile.delegation_scenarios, 0)
                await agent.run()
                self.assertNotIn('This application is large', lead.requests[0][0][1].content)
                self.assertIsNone(agent.tools.delegation_hint)
                self.assertIn('delegate_tasks', agent.profile.tools)       # Still available to the lead.
            finally:
                await agent.aclose()

    async def test_a_small_application_is_not(self):
        with TemporaryDirectory() as tmp:
            lead = ScriptedModel([ModelResponse('done')])
            agent, _, _ = make_agent(Path(tmp), lead)
            try:
                await agent.run()
                self.assertNotIn('This application is large', lead.requests[0][0][1].content)
                self.assertIsNone(agent.tools.delegation_hint)
            finally:
                await agent.aclose()


if __name__ == '__main__':
    unittest.main()
