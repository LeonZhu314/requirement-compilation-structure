"""Finalization and repair driver.

A final reply of the agent is a completion proposal. The host then runs its mandatory
verification, and only that result decides application success. A repairable failure
returns to the same session as compact feedback (symptoms, expectations, evidence);
the conversation, budget, counters and useful processes are preserved. Outcomes keep
success, functional failure, provider failure, environment problems, interruption,
exhausted budget and missing verification apart.
"""

import asyncio
import re
from dataclasses import dataclass, field

from infrastructure.runtime.budget import BudgetExceeded, reached
from .results import ENVIRONMENT, FAILED, MISSING, PASSED
from .verifier import CANDIDATE, INTEGRITY

ACCEPTED, FUNCTIONAL_FAILURE, PROVIDER_ERROR = 'accepted', 'failed', 'provider_error'
ENVIRONMENT_ERROR, INTERRUPTED, BUDGET_EXCEEDED = 'environment_error', 'interrupted', 'budget_exceeded'
VERIFICATION_MISSING = 'verification_missing'
BEST_RESERVE_SECONDS = 180  # time a clean verification of the restored best round needs at least
EXIT_CODES = {ACCEPTED: 0, INTERRUPTED: 130}
# A turn that ended without a proposal for these reasons is continued, not verified as done.
CONTINUE = {
    'incomplete': 'Your previous response was cut off by the output limit and none of its tool calls ran. '
        'Continue the work in smaller steps: shorter messages and smaller edits per call.',
    'stagnated': 'The turn was stopped because identical calls kept returning identical results. Do not repeat them. '
        'State a different hypothesis, gather different evidence, then continue.',
    'context_limit': 'The conversation reached its context limit. Rely on your notes and todo list, read only what '
        'is needed with paging, and continue.',
    # A provider timeout on one long response ended a run at minute 6 with an empty application.
    'provider_error': 'Your previous request failed at the model provider (a very long response timed out) and none '
        'of its tool calls ran. Continue in smaller steps: write a few files per call, shorter messages.',
}


def disputed_review(report):
    """The set-aside tests, once, before the end: a review can be wrong in either direction."""
    lines = [f'Every counted acceptance test passed. The host set aside {len(report["disputed"])} generated tests '
        'that their reviews judged wrong, but a review can be mistaken. For each one, compare what it checks with the '
        'requirement text: if the requirement states it (an element, a text, an attribution, a single control with '
        'that name), fix the application; if not, leave it. Then call run_acceptance_tests again or reply with your '
        'completion summary.']
    for item in report['disputed'][:10]:
        error = next((line.strip() for text in item.get('errors') or [] for line in str(text).splitlines()
            if line.strip() and not line.strip().startswith('Error:')), '')
        first = next((line.strip() for text in item.get('errors') or [] for line in str(text).splitlines() if line.strip()), '')
        page = '; '.join(item.get('page_alerts') or [])
        lines.append(f'- [{", ".join(item.get("covers") or [])}] {item.get("title", "")}: {first[:200]} {error[:300]}'
            + (f' The page showed: {page[:200]}.' if page else ''))
    return '\n'.join(lines)


# Model requests after the last new best before the repair stops. Rounds alone did not stop a
# run whose agent read for an hour between rounds (real run: 8 hours on one site).
NO_PROGRESS_REQUESTS = 150


def requests_without_progress(reports, requests):
    """Model requests since the round that last reached a new maximum of passing tests."""
    best, mark = -1, None
    for report in reports:
        passed = report.get('passed', 0) or 0
        if passed > best:
            best, mark = passed, report.get('requests')
    return 0 if mark is None else max(0, requests - mark)


REQUESTS_PER_FAILURE = 3  # a large repair gets more requests: 73 failures on full 12306 needed more than 150


def no_progress_limit(reports):
    """Requests without a new best before the repair stops, scaled to the failures of the best round
    (full-Arcbench 12306: the run stopped 198 requests after a round with 73 failures)."""
    best = max(reports, key=lambda report: report.get('passed', 0) or 0, default=None)
    failing = len(best.get('failing') or []) if best else 0
    return max(NO_PROGRESS_REQUESTS, REQUESTS_PER_FAILURE * failing)


PERSISTENT_NOTICE = 4   # rounds in a row a scenario failed before the feedback says to stop chasing it
PERSISTENT_STOP = 6     # rounds in a row every remaining failure failed before the host ends the work turn
PERSISTENT_MAX = 2      # ... when at most this many scenarios still fail


