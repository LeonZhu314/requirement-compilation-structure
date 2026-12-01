"""The interface contract stated in requirement text, extracted without a model call.

Benchmark requirements name the elements their tests locate, in forms such as
`"Book list"(role=region)`, `"Delete"(role=button)` or `Page list (region)`. Hidden tests
use exactly those roles and names; an application that shows the right text under
another role, or a region without its name, fails them while looking correct. Real run
(2026-11-17): 12/12 local tests passed, 6/12 external ones. The contract is given to the
agent and to the host's test generator as a checklist of exact locators.
"""

import re

ROLES = ('alert', 'article', 'banner', 'button', 'cell', 'checkbox', 'columnheader', 'combobox', 'complementary',
    'dialog', 'form', 'grid', 'heading', 'img', 'link', 'list', 'listbox', 'listitem', 'main', 'menu', 'menuitem',
    'navigation', 'option', 'radio', 'radiogroup', 'region', 'row', 'rowheader', 'search', 'searchbox', 'status',
    'switch', 'tab', 'table', 'tablist', 'tabpanel', 'textbox',
    # Stated in the full-Arcbench requirements and ignored before (PrestaShop spinbutton x6, 12306 group x5, Ctrip timer x3).
    'group', 'spinbutton', 'timer', 'slider', 'progressbar', 'toolbar', 'tooltip', 'contentinfo', 'menubar',
    'menuitemcheckbox', 'menuitemradio', 'tree', 'treeitem', 'alertdialog', 'figure', 'meter', 'log', 'note')
ROLE = '|'.join(ROLES)
QUOTED = re.compile(r'["“]([^"”\n]{1,200})["”]\s*\(\s*role\s*=\s*(' + ROLE + r')\s*\)', re.IGNORECASE)
# `Page list (region)`: a capitalized name of one to five words directly before a role in parentheses.
BARE = re.compile(r'\b([A-Z][\w.\'-]*(?: [\w.\'-]+){0,4}) \((' + ROLE + r')\)')


# "Personal center menu is a navigation landmark", "Notice is a region": a role stated in prose.
PROSE = re.compile(r'\b([A-Z]\w*(?: [A-Za-z]\w*){0,4}) is an? (?:named )?(navigation|region|dialog|table|list|form|group|'
    r'tablist|banner|status|search)(?: landmark)?\b')
TRAILING_NOUN = re.compile(r' (?:forms|panels|sections|areas|blocks|cards|widgets|boxes)$')
# Container roles are exclusive: "Breadcrumb"(role=navigation) is not also the region a prose sentence calls it.
CONTAINERS = {'region', 'navigation', 'group', 'form', 'list', 'table', 'dialog', 'status', 'search', 'banner',
    'tablist', 'complementary', 'contentinfo', 'toolbar', 'menu', 'menubar', 'tree', 'log', 'alert', 'alertdialog'}
# "Account overview and Order history are named regions", "Flight details and Baggage carousel are named regions".
PROSE_PLURAL = re.compile(r'\b([A-Z]\w*(?: [A-Za-z]\w*){0,4}(?:, [A-Z]\w*(?: [A-Za-z]\w*){0,4})*) and ([A-Z]\w*(?: [A-Za-z]\w*){0,4}) '
    r'are (?:named )?(navigations|regions|dialogs|tables|lists|forms|groups)\b')
# 'the title "Train Information:"', 'a section titled "Notice"': a heading stated in prose, punctuation included
# (full-Arcbench 12306: "Train Information" without its colon failed 13 hidden tests).
TITLED = re.compile(r'\b(?:title|heading|titled|headed)\s+["“]([^"”\n]{2,120})["”](?!\s*\(\s*role)', re.IGNORECASE)
# 'a navigation landmark named "Personal center menu"': a role stated before the name.
NAMED = re.compile(r'\b(?:an?|the|one)\s+(?:[a-z]+\s+)?(' + ROLE + r'|image)(?:\s+landmark)?\s+(?:named|labell?ed|called)\s+["“]([^"”\n]{1,200})["”]'
    r'(?!\s*\(\s*role)', re.IGNORECASE)
# 'show the image from "assets/empty.png" with accessible name "No orders"': the role, then its accessible name.
ACCESSIBLE = re.compile(r'\baccessible name\s+["“]([^"”\n]{1,200})["”]', re.IGNORECASE)
ROLE_WORD_BEFORE = re.compile(r'\b(image|icon|picture|logo|' + ROLE + r')\b', re.IGNORECASE)


def accessible_names(sentence):
    """(role, name) for '... the image from "assets/empty.png" with accessible name "No orders"': the role is the
    nearest role word before "accessible name", not the first of the sentence ("When the tab has no order, ...")."""
    found = []
    for match in ACCESSIBLE.finditer(sentence):
        words = ROLE_WORD_BEFORE.findall(sentence[max(0, match.start() - 120):match.start()])
        if words:
            role = words[-1].lower()
            found.append(('img' if role in {'image', 'icon', 'picture', 'logo'} else role, match.group(1).strip()))
    return found


