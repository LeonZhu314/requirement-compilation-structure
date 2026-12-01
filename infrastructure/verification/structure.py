"""Deterministic structure checks of the application, without the model (idea from lean compiler v4.4).

Two cheap checks find, in seconds, defects the hidden tests punish and the generated tests may miss
or contradict:

- static: a link or button whose role and name the requirements state ("Terms and conditions"(role=link))
  that the frontend sources only render with another role (a <button>);
- rendered: pages reached anonymously by following links, read as accessibility trees: two
  elements of the same role and name (ignoring case) inside one container, or two headings of the
  same name on a page. Tests require exactly one match (strict mode).

Real runs these would have caught: "Orders" a <button> in the account menu (Ctrip v1.37, 7 hidden
tests), "Terms and conditions" a <button> (PrestaShop v1.37), a second "Clothes" link hidden by
opacity under "CLOTHES" (PrestaShop v1.35, 27 tests), two "Shopping cart" headings (PrestaShop v1.37).
The results are findings for the agent; they never decide acceptance.
"""

from __future__ import annotations

import asyncio
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urlsplit

SOURCE_SUFFIXES = {'.tsx', '.jsx', '.ts', '.js'}
SKIPPED_PARTS = {'node_modules', 'dist', 'build', '.git', 'data'}
CLICKABLE = {'link', 'button', 'menuitem', 'tab'}
# <button ...>Text</button>, <Link ...>Text</Link>, <SubmitButton ...>Text</SubmitButton>: an element whose
# whole text is a literal. A component named ...Button renders a button, one named ...Link a link.
TAG = r'(a|button|(?:[A-Z]\w*)?(?:Button|Link))'   # Link and Button themselves included
ELEMENT = re.compile(r'<' + TAG + r'\b((?:[^<>{}]|\{[^{}]*\})*)>\s*([^<>{}]+?)\s*</\1>')
LABELLED = re.compile(r'<' + TAG + r'\b(?:[^<>{}]|\{[^{}]*\})*?\baria-label="([^"]+)"')


# "Order total: ¥530", "Free checked baggage: 20 kg": a label written before its value with a colon. Tests read the
# whole text of one element (getByText exact); full-Arcbench Ctrip v1.39 rendered <span>Order total</span><span>¥530
# </span> and failed 16 hidden tests.
LABEL_VALUE = re.compile(r'(?<![\w"“])([A-Z][a-z]+(?: [a-z]+){0,3}): (?=[¥$€£+]?\d)')


STEP_WORDS = {'Given', 'When', 'Then', 'And', 'But', 'Note', 'Example', 'Expected'}


def label_findings(workspace, requirements, limit=4):
    """Labels the requirements write as "Label: value" that the frontend shows only without the colon."""
    sources = '\n'.join(path.read_text(encoding='utf-8', errors='replace') for path in _sources(workspace))
    if not sources:
        return []
    labels = dict.fromkeys(label for label in LABEL_VALUE.findall(requirements or '') if label not in STEP_WORDS)
    split = [label for label in labels if re.search(r'>\s*' + re.escape(label) + r'\s*<', sources)
        and not re.search(re.escape(label) + r'\s*:', sources)]
    return [f'The requirements write "{label}: <value>" (e.g. "{example}"), but the sources show "{label}" without '
        'the colon, apart from its value. Tests match the whole text of one element: render "' + label + ': <value>" '
        'as the exact text of a single element.' for label, example in
        ((label, next(m.group(0) + m.string[m.end():m.end() + 8].split()[0] for m in LABEL_VALUE.finditer(requirements)
            if m.group(1) == label)) for label in split[:limit])]


def tag_role(tag):
    return 'link' if tag == 'a' or tag.endswith('Link') else 'button'
ROLE_ATTRIBUTE = re.compile(r'\brole="([a-z]+)"')
MAX_FINDINGS = 10


def _sources(workspace):
    root = Path(workspace) / 'frontend' / 'src'
    if not root.is_dir():
        return []
    files = []
    for path in sorted(root.rglob('*')):
        if path.suffix in SOURCE_SUFFIXES and path.is_file() and not SKIPPED_PARTS & set(path.parts) \
                and path.stat().st_size <= 400_000:
            files.append(path)
    return files


NAV_OPEN, NAV_CLOSE = re.compile(r'<(?:nav|NavMenu)\b'), re.compile(r'</(?:nav|NavMenu)>')


