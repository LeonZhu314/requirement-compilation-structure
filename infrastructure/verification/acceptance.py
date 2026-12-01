"""Independent acceptance suite, isolated from the workspace the agent can modify.

The oracle is the original requirements (scenarios, parent constraints, startup
data) and the external tests supplied with the task. Interfaces observed in the
running application only help locate elements: they never define correct behavior.
Supplementary tests are generated only for scenarios no independent test covers,
kept under a recorded version, and reviewed only against the requirement or the
environment, never adapted to an incorrect application output.
"""

import asyncio
from hashlib import sha256
from importlib import metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from infrastructure.runtime.execution import EnvironmentUnavailable, clean_environment
from infrastructure.runtime.messages import Message
from infrastructure.utils.processes import npm_command, process_options, stop_process
from .coverage import token
from infrastructure.requirements.contract import locator
from .results import ENVIRONMENT, clean, parse_playwright

SPEC = re.compile(r'\.(spec|test)\.[cm]?[jt]s$')
TITLE = re.compile(r'''\btest(?:\.(?!skip|fixme|only|describe)\w+)?\(\s*(['"`])((?:\\.|(?!\1).)+)\1''')
FENCE = re.compile(r'```(?:ts|typescript)?\s*\n(.*?)```', re.DOTALL)
FORBIDDEN = re.compile(r'\.(skip|only|fixme)\s*\(|process\.env|child_process|\brequire\s*\(')
# A control located by role and name: getByRole('link', { name: 'Orders' }) or a case-insensitive /^Orders$/i.
ROLE_USE = re.compile(r"""getByRole\(\s*['"](\w+)['"]\s*,\s*\{\s*name:\s*(?:'([^']+)'|"([^"]+)"|/\^?((?:\\.|[^/$])+)\$?/i?)""")
CLICKABLE = {'button', 'link', 'menuitem', 'tab'}


def role_uses(text):
    """(test title, role, lowercased name) of each control a test file locates by a single role."""
    uses, title = [], ''
    for line in text.splitlines():
        found = TITLE.search(line)
        if found:
            title = found.group(2)
        if '.or(' in line:      # The test accepts either role.
            continue
        for match in ROLE_USE.finditer(line):
            name = next(group for group in match.groups()[1:] if group is not None)
            if match.group(1) in CLICKABLE:
                uses.append((title, match.group(1), name.replace('\\', '').strip().lower()))
    return uses


IMPORT = re.compile(r'''^\s*import\s[^;]*?from\s*['"]([^'"]+)['"]''', re.MULTILINE)

CONFIG = '''// Host-owned configuration; the application under test cannot change it.
const { defineConfig } = require("@playwright/test");
if (!process.env.ACCEPTANCE_BASE_URL) throw new Error("The host acceptance runner sets ACCEPTANCE_BASE_URL");
module.exports = defineConfig({
  testDir: ".", outputDir: "./results/output", retries: 0,
  workers: Number(process.env.ACCEPTANCE_WORKERS || 1), fullyParallel: process.env.ACCEPTANCE_WORKERS > 1,
  forbidOnly: true, timeout: Number(process.env.ACCEPTANCE_TEST_TIMEOUT || 30000), expect: { timeout: 5000 },
  reporter: [["json"]],
  // A missing element fails after a few seconds instead of using the whole test timeout:
  // a real round spent 16 minutes mostly waiting on absent locators.
  use: { baseURL: process.env.ACCEPTANCE_BASE_URL, browserName: "chromium", headless: true,
    actionTimeout: Number(process.env.ACCEPTANCE_ACTION_TIMEOUT || 8000), navigationTimeout: 15000,
    screenshot: "only-on-failure", trace: "off" },
});
'''

# Requests at once while generating: reviews already go all at once without provider errors,
# and 17 files at 4 at a time took 5.7 minutes of the first round (real run).
GENERATION_CONCURRENCY = 16  # 93 files on full-Arcbench 12306 took 20 min at 8
# Each compile check is a Node process (Playwright + TypeScript, ~200-300 MB). Reviews and generation
# start them at once, and the thread pool alone allowed up to 32: on full-Arcbench Ctrip (v1.39, 78 reviews)
# the runner's container ran out of memory and the agent was killed (SIGKILL). The model calls stay parallel.
COMPILE_CONCURRENCY = 3
TEST_START = re.compile(r'''\btest(?:\.(?!describe)\w+)?\(\s*(['"`])''')
HELPER = re.compile(r'(?:async\s+function\s+(\w+)|(?:const|let)\s+(\w+)\s*=\s*async\b)')


# A file reviewed twice keeps its verdict: more reviews rewrote the oracle every round.
MAX_REVIEWS = 2
VARIABLE = re.compile(r'[0-9a-f]{8,}|\d+(?:\.\d+)?')
EXPECT = re.compile(r'\bexpect(?:\.soft)?\s*\(')
EXACT = re.compile(r'\bexact\s*:\s*true\b')


