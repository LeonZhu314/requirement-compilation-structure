"""Parallel sub-agents for independent parts of the application, and for repairs.

The model's output speed bounds the run (a real run spent 75 % of its time waiting for
about 32 output tokens per second). Independent parts written by concurrent sessions
multiply that throughput. Following Co-Coder (2026), parallelism pays off only with
cohesive partitions: the lead agent first writes the shared contract, then gives each
sub-agent a group of related files it alone may write. Sub-agents only read and write
files; the lead integrates and verifies.

Repairs are partitioned by feature area instead of by file: the failures of one verification
round are split into groups of neighbouring requirements, and each group is repaired by its
own session at the same time. Such sessions may touch the same file (a shared API router), so
they change existing files with exact edits, which apply to the current text; a whole rewrite
of a file that changed since the session read it is refused.
"""

import asyncio
from dataclasses import replace
from hashlib import sha256
import json
import re

from .files import WorkspaceFiles, protected, source_files
from .messages import Message
from .state import SessionState

SUB_TOOLS = ('read_file', 'read_files', 'list_files', 'search_text', 'read_artifact', 'write_file', 'write_files',
    'edit_file', 'apply_patch', 'requirement_catalog', 'read_requirement', 'view_image', 'find_symbol', 'read_skill')
# Concurrent sessions: as many as the test generation already sends to the provider at once. The work
# grows with the application, so the number of sessions does too, up to this ceiling.
MAX_TASKS = 8
FAILURES_PER_REPAIR = 4  # A repair session gets a few failures: more failures, more sessions.
SUB_MAX_REQUESTS = 60  # Per sub-agent and per task; more tasks can always be delegated.
REPAIR_MAX_REQUESTS = 30  # One feature area's failures; the lead verifies and can repair further.

INSTRUCTIONS = '''You are one of several developers writing the same application in parallel.
You own only these paths: {paths}. The others write the rest at the same time: never create or change a file
outside your paths (such writes are refused). Do not run commands, servers or checks; you have no command tool.
The lead developer integrates every part, then builds and verifies the application.

Shared contract decided by the lead (follow it exactly, it is what the other parts rely on):
{contract}

Read the existing files you depend on (contract files, building blocks), all in one read_files call. Then write all
your files, preferably in one write_files call. Use the workspace building blocks instead of rewriting them. Keep the
exact labels, texts and routes the requirements state. Finish with a short reply and no tool call: the files you
wrote, what they export (components, functions, routes) and anything the lead must still connect.'''

REPAIR_INSTRUCTIONS = '''You are one of several developers repairing the same application in parallel. Each of you
repairs the failing acceptance tests of other feature areas, at the same time, possibly in the same files. Change
existing files with apply_patch or edit_file (small exact edits apply to the current text, so they never undo
another developer's change); a whole rewrite of an existing file is refused when it changed since you read it.
Do not run commands, servers or checks; you have no command tool. Afterwards the lead developer builds the
application and runs every test again.

For each failure, find its cause in the code (page, API route, database, startup data) from the error, what the page
showed and the accessibility snapshot of the page when the test failed. Correct the cause as the requirement states
it, for every user and record, never as a special case for one test. Read the files you need at once with
read_files and group your edits in one apply_patch. A generated test can be wrong: when the page shows the
application rightly rejecting what the test entered, or the test demands what no requirement states, leave the
application unchanged for it. Finish with a short reply and no tool call: per scenario, the cause and the change
you made, or why the test is wrong (quote the requirement text).'''


def acceptance_rules(workflow):
    """The conventions the acceptance tests rely on (roles, names, native controls), from the lead's workflow:
    sub-agents write and repair pages too, and pages written without them failed hidden tests."""
    start = workflow.find('Rules the external acceptance tests rely on')
    if start < 0:
        return ''
    end = len(workflow)
    for marker in ('\n- Record each cause', '\nWrite in parallel'):
        index = workflow.find(marker, start)
        if 0 <= index < end:
            end = index
    return workflow[start:end].strip()[:12000]


