"""A first draft of the whole application, written by the host in a few parallel requests (lean compiler v4.4).

The agent loop writes an application in 40 to 60 requests that each send the whole conversation
again (PrestaShop v1.37: first verification at minute 27). An application is 10 to 28 K tokens of
code of its own on top of the template, so a draft fits in a few replies of the output limit:

1. a foundation reply: backend (tables, startup data, every API route), the routes of App.tsx,
   the components the pages share, and the plan of the page files;
2. page replies in parallel, each given the foundation and a group of page files to write.

The replies carry files as <<<FILE path ... FILE>>> blocks, written through the ordinary file tools
(same protections). The agent loop then starts from the draft: it builds, verifies and repairs.
Nothing here is specific to one application.
"""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

from dataclasses import replace

from .messages import Message, ToolCall
from .model import OpenAIModel, ProviderError

FILE_BLOCK = re.compile(r'<<<FILE[ \t]+(\S+)[ \t]*\n(.*?)\nFILE>>>', re.S)
PLAN_BLOCK = re.compile(r'```json\s*\n(.*?)```', re.S)
MAX_PAGE_REQUESTS = 10
DRAFT_OUTPUT_TOKENS = 32768  # a foundation of a 142-scenario site does not fit in 16 K tokens
PAGES_PER_REQUEST = 3
TEMPLATE_PARTS = ('frontend/src', 'backend/src')
TEMPLATE_FILES = ('package.json', 'backend/package.json', 'frontend/package.json')

FORMAT = '''Write each file complete, exactly in this form (no other text between files):
<<<FILE relative/path/from/the/workspace
the whole content of the file
FILE>>>'''

FOUNDATION = '''Write the first version of this application now, in this one reply, without tools. Another
step writes the page files in parallel from your reply, so write here everything they share:
- the backend: tables (backend/src/db/setup.ts), the startup data the requirements describe
  (backend/src/db/seed.ts, from SEED_DATA.json when it exists), and every API route the pages need,
  registered from backend/src/api/register.ts;
- frontend/src/App.tsx with the route of every page, importing each page file of your plan;
- the components several pages share (site header with the navigation, account menu, layout), and the
  typed API helpers of the frontend.
Do not write the page files themselves. Use the template's building blocks (shown below) and follow every
rule of the workflow and of the interface contract.
Begin with the plan of the page files, in a ```json block (first, so it survives a reply cut short):
{{"pages": [{{"file": "frontend/src/pages/Cart.tsx", "route": "/cart", "requirements": ["REQ-4.1"],
"content": "what the page shows and does, with the exact names the requirements give"}}]}}
Then the files. {format}
Template files (already in the workspace; rewrite one only to change it):
{template}'''

PAGES = '''The foundation of the application is written (files below). Write exactly these page files now, in
this one reply, without tools: {files}.
Plan of these pages:
{plan}
Each page uses the foundation's API helpers, routes and shared components exactly as they are named
below, the template's building blocks, and every rule of the workflow and of the interface contract.
Do not rewrite the foundation files.
{format}
Foundation files:
{foundation}'''


def blocks(text):
    """(path, content) of each complete file block of a reply; a block cut off by the output limit is dropped."""
    return [(path.strip(), content) for path, content in FILE_BLOCK.findall(text or '')]


PAGE_IMPORT = re.compile(r'''import\s+(?:\{[^}]*\}|\w+)\s+from\s+['"]\./((?:pages|views|screens)/[\w/.-]+?)['"]''')


def plan_of(text, files=()):
    """The page plan of a foundation reply: a list of {file, route, requirements, content}. A plan the reply
    does not give in a fenced block is read from a bare {"pages": ...} object, and failing that from the
    page modules App.tsx imports but the reply did not write (real Ctrip draft: files, no fenced plan)."""
    text = text or ''
    candidates = PLAN_BLOCK.findall(text)
    start = text.find('{"pages"')
    if start >= 0:
        candidates.append(text[start:])
    for found in candidates:
        try:
            pages = json.JSONDecoder().raw_decode(found.strip())[0].get('pages')
        except (ValueError, AttributeError):
            continue
        if isinstance(pages, list):
            return [page for page in pages if isinstance(page, dict) and isinstance(page.get('file'), str)]
    app = dict(files).get('frontend/src/App.tsx', '')
    written = {path for path, _ in files}
    pages = []
    for module in dict.fromkeys(PAGE_IMPORT.findall(app)):
        file = 'frontend/src/' + (module if module.endswith(('.tsx', '.ts')) else module + '.tsx')
        if file not in written:
            pages.append({'file': file, 'content': f'the page App.tsx imports from ./{module}: see its route there'})
    return pages


def template_text(workspace):
    """The template sources a draft builds on (the files the agent would otherwise read)."""
    root, parts = Path(workspace), []
    paths = [root / name for name in TEMPLATE_FILES]
    for folder in TEMPLATE_PARTS:
        base = root / folder
        if base.is_dir():
            paths += sorted(p for p in base.rglob('*') if p.is_file() and p.suffix in {'.ts', '.tsx', '.css'})
    for path in paths:
        if path.is_file() and path.stat().st_size <= 40_000:
            parts.append(f'--- {path.relative_to(root).as_posix()}\n{path.read_text(encoding="utf-8", errors="replace")}')
    return '\n'.join(parts)