def in_navigation(text, position):
    """True inside a <nav> or NavMenu element of the same file (an approximation without a parser)."""
    before = text[:position]
    return len(NAV_OPEN.findall(before)) > len(NAV_CLOSE.findall(before))


def rendered_controls(workspace):
    """name -> [(role, 'file:line')] of every link or button whose name is a literal in the frontend,
    outside navigations: a navigation entry ("Log in" in the header) is another control than the
    form's button of the same name the requirement states (real Ctrip runs: both exist)."""
    found = {}
    for path in _sources(workspace):
        text = path.read_text(encoding='utf-8', errors='replace')
        relative = path.relative_to(workspace).as_posix()
        for pattern, name_group in ((ELEMENT, 3), (LABELLED, 2)):
            for match in pattern.finditer(text):
                attributes = match.group(0)
                if name_group == 3 and 'aria-label=' in match.group(2):
                    continue    # Its accessible name is the label, found by LABELLED.
                navigation = in_navigation(text, match.start())
                explicit = ROLE_ATTRIBUTE.search(attributes)
                role = explicit.group(1) if explicit else tag_role(match.group(1))
                name = ' '.join(match.group(name_group).split())
                line = text.count('\n', 0, match.start()) + 1
                found.setdefault(name, []).append((role, f'{relative}:{line}', navigation))
    return found


# 'shows the message "Passport number already exists."', 'displays "Please enter a valid search condition."'.
MESSAGE = re.compile(r'\b(?:message|messages|displays?|shows?|showing|prompts?|reads?|text|error|notice|feedback|toast)'
    r'\s+(?:the\s+)?(?:message\s+|text\s+|error\s+)?["“]([^"”\n]{6,160})["”](?!\s*\(\s*role)', re.I)

# Unquoted, as a scenario outcome: "Then: Origin and destination cannot be the same alert appears" (full-Arcbench
# Ctrip states its 14 validation messages so; never written, they failed their hidden tests).
APPEARS = re.compile(r'Then:\s+([A-Z][^.;"“”\n]{5,150}?)\s+(?:alert|status|message|error|notice)\s+'
    r'(?:appears|is shown|is displayed)\b')
ARTICLE = re.compile(r'(?:A|An|The|No|Some|Any|Each|Every|One)\s')


def message_findings(workspace, requirements, limit=6):
    """Messages the requirements quote that no source file (frontend, backend, startup data) contains word for word.
    Full-Arcbench 12306: "Please enter a valid search condition." and "Order submitted successfully." were never
    written; on 5 other delivered projects the check found nothing but one template ("Available stock: <number>")."""
    root = Path(workspace)
    parts = []
    for folder in ('frontend/src', 'backend/src'):
        base = root / folder
        if base.is_dir():
            parts += [p.read_text(encoding='utf-8', errors='replace') for p in sorted(base.rglob('*'))
                if p.is_file() and p.suffix in SOURCE_SUFFIXES | {'.sql', '.json'} and p.stat().st_size <= 2_000_000
                and not SKIPPED_PARTS & set(p.relative_to(base).parts)]
    if (root / 'SEED_DATA.json').is_file():
        parts.append((root / 'SEED_DATA.json').read_text(encoding='utf-8', errors='replace'))
    if not parts:
        return []
    text = '\n'.join(parts)
    stated = dict.fromkeys([*(m.strip() for m in MESSAGE.findall(requirements or '')),
        *(m.strip() for m in APPEARS.findall(requirements or '') if not ARTICLE.match(m))])
    stated = {m: None for m in stated if ' ' in m}
    absent = [m for m in stated if not re.search(r'[<>{}]', m) and m not in text and m.rstrip('.') not in text]
    return [f'The requirements quote the message "{m}", but no source file contains it: show it word for word where '
        'the requirement says.' for m in absent[:limit]]