def scopes_valid(tasks):
    """Every task writes its own disjoint, writable paths."""
    seen = []
    for task in tasks:
        paths = task['write_paths']
        if not paths:
            raise ValueError(f'Task {task["id"]} needs at least one write path')
        for path in paths:
            clean = path.strip().strip('/')
            if not clean or '..' in clean.split('/') or protected(clean):
                raise ValueError(f'Task {task["id"]}: {path!r} is not a writable application path')
            for other_task, other in seen:
                if clean == other or clean.startswith(other + '/') or other.startswith(clean + '/'):
                    raise ValueError(f'Tasks {other_task} and {task["id"]} would both write {clean}: give each task '
                        'its own files or directories')
            seen.append((task['id'], clean))
    if len({task['id'] for task in tasks}) != len(tasks):
        raise ValueError('Task ids must be unique')


def normal(path):
    path = path.replace('\\', '/').strip()
    while path.startswith('./'):
        path = path[2:]
    return path.strip('/')


class ScopedFiles(WorkspaceFiles):
    """Workspace files a sub-agent may read anywhere but write only inside its paths."""

    def __init__(self, root, artifacts, prefixes, scope):
        super().__init__(root, artifacts, prefixes)
        self.scope = tuple(path.strip().strip('/') for path in scope)

    def path(self, relative, write=False):
        target = super().path(relative, write)
        if write:
            clean = relative.strip().lstrip('./').strip('/')
            if not any(clean == scope or clean.startswith(scope + '/') for scope in self.scope):
                raise ValueError(f'WRITE_OUTSIDE_SCOPE: you own only {", ".join(self.scope)}; another developer '
                    f'owns {relative}. Mention what it needs in your final reply instead.')
        return target


class SharedFiles(WorkspaceFiles):
    """Workspace files several sessions change at once (optimistic concurrency): exact edits apply to the
    current text; a whole rewrite of an existing file needs the version this session last read or wrote."""

    def __init__(self, root, artifacts, prefixes):
        super().__init__(root, artifacts, prefixes)
        self.seen = {}
        self.exact = False

    def digest(self, path):
        return sha256(self.text(path).encode()).hexdigest()

    def read(self, path, start_line=1, end_line=None):
        result = super().read(path, start_line, end_line)
        self.seen[normal(path)] = result['sha256']
        return result

    def fresh(self, path):
        if self.exact or not self.path(path, write=True).exists():
            return
        if self.seen.get(normal(path)) != self.digest(path):
            raise ValueError(f'FILE_CHANGED: {path} changed since you read it (another developer repairs it too). '
                'Change it with apply_patch or edit_file, or read it again before rewriting it whole.')

    def write(self, path, content, expected_sha256=None):
        self.fresh(path)
        result = super().write(path, content, expected_sha256)
        self.seen[normal(path)] = result['sha256']
        return result

    def write_many(self, files):
        for item in files:  # Nothing is written when one rewrite is stale.
            self.fresh(item['path'])
        return super().write_many(files)

    def edit(self, path, operation, new_content, old_content=''):
        self.exact = True
        try:
            return super().edit(path, operation, new_content, old_content)
        finally:
            self.exact = False

    def patch(self, changes):
        self.exact = True
        try:
            return super().patch(changes)
        finally:
            self.exact = False


def snapshot(workspace, scopes=None):
    return {relative: sha256(path.read_bytes()).hexdigest() for relative, path in source_files(workspace)
        if scopes is None or any(relative == scope or relative.startswith(scope + '/') for scope in scopes)}


def sub_profile(lead, tasks, limit):
    profile, state = lead.profile, lead.state
    optional = {'view_image', 'find_symbol', 'read_skill'}  # Only when the lead has them too.
    allowed = tuple(name for name in SUB_TOOLS if name not in optional or name in profile.tools)
    remaining = max(0, profile.max_requests - state.requests) // tasks if profile.max_requests else 0
    if profile.max_requests and remaining < 3:
        raise ValueError('Not enough model requests remain for sub-agents')
    return replace(profile, tools=allowed, max_requests=min(limit, remaining or limit))