def failure_streaks(reports):
    """Scenario -> number of verification rounds in a row, up to the latest, in which it failed."""
    rounds = [report for report in reports if report.get('usable', True) and report.get('failing') is not None]
    streaks = {}
    for scenario in (rounds[-1].get('failing') or []) if rounds else []:
        count = 0
        for report in reversed(rounds):
            if scenario not in (report.get('failing') or []):
                break
            count += 1
        streaks[scenario] = count
    return streaks


def persistent_only(reports):
    """True when the few failures left have each failed in every one of the last PERSISTENT_STOP rounds. Real run:
    one scenario failed in all 12 rounds; the last 20 minutes changed nothing the evaluator measured."""
    streaks = failure_streaks(reports)
    return bool(streaks) and len(streaks) <= PERSISTENT_MAX and min(streaks.values()) >= PERSISTENT_STOP


# (share of the tests the best round passed, rounds after it without a new passing test before the repair stops)
NEAR_DONE_TIERS = ((0.9, 0), (0.8, 2))   # user's rule (v1.54): 90 % stops at once, 80 % after 2 rounds


def _near_done(reports):
    rounds = [report for report in reports if report.get('total') and report.get('usable', True)]
    if not rounds:
        return None
    position = max(range(len(rounds)), key=lambda index: (rounds[index].get('passed', 0), -index))
    best, since = rounds[position], len(rounds) - 1 - position
    for ratio, extra in NEAR_DONE_TIERS:
        if best['passed'] >= ratio * best['total']:
            return (best, extra) if since >= extra else None
    return None


def near_done(reports):
    """True as soon as a round passed at least 90 % of its tests, or when the best round passed at least 80 % and the
    2 rounds since added no passing test: the best round is then delivered (keep_best) instead of more repairs that
    move the last failures around (real runs went 43, 46, 45, 44... of 50 for an hour)."""
    return _near_done(reports) is not None


def near_done_cause(reports):
    best, extra = _near_done(reports) or (max(reports, key=lambda report: report.get('passed', 0)), 0)
    done = f'near done: round {best["round"]} passed {best["passed"]} of {best.get("total", "?")} tests'
    return done if not extra else f'{done} and the {extra} rounds since added none'


ROLLBACK_DROP = 0.25    # a round that passes this share of all the tests fewer than the best round is rolled back


def regression(reports):
    """(best round, last round) when the last round passed more than ROLLBACK_DROP of its tests fewer than the best
    round before it (full-Arcbench 12306, v1.39: 69 then 48 of 142, and the repair went on from the worse files)."""
    rounds = [report for report in reports if report.get('total') and report.get('usable', True)]
    if len(rounds) < 2 or rounds[-1] is not reports[-1]:
        return None
    last, earlier = rounds[-1], rounds[:-1]
    best = max(enumerate(earlier), key=lambda item: (item[1].get('passed', 0), -item[0]))[1]
    total = max(last['total'], best['total'])
    if best['passed'] - last['passed'] > ROLLBACK_DROP * total and best['source_revision'] != last['source_revision']:
        return best, last
    return None


def roll_back(agent, reports):
    """Restore the files of the best round after a large regression; a notice for the agent, or '' when nothing was
    done. The undone changes stay readable as a patch artifact, so a correct part can be applied again."""
    found = regression(reports)
    checkpoints = getattr(agent, 'checkpointer', None)
    if not found or checkpoints is None:
        return ''
    best, last = found
    if agent.tools.processes.mirror.revision() == best['source_revision']:
        return ''   # Already back on those files (the agent's own round rolled back before the driver's turn).
    commit = next((entry['commit'] for entry in reversed(agent.checkpoints)
        if entry.get('commit') and entry.get('workspace_revision') == best['source_revision']), None)
    if not commit:
        return ''
    current = agent.checkpoint(f'before rolling back to verification round {best["round"]}')
    if not current.get('commit') or not checkpoints.restore(commit) \
            or agent.tools.processes.mirror.revision() != best['source_revision']:
        checkpoints.restore(current.get('commit'))
        return ''
    names, patch = checkpoints.difference(commit, current['commit'])
    artifact = agent.tools.artifacts.put(patch, '.diff') if patch else None
    agent._event('rolled_back', {'to_round': best['round'], 'from_round': last['round'], 'best_passed': best['passed'],
        'last_passed': last['passed'], 'files': names[:50], 'patch': artifact})
    agent.checkpoint(f'rolled back to verification round {best["round"]}')
    shown = ', '.join(names[:15]) + (f' and {len(names) - 15} more' if len(names) > 15 else '')
    return (f'ROLLBACK: round {last["round"]} passed {last["passed"]} of {last["total"]} tests, {best["passed"] - last["passed"]} '
        f'fewer than round {best["round"]} ({best["passed"]}). The host restored the files of round {best["round"]}: your '
        f'changes since are undone ({shown or "no file listed"}). They stay readable as a patch'
        + (f' (read_artifact {artifact})' if artifact else '') + '. Read the files again before editing them; apply '
        'again only the parts that fixed something, one at a time, and check each with run_acceptance_tests.\n\n')


