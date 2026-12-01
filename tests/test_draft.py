"""A first draft of the application written by the host in a few parallel requests before the agent loop."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from infrastructure.runtime.draft import blocks, groups, plan_of
from infrastructure.runtime.messages import ModelResponse
from infrastructure.runtime.model import ScriptedModel
from tests.verification_support import make_agent

PLAN = {'pages': [{'file': f'frontend/src/pages/P{i}.tsx', 'route': f'/p{i}', 'requirements': ['REQ-A'],
    'content': f'page {i}'} for i in range(4)]}
FOUNDATION = ('<<<FILE backend/src/api/register.ts\nexport const routes = 1;\nFILE>>>\n'
    '<<<FILE frontend/src/App.tsx\nexport default function App() { return null; }\nFILE>>>\n'
    '<<<FILE requirements/requirements.yaml\nhijacked\nFILE>>>\n'          # Protected: never written.
    '```json\n' + json.dumps(PLAN) + '\n```')


def page_reply(numbers, cut=False):
    text = ''.join(f'<<<FILE frontend/src/pages/P{i}.tsx\nexport const P{i} = {i};\nFILE>>>\n' for i in numbers)
    return text + ('<<<FILE frontend/src/pages/P9.tsx\nexport const P9' if cut else '')


class ParsingTests(unittest.TestCase):
    def test_complete_blocks_and_the_plan_are_read_and_a_cut_block_is_dropped(self):
        self.assertEqual([path for path, _ in blocks(page_reply([1, 2], cut=True))],
            ['frontend/src/pages/P1.tsx', 'frontend/src/pages/P2.tsx'])
        self.assertEqual([page['file'] for page in plan_of(FOUNDATION)], [p['file'] for p in PLAN['pages']])
        self.assertEqual(plan_of('no plan'), [])
        # A bare plan object, then the pages App.tsx imports when the reply gives no plan at all.
        self.assertEqual(len(plan_of('Plan: ' + json.dumps(PLAN) + '\n<<<FILE a\nb\nFILE>>>')), 4)
        app = ('import { Home } from "./pages/Home";\nimport { Orders } from "./pages/Orders";\n'
            'import { Site } from "./components/Site";\n')
        files = [('frontend/src/App.tsx', app), ('frontend/src/pages/Home.tsx', 'x')]
        self.assertEqual([page['file'] for page in plan_of('files only', files)], ['frontend/src/pages/Orders.tsx'])
        self.assertEqual([len(g) for g in groups(list(range(4)))], [3, 1])
        self.assertEqual(len(groups(list(range(40)))), 10)       # At most 10 parallel requests.


class DraftTests(unittest.IsolatedAsyncioTestCase):
    async def test_the_host_writes_the_draft_then_the_loop_starts_from_it(self):
        seen = []

        def answer(reply):
            def respond(messages, schemas):
                seen.append((messages[-1].content, schemas))
                return ModelResponse(reply)
            return respond
        model = ScriptedModel([answer(FOUNDATION), answer(page_reply([0, 1, 2])), answer(page_reply([3])),
            ModelResponse('Done.')])
        with TemporaryDirectory() as tmp:
            agent, _, _ = make_agent(Path(tmp), model, draft=True)
            try:
                result = await agent.run()
                self.assertEqual(result.status, 'proposed')
                workspace = agent.state.workspace
                self.assertEqual((workspace / 'backend/src/api/register.ts').read_text(encoding='utf-8'),
                    'export const routes = 1;')
                for i in range(4):
                    self.assertTrue((workspace / f'frontend/src/pages/P{i}.tsx').is_file())
                self.assertNotIn('hijacked', (workspace / 'requirements' / 'requirements.yaml').read_text(encoding='utf-8')
                    if (workspace / 'requirements' / 'requirements.yaml').is_file() else '')
                # The draft requests carry no tools; the pages see the foundation and the plan of their pages.
                self.assertTrue(all(schemas == [] for _, schemas in seen[:3]))
                self.assertIn('Template files', seen[0][0])
                self.assertIn('export const routes = 1;', seen[1][0])
                self.assertIn('frontend/src/pages/P0.tsx', seen[1][0])
                task = next(m.content for m in agent.state.messages if m.role == 'user')
                self.assertIn('A first draft of the whole application was written by the host', task)
                self.assertIn('in 3 requests', task)
                kinds = agent.loop.budget.report()['reported_tokens']['by_kind']
                self.assertEqual(kinds['draft']['requests'], 3)
                self.assertEqual(agent.loop.budget.requests['draft'], 3)
                self.assertEqual(agent.state.lead_requests(), 1)        # The loop's own request only.
            finally:
                await agent.aclose()

    async def test_the_shipped_profile_drafts_and_a_profile_without_it_does_not(self):
        from infrastructure.runtime.config import load_profile
        self.assertTrue(load_profile(environment={}).draft)
        with TemporaryDirectory() as tmp:
            model = ScriptedModel([ModelResponse('Done.')])
            agent, _, _ = make_agent(Path(tmp), model)       # The test profile turns it off.
            try:
                self.assertFalse(agent.profile.draft)
                await agent.run()
                self.assertEqual(len(model.requests), 1)
            finally:
                await agent.aclose()


if __name__ == '__main__':
    unittest.main()