# Widget roles a generated test may only demand when the requirements write them (role=tab). Elsewhere the
# same control is as rightly a link or a button: Ctrip v1.37 oscillated 11 rounds between tests asking
# "Orders" as a button, a link and a menuitem, while the hidden tests used a link (and a menuitem for an
# unstated "Log out"). Idea from lean compiler v4.4 (unsupported_roles).
WIDGET_ROLES = ('menuitem', 'menuitemcheckbox', 'menuitemradio', 'tab', 'treeitem', 'switch')
OPENERS, CLOSERS = '([{', ')]}'


def bracket_pairs(source):
    """Index of each closing bracket -> index of its opening one, outside strings and comments."""
    pairs, stack, index, quote = {}, [], 0, None
    while index < len(source):
        char = source[index]
        if quote:
            if char == '\\':
                index += 1
            elif char == quote:
                quote = None
        elif char in '\'"`':
            quote = char
        elif char == '\\':
            index += 1
        elif source.startswith('//', index):
            end = source.find('\n', index)
            index = len(source) if end < 0 else end
            continue
        elif char in OPENERS:
            stack.append(index)
        elif char in CLOSERS and stack:
            pairs[index] = stack.pop()
        index += 1
    return pairs


def receiver_start(source, end, pairs):
    """Start of the expression a method call at `end` (its dot) is made on: page, menu, page.getByRole(...)."""
    index = end
    while index > 0:
        char = source[index - 1]
        if char in CLOSERS:
            if index - 1 not in pairs:
                return None
            index = pairs[index - 1]
        elif char.isalnum() or char in '_$.':
            index -= 1
        elif char.isspace() and source[index:end + 1].lstrip().startswith('.'):
            index -= 1          # A chain continued on the next line: page\n  .getByRole(...)
        else:
            break
    while index < end and source[index].isspace():
        index += 1
    return index if index < end else None


def relax_roles(source, stated):
    """Every getByRole of a widget role the requirements never state also accepts a link or a button."""
    roles = [role for role in WIDGET_ROLES if role not in stated]
    if not roles:
        return source
    call = re.compile(r"""\.getByRole\(\s*(['"])(""" + '|'.join(roles) + r""")\1\s*,""")
    pairs = bracket_pairs(source)
    closing = {opening: closing for closing, opening in pairs.items()}
    parts, position = [], 0
    for match in call.finditer(source):
        opening = source.index('(', match.start())
        end = closing.get(opening)
        start = receiver_start(source, match.start(), pairs)
        # Already one alternative of an .or(): written so by the author, or relaxed before a review.
        if end is None or start is None or start < position or source.startswith('.or(', end + 1) \
                or source[:start].rstrip().endswith('.or('):
            continue
        receiver, options = source[start:match.start()], source[match.end():end].strip()
        parts.append(source[position:start])
        parts.append(f"{receiver}.getByRole('link', {options}).or({receiver}.getByRole('button', {options}))"
            f".or({receiver}.getByRole('{match.group(2)}', {options}))")
        position = end + 1
    return ''.join(parts) + source[position:]


def weakened(before, after):
    """A correction must fix the cause, not loosen the oracle. Real run: 25 of 27 reviews
    "corrected" tests by dropping assertions and exact names the requirements state, and none
    found the real cause (data the application rightly rejected)."""
    lost = [label for label, pattern in (('assertions', EXPECT), ('exact names', EXACT))
        if len(pattern.findall(after)) < len(pattern.findall(before))]
    if lost:
        return ('The correction removes ' + ' and '.join(lost) + ' of the original test. Fix the cause of the failure '
            'and keep every assertion and exact locator.')
    return None


def changing_title(source):
    """A title built at run time (a date, a random value) differs between the process that
    lists the tests and the one that runs them: Playwright then reports "Test not found in
    the worker process" whatever the application does (real run: 17 rounds on it)."""
    for match in TITLE.finditer(source):
        following = source[match.end():match.end() + 40].lstrip()
        if (match.group(1) == '`' and '${' in match.group(2)) or not following.startswith(','):
            return ('Every test title must be one constant string literal (no ${...}, no concatenation, no '
                f'variable): the title starting with {match.group(2)[:50]!r} changes between runs, so the test '
                'can never be found. Put changing values in the test body.')
    return None


def unopened(source):
    """Every test must open the application (page.goto, directly or through a helper
    defined in the file): a browser page starts on about:blank."""
    starts = [match.start() for match in TEST_START.finditer(source)]
    if not starts:
        return None
    preamble = source[:starts[0]]
    helpers = []
    for match in HELPER.finditer(preamble):
        name = match.group(1) or match.group(2)
        following = HELPER.search(preamble, match.end())
        if 'goto(' in preamble[match.end():following.start() if following else len(preamble)]:
            helpers.append(name)
    hooks = re.search(r'\btest\.beforeEach\s*\(', source) and 'goto(' in source.split('test.beforeEach', 1)[1].split('test(', 1)[0]
    if hooks:
        return None
    for start, end in zip(starts, starts[1:] + [len(source)]):
        body = source[start:end]
        if 'goto(' not in body and not any(re.search(r'\b' + re.escape(name) + r'\s*\(', body) for name in helpers):
            title = re.match(r'''test(?:\.\w+)?\(\s*(['"`])(.{0,80}?)\1''', body)
            return ('Every test must first open the application with page.goto (a relative URL such as "/"): '
                f'the test {title.group(2) if title else ""!r} never navigates and would run on a blank page.')
    return None

