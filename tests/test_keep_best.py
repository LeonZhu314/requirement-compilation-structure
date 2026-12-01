"""v1.48: a run that ends without acceptance delivers its best verified round; files that do not
build or start count as no passing test."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import shutil
import unittest

from infrastructure.runtime.persistence import WorkspaceCheckpoints
from infrastructure.verification.driver import ACCEPTED, BUDGET_EXCEEDED, FUNCTIONAL_FAILURE, FinalizationDriver, Outcome


class Mirror:
    def __init__(self, workspace):
        self.workspace = workspace

    def revision(self):
        return sha256((self.workspace / 'app.ts').read_bytes()).hexdigest()


class Agent:
    def __init__(self, workspace):
        self.checkpointer = WorkspaceCheckpoints(workspace)
        self.checkpoints, self.events, self.recorded = [], [], []
        self.tools = SimpleNamespace(processes=SimpleNamespace(mirror=Mirror(workspace)), checks=None, coverage=None)

    def checkpoint(self, label):
        entry = {'label': label, 'commit': self.checkpointer.create(label),
            'workspace_revision': self.tools.processes.mirror.revision()}
        self.checkpoints.append(entry)
        return entry

    def _event(self, kind, data):
        self.events.append(kind)

    def record_outcome(self, outcome):
        self.recorded.append(outcome)


class Verifier:
    def __init__(self, agent, restored=7, accepted=False):
        self.agent, self.reports, self.rounds, self.clean = agent, [], 0, []
        self.restored, self.accepted = restored, accepted   # restored: passing tests, None = does not start.

    def add(self, passed, usable=True):
        self.rounds += 1
        self.reports.append({'round': self.rounds, 'passed': passed, 'usable': usable,
            'source_revision': self.agent.tools.processes.mirror.revision()})
        self.agent.checkpoint(f'round {self.rounds}')

    async def verify(self, clean_state=False):
        self.clean.append(clean_state)
        self.add(self.restored or 0, self.restored is not None)
        return {'status': 'passed' if self.accepted else 'failed', 'accepted': self.accepted}


class Checks:
    def __init__(self, status):
        self.status, self.calls = status, 0

    async def run(self, kind):
        self.calls += 1
        return {'status': self.status}


@unittest.skipUnless(shutil.which('git'), 'git is required for workspace checkpoints')
class DeliverBestTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.workspace = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, text):
        (self.workspace / 'app.ts').write_text(text)

    def text(self):
        return (self.workspace / 'app.ts').read_text()

    def driver(self, **verifier):
        driver = FinalizationDriver.__new__(FinalizationDriver)
        driver.agent = Agent(self.workspace)
        driver.verifier = Verifier(driver.agent, **verifier)
        driver.budget = SimpleNamespace(report=lambda: {}, time_limited=False, past_deadline=lambda: False)
        driver._result = SimpleNamespace(status='proposed', content='done')
        return driver

    def failure(self, status=FUNCTIONAL_FAILURE):
        return Outcome(status, 'stagnation', 'proposed', 'done')

    async def test_the_best_round_replaces_a_worse_last_round(self):
        driver = self.driver(restored=46)
        self.write('round 1')
        driver.verifier.add(46)
        self.write('round 2')
        driver.verifier.add(43)
        outcome = await driver.keep_best(self.failure(BUDGET_EXCEEDED))
        self.assertEqual(self.text(), 'round 1')
        self.assertEqual(driver.verifier.clean, [True])
        self.assertEqual(outcome.status, BUDGET_EXCEEDED)
        self.assertIn('delivered the files of round 1 (46 passing tests, 43 in the last round)', outcome.cause)
        self.assertEqual(outcome.content, 'done')
        self.assertEqual(driver.agent.recorded, [outcome])

    async def test_the_last_round_stays_when_the_best_one_no_longer_does_better(self):
        driver = self.driver(restored=43)
        self.write('round 1')
        driver.verifier.add(46)
        self.write('round 2')
        driver.verifier.add(43)
        self.assertIsNone(await driver.keep_best(self.failure()))
        self.assertEqual(self.text(), 'round 2')
        self.assertIn('best_round_kept_last', driver.agent.events)

    async def test_files_that_do_not_build_are_replaced_by_the_best_round_that_started(self):
        driver = self.driver(restored=5, accepted=True)
        self.write('round 1')
        driver.verifier.add(5)
        self.write('broken')
        driver.verifier.add(0, usable=False)
        outcome = await driver.keep_best(self.failure())
        self.assertEqual(self.text(), 'round 1')
        self.assertEqual(outcome.status, ACCEPTED)

    async def test_a_restored_round_that_no_longer_starts_puts_the_last_files_back(self):
        driver = self.driver(restored=None)
        self.write('round 1')
        driver.verifier.add(5)
        self.write('broken')
        driver.verifier.add(0, usable=False)
        self.assertIsNone(await driver.keep_best(self.failure()))
        self.assertEqual(self.text(), 'broken')

    async def test_files_changed_after_the_last_round_are_judged_by_their_build(self):
        driver = self.driver(restored=5)
        self.write('round 1')
        driver.verifier.add(5)
        self.assertIsNone(await driver.keep_best(self.failure()))     # The last round is the best one.
        self.write('edited after the last round')
        driver.agent.tools.checks = Checks('passed')
        self.assertIsNone(await driver.keep_best(self.failure()))
        self.assertEqual(self.text(), 'edited after the last round')
        driver.agent.tools.checks = Checks('failed')                     # ... and they no longer build.
        outcome = await driver.keep_best(self.failure())
        self.assertEqual(self.text(), 'round 1')
        self.assertIn('the last files did not build or start', outcome.cause)

    async def test_an_accepted_run_is_never_changed(self):
        driver = self.driver()
        self.write('round 1')
        driver.verifier.add(9)
        self.write('round 2')
        driver.verifier.add(3)
        self.assertIsNone(await driver.keep_best(self.failure(ACCEPTED)))
        self.assertEqual(self.text(), 'round 2')



class CompileConcurrencyTests(unittest.IsolatedAsyncioTestCase):
    async def test_at_most_three_compile_checks_run_at_once_and_full_runs_are_not_limited(self):
        import asyncio
        from infrastructure.verification import acceptance
        state = {'now': 0, 'max': 0}

        async def fake(argv, cwd, env, timeout):
            state['now'] += 1
            state['max'] = max(state['max'], state['now'])
            await asyncio.sleep(0.02)
            state['now'] -= 1
            return 0, '', False
        original = acceptance.host_run
        acceptance.host_run = fake
        try:
            tooling = acceptance.PlaywrightTooling.__new__(acceptance.PlaywrightTooling)
            tooling.node, tooling.cli, tooling.browser_checked = 'node', 'cli', True
            with TemporaryDirectory() as tmp:
                await asyncio.gather(*(tooling.run(Path(tmp), ['a.spec.ts'], 'http://x', 10, list_only=True)
                    for _ in range(20)))
                self.assertEqual(state['max'], acceptance.COMPILE_CONCURRENCY)
                state['max'] = 0
                await asyncio.gather(*(tooling.run(Path(tmp), ['a.spec.ts'], 'http://x', 10) for _ in range(4)))
                self.assertEqual(state['max'], 4)
        finally:
            acceptance.host_run = original

class NearDoneStopTests(unittest.TestCase):
    """v1.54 (user's rule): a round at 90 % or more stops the repair at once; from 80 %, two rounds without a new
    passing test stop it. The best round is delivered in every case (keep_best)."""

    def rounds(self, *passed, total=50):
        return [{'round': index + 1, 'passed': value, 'total': total, 'usable': True} for index, value in enumerate(passed)]

    def test_a_round_at_ninety_percent_stops_at_once(self):
        from infrastructure.verification.driver import near_done, near_done_cause
        self.assertTrue(near_done(self.rounds(30, 45)))                   # 90 %.
        self.assertEqual(near_done_cause(self.rounds(30, 45)), 'near done: round 2 passed 45 of 50 tests')
        self.assertTrue(near_done(self.rounds(46)))                       # Even the first round.
        self.assertFalse(near_done(self.rounds(30, 44)))                  # 88 %.

    def test_from_eighty_percent_two_rounds_without_progress_stop(self):
        from infrastructure.verification.driver import near_done, near_done_cause
        self.assertFalse(near_done(self.rounds(40, 42)))                  # 84 %: two more rounds may improve it.
        self.assertFalse(near_done(self.rounds(40, 42, 41)))
        self.assertTrue(near_done(self.rounds(40, 42, 41, 42)))           # Equal is no progress.
        self.assertIn('the 2 rounds since added none', near_done_cause(self.rounds(40, 42, 41, 42)))
        self.assertFalse(near_done(self.rounds(40, 42, 41, 43)))          # A new best restarts the count.
        self.assertFalse(near_done(self.rounds(30, 39, 38, 37, 36, 35)))  # 78 %: the other stops apply.

    def test_rounds_that_did_not_start_do_not_count(self):
        from infrastructure.verification.driver import near_done
        broken = [*self.rounds(42), {'round': 2, 'passed': 0, 'total': 0, 'usable': False},
            {'round': 3, 'passed': 41, 'total': 50, 'usable': True}]
        self.assertFalse(near_done(broken))                              # One counted round since, not two.
        self.assertFalse(near_done([]))


class RollbackTests(unittest.TestCase):
    """v1.54: a round that passes more than 25 % of all the tests fewer than the best one is rolled back."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.workspace = Path(self.tmp.name)
        self.agent = Agent(self.workspace)
        self.agent.tools.artifacts = SimpleNamespace(stored={}, put=lambda value, suffix: self.store(value, suffix))
        self.reports = []

    def tearDown(self):
        self.tmp.cleanup()

    def store(self, value, suffix):
        identity = f'patch{len(self.agent.tools.artifacts.stored)}{suffix}'
        self.agent.tools.artifacts.stored[identity] = value
        return identity

    def round(self, text, passed, total=142):
        (self.workspace / 'app.ts').write_text(text)
        self.reports.append({'round': len(self.reports) + 1, 'passed': passed, 'total': total, 'usable': True,
            'source_revision': self.agent.tools.processes.mirror.revision()})
        self.agent.checkpoint(f'round {len(self.reports)}')

    def test_the_drop_must_exceed_a_quarter_of_all_the_tests(self):
        from infrastructure.verification.driver import regression
        self.round('round 1', 69)
        self.round('round 2', 34)                        # 35 fewer: 24.6 % of 142.
        self.assertIsNone(regression(self.reports))
        self.round('round 3', 33)                        # 36 fewer: 25.4 %.
        self.assertEqual([r['round'] for r in regression(self.reports)], [1, 3])

    def test_a_large_regression_restores_the_best_files_and_keeps_the_undone_patch(self):
        from infrastructure.verification.driver import roll_back
        self.round('export const ok = 1;\n', 69)
        (self.workspace / 'extra.ts').write_text('export const extra = 1;\n')
        self.round('export const ok = 2;\n', 20)
        notice = roll_back(self.agent, self.reports)
        self.assertEqual((self.workspace / 'app.ts').read_text(), 'export const ok = 1;\n')
        self.assertFalse((self.workspace / 'extra.ts').exists())
        self.assertIn('ROLLBACK: round 2 passed 20 of 142 tests, 49 fewer than round 1 (69)', notice)
        self.assertIn('app.ts', notice)
        self.assertIn('read_artifact patch0.diff', notice)
        self.assertIn('+export const ok = 2;', self.agent.tools.artifacts.stored['patch0.diff'])
        self.assertIn('rolled_back', self.agent.events)
        self.assertEqual(roll_back(self.agent, self.reports), '')   # Already on those files: nothing again.

    def test_small_drops_and_rounds_that_did_not_start_are_left_to_the_agent(self):
        from infrastructure.verification.driver import roll_back
        self.round('round 1', 69)
        self.round('round 2', 60)
        self.assertEqual(roll_back(self.agent, self.reports), '')
        self.reports.append({'round': 3, 'passed': 0, 'total': 0, 'usable': False, 'source_revision': 'x'})
        self.assertEqual(roll_back(self.agent, self.reports), '')    # A build failure: the agent sees its errors.
        self.assertEqual((self.workspace / 'app.ts').read_text(), 'round 2')


class SoftDeadlineTests(unittest.IsolatedAsyncioTestCase):
    """v1.53: past deliver_after_seconds no new request, and the best round is delivered without a new round."""

    def test_the_budget_knows_the_soft_deadline(self):
        from infrastructure.runtime.budget import Budget, BudgetSettings
        now = [0.0]
        budget = Budget(SimpleNamespace(), 0, BudgetSettings(wall_seconds=0, deliver_after_seconds=100), clock=lambda: now[0])
        self.assertFalse(budget.past_deadline())                          # Not started.
        budget.start()
        now[0] = 99
        self.assertFalse(budget.past_deadline())
        now[0] = 100
        self.assertTrue(budget.past_deadline())
        self.assertFalse(Budget(SimpleNamespace(), 0, BudgetSettings(wall_seconds=0, deliver_after_seconds=0)).past_deadline())

    async def test_the_loop_makes_no_request_past_the_deadline(self):
        from infrastructure.runtime.model import ScriptedModel
        from infrastructure.runtime.messages import ModelResponse
        from tests.verification_support import make_agent
        with TemporaryDirectory() as tmp:
            model = ScriptedModel([ModelResponse('done')])
            agent, _, _ = make_agent(Path(tmp), model, deliver_after_seconds=1)
            try:
                agent.loop.budget.start()
                agent.loop.budget.started -= 5                            # Five seconds ago: past the deadline.
                result = await agent.loop.run('Task')
                self.assertEqual((result.status, result.limit), ('budget_exceeded', 'deliver_after_seconds'))
                self.assertEqual(model.requests, [])
            finally:
                await agent.aclose()

    async def test_past_the_deadline_the_best_round_is_delivered_as_measured(self):
        driver = DeliverBestTests.driver(self, restored=99)
        driver.budget.past_deadline = lambda: True
        self.write('round 1')
        driver.verifier.add(46)
        self.write('round 2')
        driver.verifier.add(43)
        driver.verifier.last_report = {'round': 2, 'status': 'failed'}
        outcome = await driver.keep_best(self.failure(BUDGET_EXCEEDED))
        self.assertEqual(self.text(), 'round 1')
        self.assertEqual(driver.verifier.clean, [])                       # No new round.
        self.assertIn('delivered the files of round 1 (46 passing tests then, 43 in the last files)', outcome.cause)

    setUp, tearDown, write, text, failure = (DeliverBestTests.setUp, DeliverBestTests.tearDown, DeliverBestTests.write,
        DeliverBestTests.text, DeliverBestTests.failure)


class RobustExitTests(unittest.TestCase):
    """v1.50: an unexpected error after the application was written still delivers it (exit 0 in lenient mode)."""

    def run_main(self, error, worked, lenient=True):
        import main as entry
        budget = SimpleNamespace(report=lambda: {'tool_calls': {'total': 5 if worked else 0}})

        async def generate(args, profile, run=None):
            run['agent'] = SimpleNamespace(loop=SimpleNamespace(budget=budget))
            raise error

        def build_profile(args):
            args.lenient_exit = lenient
            return SimpleNamespace(llm=SimpleNamespace(api_key='key'))
        saved = entry.generate, entry.build_profile
        entry.generate, entry.build_profile = generate, build_profile
        try:
            with self.assertRaises(SystemExit) as raised:
                entry.main(['input', '--output-dir', 'out'])
            return raised.exception.code
        finally:
            entry.generate, entry.build_profile = saved

    def test_an_unexpected_error_after_work_delivers_the_files(self):
        self.assertEqual(self.run_main(RuntimeError('bug in a check'), worked=True), 0)
        self.assertEqual(self.run_main(ValueError('bug in a check'), worked=True), 0)    # Not a configuration error.
        self.assertEqual(self.run_main(RuntimeError('bug'), worked=True, lenient=False), 1)

    def test_errors_before_any_work_still_fail(self):
        self.assertEqual(self.run_main(ValueError('bad input'), worked=False), 2)
        self.assertEqual(self.run_main(RuntimeError('provider down'), worked=False), 1)

    def test_unusual_requirement_shapes_never_stop_the_contract(self):
        from infrastructure.requirements.contract import contract
        nodes = {'R1': {'description': None}, 'R2': {'description': 5}, 'R3': 'text', 'R4': {'scenarios': [None]},
            'R5': {'description': 'Click "Save"(role=button).', 'scenarios': [{'steps': ['Then "Saved"(role=status) shows']}]}}
        entries = {(e['role'], e['name']) for values in contract(SimpleNamespace(nodes=nodes)).values() for e in values}
        self.assertEqual(entries, {('button', 'Save')})


if __name__ == '__main__':
    unittest.main()