def rounds_without_progress(reports):
    """Verification rounds since the number of passing tests last reached a new maximum."""
    best, since = -1, 0
    for report in reports:
        passed = report.get('passed', 0) or 0
        if passed > best:
            best, since = passed, 0
        else:
            since += 1
    return since


@dataclass
class Outcome:
    status: str
    cause: str | None = None
    agent_status: str | None = None
    content: str = ''
    verification: dict | None = None
    rounds: int = 0
    budget: dict = field(default_factory=dict)
    coverage: dict | None = None

    @property
    def exit_code(self):
        return EXIT_CODES.get(self.status, 1)

    def to_dict(self):
        verification = self.verification and {key: self.verification.get(key) for key in
            ('round', 'clean_state', 'status', 'stage', 'source_revision', 'evidence', 'stages', 'visual',
             'diagnostic', 'generation_error')}
        return {'status': self.status, 'accepted': self.status == ACCEPTED, 'cause': self.cause,
            'agent_status': self.agent_status, 'content': self.content, 'verification_rounds': self.rounds,
            'verification': verification, 'coverage': self.coverage, 'budget': self.budget}


def budget_line(remaining):
    """Only the limits that exist; none is shown when the run has no limit."""
    parts = [f'{remaining["requests"]} model requests' if remaining.get('requests') is not None else '',
        f'{remaining["seconds"]} s of work time' if remaining.get('seconds') is not None else '']
    parts = [part for part in parts if part]
    return f'Remaining budget: {", ".join(parts)}.' if parts else ''


SHARED_EVIDENCE = 3  # failures showing the same evidence before the host names it a shared cause


def evidence(failure):
    """What a failure showed, comparable across tests: the page's alert, else the element it waited for."""
    alerts = [alert for alert in failure.get('page_alerts') or [] if alert]
    if alerts:
        return f'the page showed "{" ".join(alerts[0].split())[:160]}"'
    for error in failure.get('errors') or []:
        for line in str(error).splitlines():
            line = line.strip()
            if line.startswith('Locator:') or line.startswith('- waiting for'):
                return 'the test waited for ' + line.split(':', 1)[-1].replace('waiting for', '').strip()[:160]
    return ''


def diagnosis(report, history=()):
    """Two facts a list of failures hides. Real runs: 25 failures all showed one sign-in alert and 7 repairs
    chased it separately; a round fell from 44 to 21 passing tests and nothing said the last change did it."""
    lines = []
    failures = [f for f in report.get('failures') or [] if f.get('stage') == 'acceptance' and f.get('key') != 'suite-error']
    groups = {}
    for failure in failures:
        seen = evidence(failure)
        if seen:
            groups.setdefault(seen, []).append(','.join(failure.get('covers') or []) or failure.get('title') or '?')
    for seen, names in sorted(groups.items(), key=lambda item: -len(item[1]))[:2]:
        if len(names) >= SHARED_EVIDENCE and len(names) * 10 >= len(failures) * 3:
            lines.append(f'{len(names)} of the {len(failures)} failures show the same evidence: {seen}. They probably have '
                'one cause in a step they all go through (signing in, opening a shared page, startup data): find and fix '
                'that cause first, then run the tests again.')
    persistent = sorted(scenario for scenario, count in failure_streaks(history).items() if count >= PERSISTENT_NOTICE)
    if persistent:
        lines.append(f'{", ".join(persistent)} failed in each of the last {PERSISTENT_NOTICE} or more rounds. Do not spend '
            'another round on the same approach: if the application does what the requirement states, dispute the test '
            'with the requirement text; otherwise change the cause only if the evidence points to it, and finish.')
    rounds = [past for past in history if past.get('round') is not None]
    current = next((past for past in reversed(rounds) if past.get('round') == report.get('round')), None)
    earlier = [past for past in rounds if past.get('round', 0) < report.get('round', 0) and past.get('usable', True)]
    if current and earlier:
        previous = earlier[-1]
        broken = sorted(set(current.get('failing') or []) - set(previous.get('failing') or []))
        if len(broken) >= 2 and (current.get('passed') or 0) < (previous.get('passed') or 0):
            lines.append(f'Regression: {len(broken)} scenarios passed in round {previous["round"]} and fail now ('
                + ', '.join(broken[:12]) + (', ...' if len(broken) > 12 else '') + f'); passing tests went from '
                f'{previous.get("passed")} to {current.get("passed")}. A change made since round {previous["round"]} broke '
                'them: review those changes first and undo or correct the one at fault.')
    return '\n'.join(lines)