AUTHOR = '''Write independent acceptance tests for ONE original requirement.
Derive every expected result from original_requirement, its Given/When/Then scenarios and its
ancestor constraints. observed_interfaces lists routes and accessible names seen in the running
application: use them only to locate elements. They are observations, not expectations; when the
requirement names a control, locate it by that required role/name even if it was not observed, so a
missing or misnamed control fails. Never weaken an outcome to match what the application shows.
referenced_requirements are the requirements the scenarios rely on (signing in, creating the
records a Given needs): drive those steps with their required_locators, and make every value you
enter satisfy their rules (minimum lengths, required fields, formats, limits). A test that enters
invalid data fails for the wrong reason. When a Given names example data (an existing record, a
"shared example" body), reuse that data. Statements describing how the evaluator's own tests build
data (for example that their titles append a run suffix) describe the test environment, not
behavior the application must add.
Use controls as browsers expose them: Playwright gives a password input the textbox role, so a
"Password"(role=textbox) is located like any other textbox; fill a date field with the format the
requirement shows, else YYYY-MM-DD; select options by their visible label.
required_locators are elements the requirement names with an explicit role: locate them exactly
that way (same role, same full name, exact: true), never by text or CSS instead; a locator written
with .or() accepts either role, keep it so. named_areas are parts of the page the scenario names
("Click Checkout in Order summary"): when a step acts or checks in one of them, scope the locator
inside it exactly as given; controls_inside_areas are located inside their area that way. A control whose role the requirement does not state is a button
(getByRole('button', {...})), also when it opens another page, unless the requirement calls it a link
or it opens a page from a navigation or from a menu a control opens (then a link; an action in such a
menu, such as Log out, is a menuitem); list entries the requirement lets be either keep
.or(). Check outcomes the
requirement states (texts, headings, list entries, persistence, placeholders it names), never markup it leaves open: no
assertion on extra headings, breadcrumbs, nesting or element counts the requirement does not mention.
The tests run in parallel against one shared database that keeps every record created by other
tests: give created data unique names and never assume a list contains only your records. A value
shared with other tests (a counter, score or reputation of a pre-existing account or record) can be
changed by them at any moment: read it just before your action and assert the change your action
causes as a lower bound (for example reputation >= before + 10), unless the requirement fixes the
exact value of a record only your test touches.
application_clock, when present, is the instant the requirements fix as "now" for the application
(it advances with elapsed time unless advances is false). Every expected date comes from the
requirement texts or from that instant, never from the machine date: no new Date() or Date.now() to
compute "today", a default date, a window or an expected timestamp. To check that a countdown runs,
read it twice a few seconds apart.
Assert a URL, redirect target or route only when the requirement states it; otherwise check the
visible outcome (headings, texts, list entries). Other tests of the same application cover other
requirements, so never assume a navigation the requirement leaves open.

Write one Playwright Test file in TypeScript: import { test, expect } from '@playwright/test'.
The tests are black-box: drive the real application through the browser with relative URLs
(a baseURL is configured), without mocks, injected state or database access. Data that the
requirement states as already existing is provided by the application's startup data; create any
other Given through the user interface with unique values (randomUUID from node:crypto), because
all tests of a run share one database.

Write exactly one test per entry of scenarios_to_cover; its title starts with the scenario id
followed by a colon. Cover the listed required_aspects of each scenario: rejections must verify the
rejected outcome did not take effect, identity checks need two distinct identities, refresh checks
must reload the page. After a change the requirement says is saved or kept (created, edited, voted,
pinned, paid), reload the page and check the change again. A record the requirement names ("Order
1042", a note by its title) is located by the element named after it, and counted with toHaveCount(1). Entries of a navigation menu ("Return
Home", "open Orders from navigation") are links located inside page.getByRole('navigation').
Locate every element the requirement names by its role and exact name without .first(), .last() or
.nth(): the evaluator requires exactly one match, so two elements with the same role and name (an
image link and a title link to the same product, a section and a field both named "Comment") must
fail your test too. Use .first() only to pick any one of a list the requirement does not single out.
When a step follows a link or button and the scenario then names what is visible, check it on the page that
action opens, before any other navigation. A page or part the scenario says opens, displays or is shown ("Order confirmation displays", "returns with
Popular Products") is checked by its heading (getByRole('heading', { name, exact: true })). A validation
message is checked as getByRole('alert') inside the form or region of its field. A text the scenario says is
displayed (a status, a route, a condition) is checked as written there, as the exact text of one element
(getByText(text, { exact: true })) inside the region it names: added punctuation or symbols must fail the test. A menu a control opens is
getByRole('menu') with its entries inside (a link for an entry that opens a page, a menuitem for an action). Entries of a navigation or menu are located by a case-insensitive exact
name (getByRole('link', { name: /^Clothes$/i })): two entries differing only by case must fail the test. Assert user-visible business outcomes, not styling or unspecified internals.
Do not use test.skip, test.only, test.fixme, fixed sleeps, process.env or other modules.
Reply with the complete file in a single ```ts fenced block and nothing else.'''