async def run_session(lead, identity, profile, files, system, prompt):
    """One sub-agent session on the shared workspace; returns its status, reply, state and budget."""
    from .loop import AgentLoop
    from .tools import ToolContext, ToolRegistry
    state = lead.state
    sub_state = SessionState(lead.context.workspace, id=identity, state_root=state.state_directory / 'subagents')
    registry = ToolRegistry(ToolContext(lead.context.workspace, sub_state.id, profile.tools), sub_state, profile,
        lead.catalog)
    # Shared with the lead: artifacts, the execution mirror (file edits stay in sync)
    # and nothing that can start or stop a process.
    registry.artifacts, registry.processes = lead.artifacts, lead.processes
    files.artifacts = lead.artifacts
    registry.files = files
    registry.vision_factory = lead.vision_factory

    async def nothing():
        return None
    registry.cancel_actions = nothing
    model = lead.model_factory()
    loop = AgentLoop(sub_state, model, registry, profile)
    loop.budget.clock = lead.budget.clock if lead.budget else loop.budget.clock
    if lead.event_sink:
        loop.on_event = lambda kind, data: lead.event_sink('subagent', {'task': identity, 'kind': kind,
            **({key: data[key] for key in ('name', 'code') if key in data})})
    sub_state.messages.append(Message('system', system))
    try:
        result = await loop.run(prompt)
        status, reply = result.status, result.content
    except Exception as error:  # One failed part never discards the others.
        status, reply = 'failed', f'{type(error).__name__}: {str(error)[:300]}'
    finally:
        await model.aclose()
    return status, reply, sub_state, loop.budget


def record(lead, sub_state, budget):
    """The sub-sessions' cost belongs to the run. Their usage joins the lead's state; the lead's loop
    records it in the budget when a tool call started them (see repair for the other case)."""
    state = lead.state
    state.usage.extend(sub_state.usage)
    state.requests += sub_state.requests
    state.auxiliary_requests += sub_state.requests
    if lead.budget:
        lead.budget.requests['subagent'] = lead.budget.requests.get('subagent', 0) + sub_state.requests
        lead.budget.tool_calls += budget.tool_calls


def system_prompt(lead, instructions):
    rules = acceptance_rules(lead.profile.workflow)
    notes = getattr(lead, 'shared_notes', '') or ''
    return '\n\n'.join(part for part in (lead.profile.role, instructions, rules, notes.strip()) if part)


def building_blocks(lead):
    guide = lead.context.workspace / 'BUILDING_BLOCKS.md'
    blocks = guide.read_text(encoding='utf-8')[:8000] if guide.is_file() else ''
    return f'\n\nWorkspace building blocks (BUILDING_BLOCKS.md):\n{blocks}' if blocks else ''


def requirement_texts(lead, identities, limit=60000):
    """Each listed requirement with everything below it: a feature area id gives the whole area."""
    texts = {}
    for identity in identities[:20]:
        try:
            found = lead.catalog.read(identity, record=False, descendants=True) if lead.catalog else None
            texts[identity] = found and {'requirement': found['requirement'],
                'below': found.get('descendant_requirements', [])}
        except ValueError:
            texts[identity] = 'unknown requirement id'
    return json.dumps(texts, ensure_ascii=False)[:limit]


async def delegate(lead, contract, tasks):
    """Run each task in its own session, all at once; return their reports in task order."""
    if not 1 <= len(tasks) <= MAX_TASKS:
        raise ValueError(f'Delegate between 1 and {MAX_TASKS} tasks at once')
    scopes_valid(tasks)
    profile = sub_profile(lead, len(tasks), SUB_MAX_REQUESTS)
    lead.delegated = True
    blocks = building_blocks(lead)

    async def run(task):
        scopes = [path.strip().strip('/') for path in task['write_paths']]
        before = snapshot(lead.context.workspace, scopes)
        system = system_prompt(lead, INSTRUCTIONS.format(paths=', '.join(scopes), contract=contract.strip()[:12000]))
        prompt = (f'Your task ({task["id"]}): {task["task"]}\n\nRequirements for this part:\n'
            + requirement_texts(lead, task.get('requirements', [])) + blocks)
        files = ScopedFiles(lead.context.workspace, lead.artifacts, lead.context.protected, scopes)
        status, reply, sub_state, budget = await run_session(lead, f'{task["id"]}', profile, files, system, prompt)
        after = snapshot(lead.context.workspace, scopes)
        changed = sorted(path for path in after.keys() | before.keys() if after.get(path) != before.get(path))
        return task, status, reply, changed, sub_state, budget

    results = await asyncio.gather(*(run(task) for task in tasks))
    reports = []
    for task, status, reply, changed, sub_state, budget in results:
        record(lead, sub_state, budget)
        reports.append({'id': task['id'], 'status': status, 'files_changed': changed, 'requests': sub_state.requests,
            'reply': (reply or '')[:4000]})
    return {'tasks': reports, 'accepted': False,
        'notice': 'Parts were written in parallel and are not verified. Integrate them (routes, navigation, shared '
            'imports), then run verify_application (kind all).'}