def role_conflicts(report, limit=4):
    """Lines naming the controls the failing tests locate while other generated tests give them another role."""
    text = '\n'.join(str(error) for failure in report.get('failures', []) for error in failure.get('errors') or []).lower()
    lines = []
    for name, roles in (report.get('role_conflicts') or {}).items():
        if f"'{name}'" not in text and f'^{name}$' not in text:
            continue
        uses = '; '.join(f'{role} in {", ".join(scenarios[:4])}' for role, scenarios in roles.items())
        lines.append(f"- '{name}': {uses}.")
    if not lines:
        return ''
    return ('Your generated tests disagree on the role of these controls, so no page passes all of them; changing the '
        'role again only moves the failure:\n' + '\n'.join(lines[:limit]) + '\nGive each control the role the '
        'requirement states, else the convention: an entry of a navigation or of a menu a control opens that opens a '
        'page is a link, an action in such a menu (Log out) is a menuitem, any other control is a button. Then call '
        'run_acceptance_tests with disputes for the scenarios that ask for another role, citing this convention.')


def structure_review(findings, passed=False):
    """The host's deterministic findings (structure.py), with what to do about them."""
    from .structure import review_text
    return (review_text(findings) + '\n' + ('Every acceptance test passed, but the hidden tests also fail on these. '
        'Fix them without changing what already works, then call run_acceptance_tests again.' if passed else
        'Fix these too: each one breaks tests that locate the element by its role and exact name.'))


def page_excerpt(failure, limit=700):
    """The part of the failing page's accessibility snapshot around the names the test looked for. Real runs:
    the agent opened the browser for 20 minutes per run to see what the page held instead of that element."""
    page = str(failure.get('page') or '')
    if not page:
        return ''
    text = ' '.join(str(error) for error in failure.get('errors') or [])
    names = {name.strip() for name in re.findall(r"name: ['\"/^]*([^'\"/$]+?)['\"/$]", text) if len(name.strip()) > 1}
    lines = page.splitlines()
    keep = set()
    for index, line in enumerate(lines):
        lowered = line.lower()
        if any(name.lower() in lowered for name in names):
            keep.update(range(max(0, index - 2), min(len(lines), index + 3)))
    chosen = [lines[index] for index in sorted(keep)] or lines[:12]
    excerpt = '\n'.join(line.rstrip() for line in chosen if line.strip())
    return excerpt[:limit]


SOURCE_SUFFIXES = ('.ts', '.tsx', '.js', '.jsx', '.sql')


def source_hints(failure, workspace, limit=4):
    """Lines of the application sources that mention the names the failing test looked for (file:line: text): the
    agent spent 1 to 3 requests per round searching for them with search_text and read_file."""
    if workspace is None:
        return []
    text = ' '.join(str(error) for error in failure.get('errors') or [])
    names = [name.strip() for name in re.findall(r"name: ['\"/^]*([^'\"/$]+?)['\"/$]", text) if len(name.strip()) > 2]
    names = list(dict.fromkeys(names))[:3]
    if not names:
        return []
    hints = []
    roots = [workspace / part / 'src' for part in ('frontend', 'backend')]
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob('*')):
            if path.suffix not in SOURCE_SUFFIXES or not path.is_file() or 'node_modules' in path.parts:
                continue
            try:
                lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
            except OSError:
                continue
            for number, line in enumerate(lines, 1):
                if any(name in line for name in names):
                    relative = path.relative_to(workspace).as_posix()
                    hints.append(f'{relative}:{number}: {line.strip()[:140]}')
                    if len(hints) >= limit:
                        return hints
    return hints