def static_findings(workspace, contract, requirements=''):
    """Stated link or button roles the sources contradict. (A check for stated names absent from the
    sources was tried and dropped: on 8 delivered projects it reported only names built at run time,
    dates of a calendar and phrases the contract extraction took from steps.)"""
    entries = [entry for entries in contract.values() for entry in entries
        if not entry.get('pattern') and not entry.get('alternatives') and entry.get('name')]
    if not _sources(workspace):
        return []
    controls = rendered_controls(workspace)
    findings, seen = [], set()
    for entry in entries:
        name, role = entry['name'], entry['role']
        if (name, role) in seen:
            continue
        seen.add((name, role))
        uses = controls.get(name, [])
        # The stated role anywhere (a header link included) satisfies it; only uses outside navigations count
        # against it: a navigation entry is another control than the form's button of the same name.
        elsewhere = [(found, where) for found, where, navigation in uses if not navigation]
        if role in {'link', 'button'} and elsewhere and not any(found == role for found, _, _ in uses):
            others = sorted({found for found, _ in elsewhere})
            findings.append(f'"{name}" is role={role} in the requirements, but the sources render it only as '
                f'{" and ".join(others)} ({", ".join(where for _, where in elsewhere[:3])}). Tests locate it as a {role}: '
                f'render exactly that role there.')
    findings += container_findings(workspace, entries)
    findings += near_names(workspace, [entry for entry in entries if (entry['name'], entry['role']) in seen])
    findings += message_findings(workspace, requirements)
    findings += label_findings(workspace, requirements)
    return findings[:MAX_FINDINGS]


# Named containers: the roles the template blocks and native elements give the name they carry.
CONTAINER_ROLES = {'region', 'group', 'navigation', 'list', 'table', 'form', 'dialog', 'tablist', 'complementary',
    'banner', 'contentinfo', 'search', 'toolbar', 'menu', 'menubar', 'radiogroup', 'tree', 'grid'}
BLOCKS = {'Section': ('region', ('name', 'title')), 'NamedValue': ('region', ('label',)),
    'NavMenu': ('navigation', ('label',)), 'Tabs': ('tablist', ('label',)), 'Dialog': ('dialog', ('title',))}
NATIVE = {'section': 'region', 'nav': 'navigation', 'form': 'form', 'ul': 'list', 'ol': 'list', 'table': 'table',
    'fieldset': 'group', 'dialog': 'dialog', 'aside': 'complementary', 'header': 'banner', 'footer': 'contentinfo',
    'search': 'search', 'menu': 'list'}
OPENING = re.compile(r'<([A-Za-z][\w.]*)\b((?:[^<>{}]|\{[^{}]*\})*?)/?>')
LEGEND = re.compile(r'<legend\b[^<>]*>\s*([^<>{}]{2,120}?)\s*</legend>')


def attribute(attributes, name):
    match = re.search(r'(?<![\w-])' + name + r"""=(?:"([^"]*)"|\{\s*["'`]([^"'`$]*)["'`]\s*\})""", attributes)
    return (match.group(1) if match.group(1) is not None else match.group(2)) if match else None


def container_uses(workspace):
    """Literal container names in the frontend sources: name -> [(role, file:line)]."""
    uses = {}
    for path in _sources(workspace):
        text = path.read_text(encoding='utf-8', errors='replace')
        relative = path.relative_to(Path(workspace)).as_posix()
        for match in OPENING.finditer(text):
            tag, attributes = match.group(1), match.group(2)
            role = attribute(attributes, 'role')
            if tag in BLOCKS and not role:
                role, names = BLOCKS[tag]
                name = next((value for value in (attribute(attributes, key) for key in names) if value), None)
            else:
                role = role or NATIVE.get(tag)
                name = attribute(attributes, 'aria-label')
            if role in CONTAINER_ROLES and name and name.strip():
                line = text.count('\n', 0, match.start()) + 1
                uses.setdefault(name.strip(), []).append((role, f'{relative}:{line}'))
        for match in LEGEND.finditer(text):
            line = text.count('\n', 0, match.start()) + 1
            uses.setdefault(match.group(1).strip(), []).append(('group', f'{relative}:{line}'))
    return uses


def container_findings(workspace, entries):
    """A named container the requirements give one role and the sources another: "Economy fare"(role=group)
    written <Section title="Economy fare"> (a region) failed 20 hidden tests of full-Arcbench Ctrip (v1.39)."""
    uses = container_uses(workspace)
    findings, seen = [], set()
    for entry in entries:
        name, role = entry['name'], entry['role']
        if role not in CONTAINER_ROLES or (name, role) in seen or not uses.get(name):
            continue
        seen.add((name, role))
        if any(found == role for found, _ in uses[name]):
            continue
        others = sorted({found for found, _ in uses[name]})
        findings.append(f'"{name}" is role={role} in the requirements, but the sources render it as '
            f'{" and ".join(others)} ({", ".join(where for _, where in uses[name][:3])}). Tests locate it as a {role}: '
            f'render exactly that role (<div role="{role}" aria-label="{name}">).')
    return findings