REVIEWER = '''Review a generated acceptance test that failed against the application.
The original requirement, its ancestors and referenced_requirements (the requirements its steps
rely on, such as signing in or creating a record) are the authority; required_locators are the
exact roles and names they state. page_at_failure is the page the test saw when it failed (an
accessibility snapshot): read it first. A visible error message there (an alert, a validation
text) usually tells the cause. Decide whether the TEST is wrong: it enters data that a referenced
requirement rejects (too short, missing, malformed), contradicts a requirement, demands something
no requirement states (a specific role where the requirement allows another, a heading, link or
structure it never mentions; but a control the requirement names without a role is a button unless it
is called a link or opens a page from a navigation or a menu (then a link; an action in a menu is a
menuitem), so a test locating it as a button is right), never opens the application with page.goto before its first action
(a blank page), has a title that is not one constant string (the error "Test not found in the
worker process" means exactly that), or misuses the test environment (a locator that cannot match
a correctly named control, data that is not unique, an exact value of a counter, score or
reputation that tests running in parallel also change: expected 110, received 120).
Reloading a page or opening its URL directly is ordinary user behavior: an error text, raw JSON or a
blank page after a reload or a direct visit is an application fault, never a reason to remove the
reload or the visit from the test.
If the application or its environment is at fault, the failure must stand: reply KEEP followed by
one sentence. Otherwise reply with one sentence naming the cause seen on the page and quoting the
requirement or environment evidence, then the complete corrected file in a single ```ts fenced
block. Fix the cause; do not loosen what the requirements state: keep every assertion, every test
title, every required_locators role and exact name, and every exact visible text the requirements
give. An assertion on something no requirement states is replaced by an assertion of an outcome
the requirement does state, never simply deleted: a correction with fewer assertions or fewer
exact names is rejected. Never change an expected value merely to match the observed output.
A strict mode violation on an element the requirement names (two elements with that role and name)
is an application fault: reply KEEP. Never correct it with .first(), .last() or .nth().
agent_claim, when present, is the application developer's argument that the test is wrong. It is
a claim, not evidence: accept it only if the requirements and the page support it.'''


SNAPSHOT = re.compile(r'```yaml\r?\n(.*?)```', re.DOTALL)
TEST_NAME = re.compile(r'^- Name: (.+)$', re.MULTILINE)
PAGE_CHARS = 4000


def failure_pages(output):
    """(test file, test title) -> accessibility snapshot of the page when the test failed,
    from Playwright's error-context.md. Only the page is kept, never the test source the
    same file contains. Real run: the page showed "Question body is required (minimum 220
    characters)" for 8 failing tests; neither the reviewer nor the agent ever saw it."""
    pages = {}
    for path in Path(output).glob('*/error-context.md'):
        try:
            text = path.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        name = TEST_NAME.search(text)
        # The error message may hold a small snapshot of one element; the page is the largest.
        blocks = SNAPSHOT.findall(text.split('# Test source')[0])
        if not name or not blocks:
            continue
        parts = [part.strip() for part in name.group(1).split(' >> ')]
        page = max(blocks, key=len)
        main = page.find('\n- main')
        if len(page) > PAGE_CHARS and main > 0:
            page = page[main + 1:]  # The page content matters more than the banner.
        pages[(parts[0].replace('\\', '/'), parts[-1])] = page[:PAGE_CHARS]
    return pages


def alerts(page):
    """Texts of the alerts the page showed: usually why an action did not take effect. A page
    that is only a few lines (raw JSON, an error text) is returned whole: real run, 9 tests saw
    `{"error":"Invalid request"}` after a reload and the agent was only told "element not found"."""
    if len(page.strip()) <= 300 and not re.search(r'^\s*- (banner|main|navigation)\b', page, re.MULTILINE):
        return [clean('whole page: ' + ' '.join(line.strip().lstrip('- ') for line in page.splitlines() if line.strip()), 300)]
    lines, found = page.splitlines(), []
    for index, line in enumerate(lines):
        stripped = line.lstrip()
        if not re.match(r'- alert\b', stripped):
            continue
        indent, texts = len(line) - len(stripped), [stripped[2:]]
        for child in lines[index + 1:]:
            if len(child) - len(child.lstrip()) <= indent:
                break
            texts.append(child.strip().lstrip('- '))
        found.append(clean(' '.join(texts), 240))
    return found[:4]