def feedback(report, *, repeated, remaining, history=(), workspace=None):
    """Compact repair feedback: symptoms, expectations and evidence; no test source."""
    lines = [f'Host verification round {report["round"]} did not accept the application '
        f'({"clean delivery state" if report["clean_state"] else "incremental state, new database"}). '
        f'Stage: {report["stage"]}; result: {report["status"]}.']
    failures = report['failures']
    for failure in failures[:8]:
        covers = ', '.join(failure.get('covers') or []) or 'no requirement id'
        title = failure.get('title') or failure.get('key') or failure['stage']
        errors = ' | '.join(error for error in (failure.get('errors') or failure.get('problems') or []) if error)
        shown = failure.get('page_alerts') or []
        page = f' The page showed: {"; ".join(shown)[:300]}.' if shown else ''
        lines.append(f'- [{covers}] {title}: {errors[:700]}{page}')
        excerpt = page_excerpt(failure) if failure.get('stage') == 'acceptance' else ''
        if excerpt:
            lines.append('  Page when it failed (accessibility snapshot, part around the names the test used):\n    '
                + excerpt.replace('\n', '\n    '))
        if failure.get('stated'):
            lines.append('  The requirement states ' + ', '.join(failure['stated']) + ': render exactly that role and '
                'name where the scenario uses it. This test is right and is never set aside.')
        hints = source_hints(failure, workspace) if failure.get('stage') == 'acceptance' else []
        if hints:
            lines.append('  Where the sources mention those names:\n    ' + '\n    '.join(hints))
    if len(failures) > 8:
        lines.append(f'- and {len(failures) - 8} more failures in the evidence artifact.')
    disputed = report.get('disputed') or []
    if disputed:
        lines.append('Set aside, not counted against the application (their reviews judged these generated tests '
            'wrong): ' + ', '.join(','.join(item['covers']) or item['title'] for item in disputed[:12]) + '.')
    visual = report.get('visual') or {}
    for image, item in visual.items():
        if item['status'] != 'similar':
            detail = '; '.join(item.get('differences', [])) or item.get('reason') or str(item.get('metrics', ''))
            lines.append(f'- Visual reference {image}: {item["status"]}. {detail[:400]}')
    shared = diagnosis(report, history)
    if shared:
        lines.append(shared)
    conflicts = role_conflicts(report)
    if conflicts:
        lines.append(conflicts)
    if report.get('structure'):
        lines.append(structure_review(report['structure']))
    lines.append('Expectations: the original requirements are the authority. Re-read the listed ids (in the '
        'requirements you were given, or with read_requirement); the independent tests are host-owned and are not '
        'available to you. A generated test can be wrong: when the page shows your application rightly rejecting '
        'what the test entered, or the test demands something no requirement states, do not bend the application; '
        'call run_acceptance_tests with disputes (scenario and the requirement text it contradicts).')
    lines.append(f'Evidence: read_artifact {report["evidence"]} holds the full report'
        + ''.join(f'; {stage["stage"]} log {stage["artifact"]}' for stage in report['stages']
            if stage.get('artifact') and stage['status'] != PASSED) + '.')
    if report['stopped_services']:
        lines.append('Your services were stopped for the clean validation: ' + ', '.join(report['stopped_services'])
            + '. Restart the ones you still need.')
    if repeated:
        lines.append('These same failures persisted after your previous changes. Do not repeat the previous approach: '
            'obtain different evidence (server logs, http_request, database_query, the browser), widen the area you '
            'inspect across SQL, API and UI, or change your hypothesis about the cause.')
    lines.append('Find the cause in any application layer, correct it, verify locally, then reply when done. '
        + budget_line(remaining))
    return '\n'.join(lines)