PERMISSION = re.compile(r'\b(either|equivalent|alternatively|allowed|accepted|permitted)\b', re.IGNORECASE)
ROLE_WORD = re.compile(r'\b(link|button)s?\b', re.IGNORECASE)
INTERCHANGEABLE = {'button', 'link'}


def sentences(text):
    return [part for part in re.split(r'(?<=[.;!?])\s+', text or '') if part.strip()]


def extract(text):
    """(role, name) pairs, plus the roles the same sentence explicitly allows instead."""
    found = []
    for sentence in sentences(text):
        # The annotation itself ("(role=button)") is not an alternative: look at the rest of the sentence.
        rest = QUOTED.sub(' ', sentence)
        allowed = {word.lower() for word in ROLE_WORD.findall(rest)} if PERMISSION.search(rest) else set()
        pairs = [(role.lower(), name.strip()) for name, role in QUOTED.findall(sentence)]
        pairs += [(role.lower(), name.strip()) for name, role in BARE.findall(QUOTED.sub(' ', sentence))]
        pairs += [(role.lower(), name.strip()) for name, role in PROSE.findall(QUOTED.sub(' ', sentence))]
        pairs += [('heading', name.strip()) for name in TITLED.findall(sentence)]
        pairs += accessible_names(sentence)
        for names, last, plural in PROSE_PLURAL.findall(QUOTED.sub(' ', sentence)):
            # "Add traveler, Add address and Edit traveler forms": the closing noun is not part of the names.
            last = TRAILING_NOUN.sub('', last)
            pairs += [(plural[:-1].lower(), name.strip()) for name in [*names.split(', '), last]]
        pairs += [('img' if role.lower() == 'image' else role.lower(), name.strip())
            for role, name in NAMED.findall(sentence)]
        for role, name in pairs:
            alternatives = tuple(sorted(({role} | allowed) & INTERCHANGEABLE)) if role in INTERCHANGEABLE else ()
            found.append((role, name, alternatives if len(alternatives) > 1 else ()))
    return found


def node_texts(node, keys=None):
    """The description and scenario step texts of one requirement. Any other shape (a missing description, a
    step written as a plain string, an empty scenario) is read as far as it goes and never stops the run."""
    if not isinstance(node, dict):
        return []
    description = node.get('description', '')
    if isinstance(description, dict):
        description = description.get('text', '')
    texts = [description] if isinstance(description, str) else []
    for scenario in node.get('scenarios') or []:
        if not isinstance(scenario, dict):
            continue
        for step in scenario.get('steps') or []:
            if isinstance(step, dict):
                texts += [value for key, value in step.items() if (keys is None or key in keys) and isinstance(value, str)]
            elif isinstance(step, str) and keys is None:
                texts.append(step)
    return texts


def contract(catalog):
    """Exact locators per requirement id, in document order, without duplicates."""
    result = {}
    for rid, node in catalog.nodes.items():
        texts = node_texts(node, {'Given', 'When', 'Then'})
        entries = []
        for text in texts:
            for role, name, alternatives in extract(text):
                entry = {'role': role, 'name': name}
                if alternatives:
                    entry['alternatives'] = list(alternatives)
                if '{' in name:
                    entry['pattern'] = True  # e.g. "{item name}": the name of each item, not literal text.
                if entry not in entries:
                    entries.append(entry)
        # "Personal" and "Personal center menu" from one sentence: keep the full name.
        entries = [entry for entry in entries if not any(other is not entry and other['role'] == entry['role']
            and other['name'].startswith(entry['name'] + ' ') for other in entries)]
        if entries:
            result[rid] = entries
    annotated = {}
    for name, role in annotations(catalog):
        annotated.setdefault(name, set()).add(role)
    # "one Log in and Register link in Global navigation" is two links when one of the names is stated alone
    # with that role elsewhere ("Register"(role=link)); "a Terms and Conditions link" stays one link.
    for rid, text in catalog_texts(catalog):
        for first, second, role in JOINED.findall(QUOTED.sub(' ', text)):
            role = role.lower()
            if role in annotated.get(first, set()) | annotated.get(second, set()):
                entries = result.setdefault(rid, [])
                entries += [entry for entry in ({'role': role, 'name': first}, {'role': role, 'name': second})
                    if entry not in entries]
    for rid in list(result):
        result[rid] = [entry for entry in result[rid] if not (entry['role'] in CONTAINERS
            and entry['role'] not in annotated.get(entry['name'], {entry['role']})
            and annotated[entry['name']] & CONTAINERS)]
        if not result[rid]:
            del result[rid]
    return result


JOINED = re.compile(r'\b(?:one|a|an|the|each)\s+([A-Z]\w*(?: [a-z]\w*)?) and ([A-Z]\w*(?: [a-z]\w*)?) '
    r'(link|button|tab)s?\b')