def host_environment(extra=None):
    """Clean variables plus what a browser needs to find its installation and profile."""
    names = ('LOCALAPPDATA', 'APPDATA', 'USERPROFILE', 'HOME', 'TEMP', 'TMP', 'PLAYWRIGHT_BROWSERS_PATH')
    return {**clean_environment(), **{name: os.environ[name] for name in names if name in os.environ}, **(extra or {})}


async def host_run(argv, cwd, env, timeout):
    """Run a host-owned tool; its whole process tree is killed on timeout or cancellation."""
    holder = {}

    def work():
        with tempfile.TemporaryFile() as output:
            options = process_options()
            if os.name == 'nt':
                options['creationflags'] |= subprocess.CREATE_NO_WINDOW
            process = holder['process'] = subprocess.Popen([str(part) for part in argv], cwd=cwd, env=env,
                stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, **options)
            timed_out = False
            try:
                process.wait(timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                stop_process(process)
            output.seek(0)
            return process.returncode, output.read().decode('utf-8', 'replace'), timed_out
    try:
        return await asyncio.to_thread(work)
    except asyncio.CancelledError:
        if holder.get('process') and holder['process'].poll() is None:
            await asyncio.to_thread(stop_process, holder['process'])
        raise


class PlaywrightTooling:
    """Host-owned test runner shared by sessions; versioned with the installed browsers."""

    def __init__(self, root):
        self.version = metadata.version('playwright')
        # Python and npm releases share the minor version (same browser builds) but not
        # the patch number: an exact pin may name an npm version that does not exist.
        self.requirement = '~' + '.'.join(self.version.split('.')[:2]) + '.0'
        self.root = Path(root) / f'playwright-{self.version}'
        self.cli = self.root / 'node_modules/@playwright/test/cli.js'
        self.browser_checked = False

    async def ensure(self):
        if not hasattr(self, '_lock'):
            self._lock = asyncio.Lock()
        async with self._lock:
            return await self._ensure()

    async def _ensure(self):
        node = shutil.which('node')
        if not node:
            raise EnvironmentUnavailable('Node.js is required on the host to run acceptance tests')
        self.node = str(Path(node).resolve())
        if self.cli.is_file():
            return
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / 'package.json').write_text('{"name": "acceptance-tooling", "private": true}\n', encoding='utf-8')
        try:
            command = npm_command()
        except ValueError as error:
            raise EnvironmentUnavailable(str(error)) from error
        code, output, timed_out = await host_run([*command, 'install', '--no-audit', '--no-fund', '--no-save',
            f'@playwright/test@{self.requirement}'], self.root, host_environment(), 600)
        if code or timed_out or not self.cli.is_file():
            raise EnvironmentUnavailable('Cannot install the acceptance test runner: ' + clean(output[-1500:]))

    async def run(self, suite, files, base_url, timeout, test_timeout=30, list_only=False, workers=1):
        results = suite / 'results'
        results.mkdir(parents=True, exist_ok=True)
        report = results / f'report-{len(list(results.glob("report-*.json")))}.json'
        argv = [self.node, self.cli, 'test', '--config', suite / 'playwright.config.cjs', *files]
        if list_only:
            argv.append('--list')
            if getattr(self, '_compiles', None) is None:
                self._compiles = asyncio.Semaphore(COMPILE_CONCURRENCY)
            async with self._compiles:
                return await self._run(suite, files, base_url, timeout, test_timeout, list_only, workers, argv, report)
        return await self._run(suite, files, base_url, timeout, test_timeout, list_only, workers, argv, report)

    async def _run(self, suite, files, base_url, timeout, test_timeout, list_only, workers, argv, report):
        env = host_environment({'ACCEPTANCE_BASE_URL': base_url, 'PLAYWRIGHT_JSON_OUTPUT_NAME': str(report),
            'ACCEPTANCE_TEST_TIMEOUT': str(test_timeout * 1000), 'ACCEPTANCE_WORKERS': str(workers)})
        for attempt in range(2):
            code, output, timed_out = await host_run(argv, suite, env, timeout)
            missing_browser = "Executable doesn't exist" in output or (report.is_file()
                and "Executable doesn't exist" in report.read_text(encoding='utf-8', errors='replace'))
            if not missing_browser or self.browser_checked:
                break
            # The browser revision of this runner is installed once, on demand.
            self.browser_checked = True
            install = await host_run([self.node, self.cli, 'install', 'chromium'], self.root, host_environment(), 900)
            if install[0]:
                return {'status': ENVIRONMENT, 'tests': [], 'passed': 0, 'failed': 0, 'skipped': 0, 'flaky': 0,
                    'errors': ['Chromium installation failed: ' + clean(install[1][-1200:])]}
            report.unlink(missing_ok=True)
        text = report.read_text(encoding='utf-8', errors='replace') if report.is_file() else output
        parsed = parse_playwright(text, code)
        if timed_out:
            parsed['status'] = 'failed'
            parsed['errors'] = [*parsed['errors'], f'Acceptance suite exceeded {timeout}s']
        parsed['returncode'], parsed['output_tail'] = code, clean(output[-2000:], 2000)
        if not list_only:
            # Read now: the next run clears the output directory.
            pages = failure_pages(suite / 'results' / 'output')
            for test in parsed['tests']:
                page = pages.get((test['file'].replace('\\', '/'), test['title'].split(' › ')[-1]))
                if page and test['status'] != 'passed':
                    test['page'], test['alerts'] = page, alerts(page)
        return parsed