class FinalizationDriver:
    def __init__(self, agent, verifier):
        self.agent, self.verifier = agent, verifier
        self.budget = agent.loop.budget
        self.state, self.profile = agent.state, agent.profile

    def remaining(self):
        return {'requests': max(0, self.profile.max_requests - self.state.requests) if self.profile.max_requests else None,
            'seconds': max(0, int(self.budget.remaining_seconds())) if self.budget.time_limited else None}

    def outcome(self, status, result, report=None, cause=None):
        self._result = result
        coverage = self.agent.tools.coverage.summary() if self.agent.tools.coverage else None
        outcome = Outcome(status, cause, result.status if result else None, result.content if result else '',
            report, self.verifier.rounds, self.budget.report(), coverage)
        self.agent.record_outcome(outcome)
        return outcome

    async def verify(self):
        """Incremental first; a candidate success must be confirmed from a clean state. When the
        agent's own last round already passed on these very sources, the clean round comes at once
        (real run: an identical incremental round repeated right after the agent's passing one)."""
        last = self.verifier.last_report
        if last and last['status'] == CANDIDATE and last['source_revision'] == self.agent.tools.processes.mirror.revision():
            report = last
        else:
            report = await self.verifier.verify(clean_state=False)
        if report['status'] == CANDIDATE:
            report = await self.verifier.verify(clean_state=True)
        # Restore point of the files this result was obtained on, then the session.
        self.agent.checkpoint(f'verification round {report["round"]}: {report["status"]}')
        self.agent.save()
        return report

    async def run(self, task=None):
        outcome = await self._run(task)
        try:
            return await self.keep_best(outcome) or outcome
        except Exception as error:   # Choosing the delivery never loses the run it already has.
            self.agent._event('best_round_error', {'error': f'{type(error).__name__}: {error}'[:300]})
            return outcome

    async def keep_best(self, outcome):
        """A run that ends without acceptance delivers its best verified round, not its last one: the
        files of the round with the most passing tests are restored and verified again from a clean
        state, and kept only if they pass more tests than the last files (real run: Ctrip v1.37 moved
        between 43 and 46 of 50 over 11 rounds and delivered whatever its last round left). The benchmark
        builds and starts the delivered files itself (deploy.sh: npm install, npm run build, npm run start):
        last files that do not build or start count as no passing test (hidden site, v1.39: "template
        application server exited before becoming ready (code=2)", tsc found type errors)."""
        if outcome.status not in {FUNCTIONAL_FAILURE, BUDGET_EXCEEDED, PROVIDER_ERROR}:
            return None
        reports = [report for report in self.verifier.reports if report.get('usable')]
        if not reports or (self.budget.time_limited and self.budget.remaining_seconds() < BEST_RESERVE_SECONDS):
            return None
        last = self.verifier.reports[-1]
        revision = self.agent.tools.processes.mirror.revision()
        if last['source_revision'] == revision:
            last_passed = last['passed'] if last.get('usable') else -1
        else:
            # Files changed after the last round: the build tells whether they can be delivered at all.
            try:
                build = await self.agent.tools.checks.run('build')
            except Exception:  # noqa: BLE001 - an unavailable check must not lose the delivery
                return None
            last_passed = (last['passed'] if last.get('usable') else 0) if build.get('status') == PASSED else -1
        best = max(enumerate(reports), key=lambda item: (item[1]['passed'], item[0]))[1]
        if best['passed'] <= last_passed or best['source_revision'] == revision:
            return None
        commit = next((entry['commit'] for entry in reversed(self.agent.checkpoints)
            if entry.get('commit') and entry.get('workspace_revision') == best['source_revision']), None)
        checkpoints = getattr(self.agent, 'checkpointer', None)
        if not commit or checkpoints is None:
            return None
        current = self.agent.checkpoint('before restoring the best verified round')
        if not checkpoints.restore(commit) or self.agent.tools.processes.mirror.revision() != best['source_revision']:
            checkpoints.restore(current['commit'])
            return None
        if self.budget.past_deadline():
            # The soft deadline: these exact files passed best['passed'] tests in their round; no new round.
            report, restored = self.verifier.last_report, best['passed']
            self.agent._event('best_round_restored', {'best_round': best['round'], 'passed': restored,
                'last_round': last['round'], 'last_passed': last_passed, 'verified_again': False})
            self.agent.checkpoint(f'restored verification round {best["round"]} at the deadline')
            return self.outcome(outcome.status, self._result, report, f'{outcome.cause}; delivered the files of round '
                f'{best["round"]} ({restored} passing tests then, {last_passed} in the last files)')
        try:
            report = await self.verifier.verify(clean_state=True)
        except Exception:   # BudgetExceeded, an unavailable browser...: the last files are put back.
            report = None
        latest = self.verifier.reports[-1] if report else {}
        restored = latest['passed'] if latest.get('usable') else -1
        if restored <= last_passed:
            checkpoints.restore(current['commit'])
            self.agent._event('best_round_kept_last', {'best_round': best['round'], 'restored_passed': restored,
                'last_passed': last_passed})
            return None
        self.agent._event('best_round_restored', {'best_round': best['round'], 'passed': restored,
            'last_round': last['round'], 'last_passed': last_passed})
        self.agent.checkpoint(f'restored verification round {best["round"]}: {report["status"]}')
        status = ACCEPTED if report['status'] == PASSED and report['accepted'] else outcome.status
        last_text = 'the last files did not build or start' if last_passed < 0 else f'{last_passed} in the last round'
        return self.outcome(status, self._result, report, None if status == ACCEPTED else
            f'{outcome.cause}; delivered the files of round {best["round"]} ({restored} passing tests, {last_text})')

    async def _run(self, task=None):
        self.budget.start()
        result = None
        try:
            initial = self.agent.tools.processes.mirror.revision()
            result = await self.agent.run(task)
            previous, same, continuations = None, 0, 0
            while True:
                # A failing provider is retried once only: each failed request already waited
                # through its own timeout and retries.
                limit = 1 if result.status == 'provider_error' else 2
                if result.status in CONTINUE and continuations < limit and self.can_continue():
                    continuations += 1
                    result = await self.agent.loop.run(CONTINUE[result.status])
                    continue
                if result.status == 'proposed':
                    continuations = 0
                last = self.verifier.last_report
                revision = self.agent.tools.processes.mirror.revision()
                if revision == initial and not self.verifier.rounds and result.status != 'proposed':
                    # Nothing was written: generating and reviewing tests against the bare template
                    # cost 7 minutes and 34 requests, and reviews then rewrote correct tests.
                    status = PROVIDER_ERROR if result.status == 'provider_error' else FUNCTIONAL_FAILURE
                    return self.outcome(status, result, cause=f'no application file was written (agent turn ended as '
                        f'{result.status}); verification skipped')
                if self.budget.past_deadline() and any(past.get('usable') for past in self.verifier.reports):
                    # Soft deadline: no new round; keep_best delivers the best verified one.
                    return self.outcome(BUDGET_EXCEEDED, result, last, 'deliver_after_seconds reached')
                if last and last['status'] == FAILED and last['source_revision'] == revision:
                    # Nothing changed since the last round, the driver's or the agent's own: running
                    # it again costs minutes and returns the same failures.
                    if previous or getattr(self.agent, 'stuck', False):
                        return self.outcome(FUNCTIONAL_FAILURE, result, last, 'stagnation: no source change after feedback')
                    report = last
                elif last and last.get('accepted') and last['source_revision'] == revision:
                    report = last  # Accepted and unchanged since (e.g. after looking at set-aside tests).
                else:
                    # Whatever ended the turn, the delivered state is verified by the host.
                    try:
                        report = await self.verify()
                    except BudgetExceeded as error:
                        return self.outcome(BUDGET_EXCEEDED, result, cause=f'{error.limit}; verification could not run')
                if report['status'] == PASSED and report['accepted']:
                    if report.get('structure') and not getattr(self.agent, '_structure_shown', True) and self.can_continue():
                        self.agent._structure_shown = True
                        result = await self.agent.loop.run(structure_review(report['structure'], passed=True))
                        continue
                    if report.get('disputed') and not getattr(self.agent, '_disputed_shown', True) and self.can_continue():
                        self.agent._disputed_shown = True
                        result = await self.agent.loop.run(disputed_review(report))
                        continue
                    return self.outcome(ACCEPTED, result, report)
                if report['status'] == ENVIRONMENT:
                    return self.outcome(ENVIRONMENT_ERROR, result, report, report.get('diagnostic') or report['stage'])
                if report['status'] == INTEGRITY:
                    return self.outcome(FUNCTIONAL_FAILURE, result, report, 'protected requirements or tests were modified')
                # From here the application is not accepted; decide whether repair can continue.
                if result.status == 'provider_error':
                    return self.outcome(PROVIDER_ERROR, result, report, 'model provider failed; application not accepted')
                if result.status == 'budget_exceeded' or not self.can_continue():
                    return self.outcome(BUDGET_EXCEEDED, result, report, result.limit or self.budget.exhausted or 'budget')
                if report['status'] == MISSING and not report['failures'][0].get('key'):
                    # Nothing independent can judge behavior: explicit, neither success nor failure.
                    return self.outcome(VERIFICATION_MISSING, result, report, report['failures'][0]['errors'][0])
                if result.status not in {'proposed', *CONTINUE}:
                    return self.outcome(FUNCTIONAL_FAILURE, result, report, f'agent turn ended as {result.status}')
                # Every round counts, also those the agent started with run_acceptance_tests.
                trailing = 0
                for past in reversed(self.verifier.reports):
                    if past.get('fingerprint') != report['fingerprint']:
                        break
                    trailing += 1
                if trailing >= 2 * self.profile.budget.stagnation_repeats:
                    return self.outcome(FUNCTIONAL_FAILURE, result, report, 'stagnation: same failures after repeated repairs')
                if previous and previous['fingerprint'] == report['fingerprint']:
                    if previous['source_revision'] == report['source_revision']:
                        return self.outcome(FUNCTIONAL_FAILURE, result, report, 'stagnation: no source change after feedback')
                    same += 1
                    if same >= self.profile.budget.stagnation_repeats:
                        return self.outcome(FUNCTIONAL_FAILURE, result, report, 'stagnation: same failures after repeated repairs')
                else:
                    same = 0
                # Failures that change a little each round never repeat exactly (real run: 16, 17,
                # 16, 17, 18 passing over 9 rounds, 99 minutes): rounds that add no passing test count.
                idle = rounds_without_progress(self.verifier.reports)
                limit = no_progress_limit(self.verifier.reports)
                if idle and requests_without_progress(self.verifier.reports, self.state.lead_requests()) >= limit:
                    return self.outcome(FUNCTIONAL_FAILURE, result, report,
                        f'stagnation: no new passing test in the last {limit} model requests')
                if idle >= self.profile.budget.stagnation_repeats:
                    return self.outcome(FUNCTIONAL_FAILURE, result, report,
                        f'stagnation: no new passing test in the last {idle} verification rounds')
                if persistent_only(self.verifier.reports):
                    return self.outcome(FUNCTIONAL_FAILURE, result, report,
                        f'stagnation: the remaining failures failed in each of the last {PERSISTENT_STOP} rounds')
                if near_done(self.verifier.reports):
                    return self.outcome(FUNCTIONAL_FAILURE, result, report, near_done_cause(self.verifier.reports))
                # 0: no fixed number of rounds; the stagnation checks above still stop a repair
                # loop that no longer changes the failures.
                if reached(self.verifier.rounds, self.profile.budget.max_verification_rounds):
                    return self.outcome(FUNCTIONAL_FAILURE, result, report, 'verification rounds exhausted')
                previous = report
                # Same session: conversation, budget, counters and services are preserved.
                repaired = ''
                if hasattr(self.agent, 'repair_in_parallel'):
                    repaired = await self.agent.repair_in_parallel(report, record_usage=True)
                # A large regression: the repair starts again from the files of the best round.
                rolled = roll_back(self.agent, self.verifier.reports)
                # A round that added no passing test: the next repair turn may reason more (loop.repair_reasoning).
                stronger = getattr(self.agent, 'repair_model', lambda: None)() if idle else None
                lead = self.agent.loop.model
                if stronger is not None:
                    self.agent.loop.model = stronger
                    self.agent._event('repair_reasoning', {'round': report['round'],
                        'reasoning': self.profile.repair_reasoning})
                try:
                    result = await self.agent.loop.run(rolled + feedback(report, repeated=same > 0,
                        remaining=self.remaining(), history=self.verifier.reports, workspace=self.state.workspace)
                        + repaired)
                finally:
                    self.agent.loop.model = lead
        except (asyncio.CancelledError, KeyboardInterrupt):
            return self.outcome(INTERRUPTED, result, cause='interrupted; completed file writes are retained')

    def can_continue(self):
        return (self.budget.remaining_seconds() > 0 and not self.budget.past_deadline()
            and not reached(self.state.requests, self.profile.max_requests)
            and not reached(self.budget.tokens, self.profile.budget.max_reported_tokens)
            and not reached(self.budget.tool_calls, self.profile.budget.max_tool_calls))