def groups(pages, size=PAGES_PER_REQUEST, most=MAX_PAGE_REQUESTS):
    """Pages in neighbouring groups, at most `most` requests."""
    if not pages:
        return []
    size = max(size, -(-len(pages) // most))
    return [pages[index:index + size] for index in range(0, len(pages), size)]


class DraftWriter:
    def __init__(self, agent):
        self.agent = agent
        self.tools, self.budget = agent.tools, agent.loop.budget
        settings = agent.profile.llm
        # Longer replies than the loop's: one file of a large site's backend alone can take 10 K tokens.
        changes = {'max_output_tokens': max(settings.max_output_tokens, DRAFT_OUTPUT_TOKENS)}
        # The draft fixes the structure of the whole application in one request: loop.draft_reasoning may give it
        # more reasoning than the loop's many small requests.
        reasoning = getattr(agent.profile, 'draft_reasoning', 'inherit')
        if reasoning not in ('', 'inherit'):
            changes['reasoning'] = reasoning
        self.model = OpenAIModel(replace(settings, **changes)) \
            if isinstance(agent.loop.model, OpenAIModel) else agent.loop.model

    def requirements_message(self):
        """The requirements text when the task message only carries a catalogue (large sites: full-Arcbench 12306 and
        Ctrip). Sent in the same place in every draft request, so the provider caches it once."""
        catalog = self.agent.catalog
        if catalog is None or catalog.inline:
            return []
        from .requirements import shorten_repeats, without_seed_payloads
        source = without_seed_payloads(catalog.source) if catalog.seed_data() else catalog.source
        return [Message('user', 'The complete requirements for this draft (the startup records are in SEED_DATA.json):\n'
            + shorten_repeats(source))]

    async def ask(self, messages):
        self.budget.reserve_request('draft')
        with self.budget.timed('model.draft'):
            response = await self.model.respond(messages, [])
        self.agent.state.usage.append(response.usage)
        self.budget.record_usage(response.usage, 'draft')
        return response

    async def write(self, files):
        """Write the permitted files through the ordinary tool; returns the paths written."""
        permitted = {}
        for path, content in files:
            try:
                self.tools.files.path(path, write=True)
            except (ValueError, OSError):
                continue
            permitted[path] = content
        if not permitted:
            return []
        result = await self.tools.execute(ToolCall('draft-write', 'write_files', json.dumps(
            {'files': [{'path': path, 'content': content} for path, content in permitted.items()]})))
        return sorted(permitted) if result.error is None else []

    async def run(self, system, task):
        """The draft; returns a notice for the agent's task, or '' when no draft could be written."""
        template = template_text(self.agent.state.workspace)
        prefix = [Message('system', system), Message('user', task), *self.requirements_message()]
        try:
            foundation = await self.ask(prefix + [Message('user', FOUNDATION.format(format=FORMAT, template=template))])
        except ProviderError as error:
            self.agent._event('draft', {'written': 0, 'error': str(error)[:300]})
            return ''
        replies = [self.tools.artifacts.put(foundation.content or '', '.txt')]   # For diagnosis.
        base = blocks(foundation.content)
        pages = [page for page in plan_of(foundation.content, base) if page['file'] not in {path for path, _ in base}]
        written = await self.write(base)
        foundation_text = '\n'.join(f'<<<FILE {path}\n{content}\nFILE>>>' for path, content in base)

        async def write_pages(group):
            listed = ', '.join(page['file'] for page in group)
            try:
                reply = await self.ask(prefix + [Message('user', PAGES.format(files=listed, format=FORMAT,
                    plan=json.dumps(group, ensure_ascii=False, indent=1), foundation=foundation_text))])
            except ProviderError:
                return []
            replies.append(self.tools.artifacts.put(reply.content or '', '.txt'))
            wanted = {page['file'] for page in group}
            return [(path, content) for path, content in blocks(reply.content) if path in wanted]
        results = await asyncio.gather(*(write_pages(group) for group in groups(pages)))
        for files in results:
            written += await self.write(files)
        missing = sorted({page['file'] for page in pages} - set(written))
        self.agent._event('draft', {'written': len(written), 'pages_planned': len(pages), 'missing': missing,
            'requests': 1 + len(groups(pages)), 'cut_off': foundation.finish_reason == 'length', 'replies': replies})
        if not written:
            return ''
        return ('\n\nA first draft of the whole application was written by the host from these requirements, in '
            f'{1 + len(groups(pages))} requests: ' + ', '.join(written[:60]) + (' ...' if len(written) > 60 else '')
            + '. It was neither built nor run.' + (f' Planned but not written: {", ".join(missing)}.' if missing else '')
            + ' Start from it: run verify_application (kind all) and fix what it reports, complete what the '
            'requirements need and the draft lacks, then call run_acceptance_tests. Read a draft file before you '
            'change it.')