# Texts a page shows or names an element with: JSX text, and the values of naming attributes or string literals.
JSX_TEXT = re.compile(r'>\s*([^<>{}\n][^<>{}]{2,200}?)\s*<')
LITERAL = re.compile(r'''(?:aria-label|alt|title|label|placeholder|name)=\{?["'`]([^"'`\n]{3,200})["'`]|["']([^"'\n]{3,200})["']''')
WORD = re.compile(r"[\w']+")
# Contract names that are scenario actions, not element names ("Click Add to cart", "Select M in Size").
ACTION = re.compile(r'^(?:Click|Select|Activate|Uncheck|Check|Open|Choose|Press|Follow|Enter|Type|Fill|Tap|Use) ')


def near_names(workspace, entries, limit=6):
    """Stated names the sources only contain in another wording: a near copy, never the exact name.
    Full-Arcbench 12306: the checkbox "I have read and agree to abide by Terms of Service and Privacy Policy of
    12306.cn." was written "I have read and agree to the Terms of Service and Privacy Policy" (6 hidden tests), and
    the image "12306 logo" was named "China Railway 12306 logo"."""
    texts = {}
    for path in _sources(workspace):
        text = path.read_text(encoding='utf-8', errors='replace')
        relative = path.relative_to(workspace).as_posix()
        for match in JSX_TEXT.finditer(text):
            texts.setdefault(' '.join(match.group(1).split()), f'{relative}:{text.count(chr(10), 0, match.start()) + 1}')
        for match in LITERAL.finditer(text):
            value = match.group(1) or match.group(2)
            texts.setdefault(' '.join(value.split()), f'{relative}:{text.count(chr(10), 0, match.start()) + 1}')
    findings, done = [], set()
    for entry in entries:
        name = ' '.join(entry['name'].split())
        count = len(WORD.findall(name))
        # Two short items joined by "and" ("M and White") are two controls the contract read as one name.
        if name in done or '{' in name or ACTION.match(name) or name in texts or count < 2                 or (' and ' in name and count <= 5):
            continue
        done.add(name)
        words = {word.lower() for word in WORD.findall(name)}
        best, score = None, 0.0
        for candidate in texts:
            other = {word.lower() for word in WORD.findall(candidate)}
            if not other:
                continue
            overlap = len(words & other) / len(words | other)
            if name in candidate and len(candidate) <= 2 * len(name):
                overlap = max(overlap, 0.75)       # The stated name wrapped in more words.
            if overlap > score:
                best, score = candidate, overlap
        if best is not None and score >= 0.6:
            findings.append(f'"{name}"(role={entry["role"]}) is stated by the requirements, but the sources only '
                f'have "{best[:120]}" ({texts[best]}). Tests match the exact name: copy it word for word.')
        if len(findings) >= limit:
            break
    return findings


# - link "Home":   - heading "Cart" [level=1]   - 'button "Save: draft"' (YAML quotes a line with a colon)
LINE = re.compile(r'''^(\s*)- '?([a-z]+)(?: "((?:[^"\\]|\\.)*)")?''')
SCOPES = {'navigation', 'region', 'form', 'dialog', 'alertdialog', 'listitem', 'article', 'row', 'menu', 'tabpanel',
    'group', 'banner', 'contentinfo', 'complementary', 'search', 'list', 'table', 'cell', 'menubar', 'tablist'}
# Named containers tests scope their locators by (getByRole('region', { name }).getByRole(...)).
AREAS = {'navigation', 'region', 'form', 'dialog', 'alertdialog', 'article', 'tabpanel', 'menu', 'row', 'group',
    'listitem', 'table', 'search', 'complementary'}