class AcceptanceSuite:
    def __init__(self, directory, catalog, registry, settings, input_dir):
        self.directory, self.catalog, self.registry, self.settings = Path(directory), catalog, registry, settings
        self.input_tests = Path(input_dir) / 'tests' if input_dir else None
        self.files = {}      # suite-relative path -> {origin, sha256, source_sha256?}
        self.titles = {}     # spec path -> [test titles]
        self.reviews = []
        self.reviewed = set()
        self.review_attempts = {}
        self.disputed = set()  # Generated files set aside: their reviews judged them wrong, twice.
        self.generation_failures = {}
        self.assembled = False

    def assemble(self):
        """Copy the supplied external tests once; they are never edited or reviewed."""
        if self.assembled:
            return
        self.directory.mkdir(parents=True, exist_ok=True)
        previous = {}
        try:
            previous = json.loads((self.directory / 'manifest.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            pass
        # A resumed session keeps the recorded version of its generated tests.
        for relative, item in previous.get('files', {}).items():
            path = self.directory / relative
            if item.get('origin') == 'generated' and path.is_file() \
                    and sha256(path.read_bytes()).hexdigest() == item['sha256']:
                self._write(relative, path.read_bytes(), 'generated', requirement=item['requirement'])
        self.reviews = list(previous.get('reviews', []))
        self.disputed = {relative for relative in previous.get('disputed', []) if relative in self.files}
        self.generation_failures = dict(previous.get('generation_failures', {}))
        self._write('playwright.config.cjs', CONFIG.encode(), 'host')
        if self.settings.external_tests and self.input_tests and self.input_tests.is_dir():
            for source in sorted(self.input_tests.rglob('*')):
                relative = source.relative_to(self.input_tests).as_posix()
                if (source.is_symlink() or not source.is_file() or source.stat().st_size > 2_000_000
                        or source.suffix not in {'.ts', '.js', '.mjs', '.cjs', '.json'} or 'node_modules' in source.parts):
                    continue
                data = source.read_bytes()
                self._write('external/' + relative, data, 'external', source_sha256=sha256(data).hexdigest())
        self.assembled = True
        self._manifest()

    def _write(self, relative, data, origin, **extra):
        path = self.directory / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files[relative] = {'origin': origin, 'sha256': sha256(data).hexdigest(), **extra}
        if SPEC.search(relative):
            self.titles[relative] = [match.group(2) for match in TITLE.finditer(data.decode('utf-8', 'replace'))]

    def _manifest(self):
        manifest = {'version': self.version(), 'files': self.files, 'reviews': self.reviews,
            'generation_failures': self.generation_failures, 'disputed': sorted(self.disputed)}
        (self.directory / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding='utf-8')

    def version(self):
        return sha256(json.dumps({path: item['sha256'] for path, item in self.files.items()},
            sort_keys=True).encode()).hexdigest()

    def integrity(self):
        """Suite files and their originals must be exactly what the host recorded."""
        problems = []
        for relative, item in self.files.items():
            path = self.directory / relative
            if not path.is_file() or sha256(path.read_bytes()).hexdigest() != item['sha256']:
                problems.append(f'acceptance file altered: {relative}')
            if item['origin'] == 'external':
                original = self.input_tests / relative.removeprefix('external/')
                if not original.is_file() or sha256(original.read_bytes()).hexdigest() != item['source_sha256']:
                    problems.append(f'original external test altered: {relative}')
        return problems

    def specs(self):
        return sorted(self.titles)

    def covers(self, relative, title):
        text = (self.directory / relative).read_text(encoding='utf-8', errors='replace')
        header = '\n'.join(line for line in text.splitlines()[:8] if line.lstrip().startswith(('//', '/*', '*')))
        return self.registry.covers(title, header, Path(relative).name.split('.')[0])

    def stated_roles(self):
        source = getattr(self.catalog, 'source', '') or ''
        return set(re.findall(r'role=([a-z]+)', source))

    async def _write_relaxed(self, relative, source, requirement, compile_check):
        """Write a generated test with unstated widget roles relaxed; the file as written when that breaks it."""
        relaxed = relax_roles(source, self.stated_roles())
        self._write(relative, relaxed.encode('utf-8'), 'generated', requirement=requirement)
        problem = await compile_check(relative)
        if problem and relaxed != source:
            self._write(relative, source.encode('utf-8'), 'generated', requirement=requirement)
            problem = await compile_check(relative)
        return problem

    def role_conflicts(self):
        """Names that counted generated tests locate with different single roles: no page satisfies both."""
        roles = {}
        for relative, item in sorted(self.files.items()):
            if item['origin'] != 'generated' or relative in self.disputed or not SPEC.search(relative):
                continue
            text = (self.directory / relative).read_text(encoding='utf-8', errors='replace')
            for title, role, name in role_uses(text):
                scenario = title.split(':')[0].strip() or relative
                roles.setdefault(name, {}).setdefault(role, set()).add(scenario)
        return {name: {role: sorted(scenarios) for role, scenarios in sorted(found.items())}
            for name, found in roles.items() if len(found) > 1}

    def planned(self):
        """Ids some existing test is written for, before anything runs."""
        return {identity for relative, titles in self.titles.items() for title in titles
            for identity in self.covers(relative, title)}

    def uncovered(self):
        planned = self.planned()
        # A requirement-level external test does not prove each of its scenarios.
        return [sid for sid in self.catalog.scenarios if sid not in planned and sid not in self.generation_failures]

    def annotate(self, tests):
        for test in tests:
            relative = test['file'].replace('\\', '/')
            test['covers'] = self.covers(relative, test['title']) if relative in self.files else []
            test['origin'] = self.files.get(relative, {}).get('origin')
            test['key'] = relative + ' › ' + test['title']
        return tests

    # ----- supplementary generation -------------------------------------------------

    def generated_path(self, requirement):
        return 'generated/' + sha256(requirement.encode()).hexdigest()[:12] + '.spec.ts'

    @staticmethod
    def opens_application(source):
        return unopened(source) is None

    def validate(self, source, scenarios):
        if FORBIDDEN.search(source):
            return 'Do not use skip/only/fixme, process.env, require or child processes'
        modules = set(IMPORT.findall(source))
        if modules - {'@playwright/test', 'node:crypto'}:
            return 'Import only @playwright/test and node:crypto'
        titles = [match.group(2) for match in TITLE.finditer(source)]
        for sid in scenarios:
            if sum(bool(token(sid).search(title)) and title.startswith(sid) for title in titles) != 1:
                return f'Write exactly one test whose title starts with "{sid}:"'
        if len(titles) != len(scenarios):
            return 'Write tests only for scenarios_to_cover'
        return changing_title(source) or unopened(source)

    def task(self, requirement, scenarios, interfaces):
        context = self.catalog.read(requirement, record=False)
        clock = self.catalog.benchmark_clock()
        return {'original_requirement': context['requirement'],
            'ancestor_requirements': context['ancestor_requirements'],
            'referenced_requirements': self.catalog.referenced_context(requirement, scenarios),
            'scenarios_to_cover': scenarios,
            'required_aspects': {sid: self.registry.entries[sid]['required_aspects'] for sid in scenarios},
            'required_locators': [locator(entry) for entry in self.catalog.contract_for(requirement)],
            'named_areas': self.catalog.areas_for(requirement, scenarios),
            'controls_inside_areas': self.catalog.controls_inside_for(requirement, scenarios),
            'observed_interfaces': {'notice': 'Observations to locate elements; not expected behavior.', **interfaces},
            **({'application_clock': clock} if clock else {})}

    async def generate(self, model, budget, interfaces, compile_check):
        """One request per requirement that still has scenarios without an independent test."""
        if not self.settings.generate:
            return []
        groups = {}
        uncovered = self.uncovered()
        for sid in uncovered[:self.settings.max_generated_scenarios or len(uncovered)]:  # 0: every scenario.
            groups.setdefault(self.catalog.scenarios[sid][0], []).append(sid)
        created = []

        async def one(requirement, scenarios):
            relative = self.generated_path(requirement)
            messages = [Message('system', AUTHOR),
                Message('user', json.dumps(self.task(requirement, scenarios, interfaces), ensure_ascii=False))]
            problem = None
            for attempt in range(2):
                budget.reserve_request('acceptance_generation', final=True)
                response = await model.respond(messages, [])
                budget.record_usage(response.usage, 'acceptance_generation')
                found = FENCE.search(response.content or '')
                source = found.group(1) if found else ''
                problem = ('Reply with the complete file in one ```ts fenced block' if not source or
                    response.finish_reason != 'stop' else self.validate(source, scenarios))
                if not problem:
                    problem = await self._write_relaxed(relative, source, requirement, compile_check)
                if not problem:
                    created.append(relative)
                    break
                self._discard(relative)
                messages += [Message('assistant', response.content or '(empty)'),
                    Message('user', 'The file was rejected: ' + problem[:1500] + '\nReply with the corrected complete file.')]
            if problem:
                # An explicit gap: these scenarios stay `missing`, never silently passing.
                for sid in scenarios:
                    self.generation_failures[sid] = problem[:300]

        # Requirements are independent: their files are written concurrently, a few at a time.
        limit = asyncio.Semaphore(GENERATION_CONCURRENCY)

        async def bounded(requirement, scenarios):
            async with limit:
                await one(requirement, scenarios)
        results = await asyncio.gather(*(bounded(r, s) for r, s in groups.items()), return_exceptions=True)
        self._manifest()
        for result in results:
            if isinstance(result, BaseException):
                raise result  # Budget or provider stop: reported by the verifier as before.
        return sorted(created)

    def _discard(self, relative):
        (self.directory / relative).unlink(missing_ok=True)
        self.files.pop(relative, None)
        self.titles.pop(relative, None)

    def stated_missing(self, relative, errors):
        """Elements whose role and name the requirement states and that a failing test of this file
        located in vain: the application lacks them or renders them otherwise."""
        requirement = self.files.get(relative, {}).get('requirement')
        if not requirement:
            return []
        text = '\n'.join(str(error) for error in errors or [])
        found = []
        for entry in self.catalog.contract_for(requirement):
            if entry.get('pattern') or entry.get('alternatives') or not entry.get('name'):
                continue
            shown = f"{entry['name']!r} (role={entry['role']})"
            if f"getByRole('{entry['role']}', {{ name: {entry['name']!r}" in text and shown not in found:
                found.append(shown)
        return found

    def dispute(self, relative, errors=()):
        """True when a still-failing generated file is set aside: it was reviewed the maximum
        number of times and every review corrected it, yet it still fails. One KEEP (the
        application is at fault) or a refused, loosening correction keeps it counted (real run: a
        KEEP then a refused correction set aside a test showing a real defect). A test failing on an
        element whose role and name the requirement states is never set aside (real run: the
        "Terms and conditions"(role=link) was a button, and the test asking for the link was)."""
        if errors and self.stated_missing(relative, errors):
            self.disputed.discard(relative)
            return False
        if relative in self.disputed:
            return True
        if self.review_attempts.get(relative, 0) < MAX_REVIEWS:
            return False
        decisions = [record['decision'] for record in self.reviews if record['file'] == relative]
        if not decisions or any(decision != 'corrected' for decision in decisions):
            return False
        self.disputed.add(relative)
        self._manifest()
        return True

    def scenarios_of(self, relative):
        return [sid for sid in self.catalog.scenarios
            if any(title.startswith(sid) for title in self.titles.get(relative, []))]

    def file_for(self, scenario):
        """The generated file whose test covers a scenario id."""
        return next((relative for relative, titles in self.titles.items()
            if self.files.get(relative, {}).get('origin') == 'generated'
            and any(title.startswith(scenario) for title in titles)), None)

    async def review(self, model, budget, relative, failures, compile_check, claim=None):
        """Requirement-grounded review of one failing generated file, once per evidence.
        `claim`: the agent's argument that the test is wrong; it earns one extra review."""
        item = self.files.get(relative)
        if not item or item['origin'] != 'generated':
            return False
        # Durations, generated identifiers and line numbers differ on every run of the same
        # failure: without them, the same failure is not reviewed again each round.
        fingerprint = (relative, item['sha256'], claim, tuple(sorted(VARIABLE.sub('#', str(error))[:300]
            for test in failures for error in test['errors'])))
        attempts = self.review_attempts.get(relative, 0)
        if fingerprint in self.reviewed or attempts >= MAX_REVIEWS + (1 if claim else 0):
            return False
        self.reviewed.add(fingerprint)
        self.review_attempts[relative] = attempts + 1
        before = (self.directory / relative).read_text(encoding='utf-8')
        requirement = item['requirement']
        context = self.catalog.read(requirement, record=False)
        scenarios = self.scenarios_of(relative)
        payload = {'original_requirement': context['requirement'], 'ancestor_requirements': context['ancestor_requirements'],
            'referenced_requirements': self.catalog.referenced_context(requirement, scenarios),
            'required_locators': [locator(entry) for entry in self.catalog.contract_for(requirement)],
            'test_file': before, 'failures': [{'title': test['title'], 'errors': test['errors'],
                'page_at_failure': test.get('page') or 'not captured'} for test in failures]}
        if claim:
            payload['agent_claim'] = claim[:1500]
        budget.reserve_request('test_review', final=True)
        response = await model.respond([Message('system', REVIEWER),
            Message('user', json.dumps(payload, ensure_ascii=False))], [])
        budget.record_usage(response.usage, 'test_review')
        found = FENCE.search(response.content or '')
        reason = clean((response.content or '').split('```')[0], 400)
        record = {'file': relative, 'before': item['sha256'], 'decision': 'kept', 'reason': reason,
            **({'claim': claim[:300]} if claim else {})}
        changed = False
        if found and response.finish_reason == 'stop' and not (response.content or '').lstrip().startswith('KEEP'):
            source = found.group(1)
            problem = self.validate(source, scenarios) or weakened(before, source)
            if not problem:
                problem = await self._write_relaxed(relative, source, requirement, compile_check)
            if problem:
                self._write(relative, before.encode('utf-8'), 'generated', requirement=requirement)
                record.update(decision='rejected_correction', problem=problem[:300])
            else:
                changed = True
                self.disputed.discard(relative)  # A corrected test gets its verdict back.
                record.update(decision='corrected', after=self.files[relative]['sha256'])
        self.reviews.append(record)
        self._manifest()
        return changed