def natural(identity):
    return [int(part) if part.isdigit() else part for part in re.split(r'(\d+)', identity)]


def repair_groups(failures, area_of, max_tasks=MAX_TASKS):
    """Failures split into at most `max_tasks` groups of neighbouring feature areas, balanced by count."""
    areas = {}
    for failure in failures:
        areas.setdefault(area_of(failure), []).append(failure)
    keys = sorted(areas, key=natural)
    count = min(max_tasks, len(keys), max(2, -(-len(failures) // FAILURES_PER_REPAIR)))
    if count < 2:
        return [failures] if failures else []
    target = len(failures) / count
    groups, current = [], []
    for index, key in enumerate(keys):
        current.extend(areas[key])
        left_keys, left_groups = len(keys) - index - 1, count - len(groups) - 1
        if left_groups and (len(current) >= target or left_keys == left_groups):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def describe_failure(failure):
    covers = ', '.join(failure.get('covers') or []) or 'no scenario id'
    lines = [f'- Scenario {covers}, test "{failure.get("title") or failure.get("key")}":']
    errors = '\n'.join(str(error) for error in failure.get('errors') or [] if error).strip()
    if errors:
        lines.append('  Error: ' + errors[:1500].replace('\n', '\n  '))
    if failure.get('page_alerts'):
        lines.append('  The page showed: ' + '; '.join(failure['page_alerts'])[:400])
    page = failure.get('page')
    if page:
        lines.append('  Page when it failed (accessibility snapshot):\n  ' + str(page)[:2500].replace('\n', '\n  '))
    return '\n'.join(lines)


async def repair(lead, groups, requirements_of):
    """Repair each group of failures in its own session, all at once; return their reports."""
    profile = sub_profile(lead, len(groups), REPAIR_MAX_REQUESTS)
    system = system_prompt(lead, REPAIR_INSTRUCTIONS)
    blocks = building_blocks(lead)
    listing = [relative for relative, _ in source_files(lead.context.workspace)][:400]
    before = snapshot(lead.context.workspace)

    async def run(index, failures):
        identities = sorted({rid for failure in failures for rid in requirements_of(failure)}, key=natural)
        prompt = ('Failing acceptance tests to repair:\n' + '\n'.join(describe_failure(f) for f in failures)
            + '\n\nRequirements of these scenarios:\n' + requirement_texts(lead, identities, 40000)
            + '\n\nApplication source files:\n' + '\n'.join(listing) + blocks)
        files = SharedFiles(lead.context.workspace, lead.artifacts, lead.context.protected)
        status, reply, sub_state, budget = await run_session(lead, f'repair-{index + 1}', profile, files, system, prompt)
        return failures, status, reply, sub_state, budget

    results = await asyncio.gather(*(run(index, failures) for index, failures in enumerate(groups)))
    after = snapshot(lead.context.workspace)
    reports = []
    for failures, status, reply, sub_state, budget in results:
        record(lead, sub_state, budget)
        reports.append({'scenarios': sorted({sid for f in failures for sid in f.get('covers') or []}, key=natural),
            'status': status, 'requests': sub_state.requests, 'reply': (reply or '')[:2500]})
    changed = sorted(path for path in after.keys() | before.keys() if after.get(path) != before.get(path))
    return {'repairs': reports, 'files_changed': changed}