def parse_snapshot(text):
    """(role, name, scopes) of each named element of an aria snapshot; scopes are its containers,
    innermost first, ending with the page."""
    items, stack, number = [], [], 0   # stack of (indent, scope key, readable label)
    for line in text.splitlines():
        match = LINE.match(line)
        if not match or match.group(2) == 'text':
            continue
        indent, role, name = len(match.group(1)), match.group(2), match.group(3)
        while stack and stack[-1][0] >= indent:
            stack.pop()
        scopes = tuple((key, label) for _, key, label in reversed(stack)) + (('page', 'the page'),)
        if name:
            items.append((role, name.replace('\\"', '"'), scopes))
        if role in SCOPES:
            number += 1
            named = next((label for _, key, label in reversed(stack) if key.endswith('"')), 'the page')
            label = f'{role} "{name}"' if name else f'one {role} of {named}'
            stack.append((indent, f'{role}#{number}' + (f' "{name}"' if name else ''), label))
    return items


def page_findings(path, snapshot, stated):
    """Duplicate controls inside one container, duplicate headings on the page."""
    items = parse_snapshot(snapshot)
    findings = []
    counts, spellings = Counter(), {}
    for role, name, scopes in items:
        if role in CLICKABLE and (name.lower() in stated or any(label.startswith(('navigation', 'menu'))
                for _, label in scopes)):
            for key, _ in scopes:
                counts[(role, name.lower(), key)] += 1
                spellings.setdefault((role, name.lower(), key), set()).add(name)
    reported = set()
    for role, name, scopes in items:
        if (role, name.lower()) in reported or role not in CLICKABLE:
            continue
        for key, label in scopes:   # The innermost container that holds two or three of them.
            count = counts.get((role, name.lower(), key), 0)
            # 4 or more is a list of items (one per card or row): tests reach them inside their item.
            if 2 <= count <= 3:
                reported.add((role, name.lower()))
                shown = ' / '.join(f'"{s}"' for s in sorted(spellings[(role, name.lower(), key)]))
                findings.append((path, f'{count} {role}s named {shown} inside {label}; tests match names exactly '
                    'and ignoring case, and need exactly one (an element hidden only by opacity or off-screen still '
                    'counts).'))
                break
            # 4 or more is a list; unique inside a named area, tests reach it there (one "Continue" per step).
            if count > 3 or (count == 1 and key.endswith('"') and key.split('#')[0] in AREAS):
                break
    headings = Counter(name.lower() for role, name, _ in items if role == 'heading')
    for name, count in sorted(headings.items()):
        if count > 1:
            findings.append((path, f'{count} headings named "{name}"; a heading name appears once per page.'))
    return findings


async def crawl_findings(browser, base_url, stated, *, limit=20, seconds=60):
    """Pages reached anonymously from the home page by their links, read as accessibility trees."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + seconds
    origin = urlsplit(base_url)
    queue, seen, shapes, findings = ['/'], set(), Counter(), []
    while queue and len(seen) < limit and loop.time() < deadline:
        path = queue.pop(0)
        shape = re.sub(r'\d+', 'N', path)
        if path in seen or shapes[shape] >= 2:
            continue
        seen.add(path)
        shapes[shape] += 1
        try:
            await asyncio.wait_for(browser.action('open', url=base_url.rstrip('/') + path), 20)
            try:   # The page renders after its data arrives.
                await browser.page.wait_for_load_state('networkidle', timeout=5000)
            except Exception:
                pass
            snapshot = await browser.page.locator('body').aria_snapshot()
            hrefs = await browser.page.eval_on_selector_all('a[href]', 'els => els.map(e => e.href)')
        except Exception:   # One page that fails to open or read does not stop the check.
            continue
        findings += page_findings(path, snapshot, stated)
        for href in hrefs:
            target = urlsplit(urljoin(base_url, href))
            if (target.hostname, target.port) != (origin.hostname, origin.port) or re.search(r'log-?out|sign-?out', target.path, re.I):
                continue
            queue.append(target.path + (f'?{target.query}' if target.query else ''))
    # The same defect on many pages (a shared header) is one finding naming its pages.
    pages = {}
    for path, text in findings:
        pages.setdefault(text, []).append(path)
    grouped = [f'{", ".join(paths[:3])}{f" and {len(paths) - 3} more pages" if len(paths) > 3 else ""}: {text}'
        for text, paths in pages.items()]
    return grouped[:MAX_FINDINGS], len(seen)


def stated_names(contract):
    """Lowercased literal names the requirements state, whatever their role."""
    return {entry['name'].lower() for entries in contract.values() for entry in entries
        if entry.get('name') and not entry.get('pattern')}


def review_text(findings):
    return ('Host structure check (deterministic, no test; hidden tests fail on these):\n- '
        + '\n- '.join(findings[:MAX_FINDINGS]))