def catalog_texts(catalog):
    """(requirement id, text) of every description and scenario step."""
    for rid, node in catalog.nodes.items():
        yield from ((rid, text) for text in node_texts(node))


def annotations(catalog):
    """(name, role) pairs the requirements state with an explicit "(role=...)" annotation."""
    for node in catalog.nodes.values():
        for text in node_texts(node):
            yield from ((name.strip(), role.lower()) for name, role in QUOTED.findall(text))
            yield from ((name.strip(), role.lower()) for name, role in BARE.findall(QUOTED.sub(' ', text)))


# "Click Ask Question in Question feed", "Follow Questions in Main navigation": parts of the page
# the scenarios name without a role annotation. Hidden tests scope their locators inside them;
# a real application had no "Question feed" at all while every local test passed.
AREA = re.compile(r'\b(?:in|within|inside|from|on|In|Within)\s+(?:the\s+)?([A-Z][a-z]+\s+[a-z]+)\b')
LINKING = {'and', 'or', 'to', 'with', 'opens', 'are', 'before', 'into', 'the', 'click', 'choose', 'press',
    'description', 'within', 'is', 'for', 'of', 'after', 'then', 'by'}


def named_areas(catalog, found=None):
    """Two-word names of page parts the requirement texts refer to ("in Main navigation"),
    minus those the explicit contract already lists. Advisory: the role is not stated."""
    known = {entry['name'].lower() for entries in (found if found is not None else contract(catalog)).values()
        for entry in entries}
    texts = [' '.join(value.split()) for value in catalog._strings(catalog.root)]
    whole = ' '.join(texts)
    names = []
    for value in texts:
        for match in AREA.finditer(value):
            name = match.group(1)
            if name.split()[1] in LINKING or name.lower() in known or name in names:
                continue
            # "Fill Page title with ...": a field, not an area.
            field = re.search(r'\b(?:fill|enter|type|set|clear|select|choose)\s+(?:the\s+)?' + re.escape(name)
                + r'|' + re.escape(name) + r'\s+(?:textbox|field|input|combobox|dropdown)\b', whole, re.IGNORECASE)
            if not field:
                names.append(name)
    return names


# "Click Ask Question in Question feed", "Question feed exposes Ask Question": a control the tests
# look for inside that area (real run: the button sat just above the area and every test that
# created a question failed).
ACTION_IN = re.compile(r"\b(?:Click|Follow|Select|Open|Press|Activate|Choose|Tap|Use)\s+(?:the\s+)?"
    r"([A-Z][\w.?'-]*(?:\s+[A-Za-z][\w.?'-]*){0,4}?)\s+(?:in|within|inside|on)\s+(?:the\s+)?"
    r"([A-Z][\w.'-]*(?:\s+[A-Za-z][\w.'-]*){0,3})")
EXPOSES = re.compile(r"\b([A-Z][a-z]+(?:\s+[a-z]+){1,2})\s+(?:exposes|offers|contains|provides)\s+(?:an?\s+|the\s+)?"
    r"([A-Z][\w.?'-]*(?:\s+[A-Z][\w.?'-]*){0,3})")
CONTAINERS = {'region', 'navigation', 'dialog', 'list', 'form', 'table', 'grid', 'menu', 'tablist', 'complementary',
    'search', 'listbox', 'group', 'radiogroup'}


def contained_controls(catalog, found=None):
    """(control, area) pairs the requirement texts place inside a known area."""
    found = found if found is not None else contract(catalog)
    areas = set(named_areas(catalog, found)) | {entry['name'] for entries in found.values() for entry in entries
        if entry['role'] in CONTAINERS and not entry.get('pattern')}
    whole = ' '.join(' '.join(value.split()) for value in catalog._strings(catalog.root))
    pairs = []

    def add(control, area):
        # The longest known area that starts the captured words ("Question feed, fill ..." -> "Question feed").
        area = re.split(r'[.,;:!?](?:\s|$)', area)[0]
        area = next((name for name in sorted(areas, key=len, reverse=True)
            if area == name or area.startswith(name + ' ')), None)
        if area and control != area and (control, area) not in pairs:
            pairs.append((control, area))
    for match in ACTION_IN.finditer(whole):
        add(match.group(1).strip(), match.group(2).strip())
    for match in EXPOSES.finditer(whole):
        add(match.group(2).strip(), match.group(1).strip())
    return pairs


def area_locator(name):
    role = 'navigation' if name.lower().endswith('navigation') else 'region'
    return f"getByRole('{role}', {{ name: {name!r}, exact: true }})"


def locator(entry):
    name = "<the item's own name>" if entry.get('pattern') else repr(entry['name'])
    roles = entry.get('alternatives') or [entry['role']]
    # Either role satisfies the requirement: a test must accept both, and the application
    # uses the one native element that fits (a link to navigate, a button to act).
    return '.or('.join(f"getByRole('{role}', {{ name: {name}, exact: true }})" for role in roles) + ')' * (len(roles) - 1)
