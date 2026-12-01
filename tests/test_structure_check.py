"""Deterministic structure checks: stated roles the sources contradict, duplicate names on rendered pages."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from infrastructure.runtime.messages import ModelResponse
from infrastructure.runtime.model import ScriptedModel
from infrastructure.verification.structure import crawl_findings, page_findings, static_findings
from tests.verification_support import call, make_agent, tools


def workspace(root, files):
    for relative, text in files.items():
        path = Path(root) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
    return Path(root)


class StaticTests(unittest.TestCase):
    def test_a_stated_link_rendered_as_a_button_is_found(self):
        # PrestaShop v1.37: "Terms and conditions"(role=link) was a <button>; the hidden test waited for the link.
        with TemporaryDirectory() as tmp:
            root = workspace(tmp, {'frontend/src/pages/Checkout.tsx': (
                '<Checkbox label="Terms and conditions" />\n'
                '<button type="button" onClick={() => setOpen(true)}\n  className="underline">Terms and conditions</button>\n')})
            contract = {'REQ-5.4': [{'role': 'link', 'name': 'Terms and conditions'},
                {'role': 'checkbox', 'name': 'Terms and conditions'}]}
            found = static_findings(root, contract)
            self.assertEqual(len(found), 1)
            self.assertIn('"Terms and conditions" is role=link in the requirements, but the sources render it only as '
                'button (frontend/src/pages/Checkout.tsx:2)', found[0])

    def test_the_right_role_a_navigation_entry_or_a_button_component_is_no_finding(self):
        with TemporaryDirectory() as tmp:
            root = workspace(tmp, {
                'frontend/src/Header.tsx': '<NavMenu label="Global navigation">\n  <Link to="/login">Log in</Link>\n</NavMenu>\n'
                    '<p>Please <Link to="/login">Sign in</Link> first</p>\n',
                'frontend/src/Login.tsx': '<SubmitButton busy={busy}>\n  Sign in\n</SubmitButton>\n'
                    '<a href="/terms" className="x">Terms</a>\n'})
            contract = {'REQ-1': [{'role': 'button', 'name': 'Log in'}, {'role': 'button', 'name': 'Sign in'},
                {'role': 'link', 'name': 'Terms'}, {'role': 'region', 'name': '{alias}', 'pattern': True}]}
            self.assertEqual(static_findings(root, contract), [])


SNAPSHOT = '''- banner:
  - navigation "Global navigation":
    - list:
      - listitem:
        - link "CLOTHES":
          - /url: /category/clothes
        - list "Clothes submenu":
          - listitem:
            - link "Clothes":
              - /url: /category/clothes
- main:
  - heading "Shopping cart" [level=1]
  - region "Shopping cart":
    - heading "Shopping cart" [level=2]
  - region "Personal Information":
    - button "Continue"
  - region "Addresses":
    - button "Continue"
  - list "Products":
    - listitem:
      - link "Blue mug"
      - link "Blue mug"
      - button "Add to cart"
    - listitem:
      - link "Red mug"
      - button "Add to cart"
    - listitem:
      - button "Add to cart"
    - listitem:
      - button "Add to cart"
'''


class RenderedTests(unittest.TestCase):
    def test_duplicates_in_one_container_and_repeated_headings_are_found(self):
        found = [text for _, text in page_findings('/', SNAPSHOT, {'add to cart', 'continue', 'blue mug'})]
        self.assertEqual(len(found), 3, found)
        self.assertIn('2 links named "CLOTHES" / "Clothes" inside one listitem of navigation "Global navigation"', found[0])
        self.assertIn('2 links named "Blue mug" inside one listitem of list "Products"', found[1])   # Image and title link.
        self.assertIn('2 headings named "shopping cart"', found[2])
        # One "Continue" per named step and one "Add to cart" per card are what tests expect: no finding.
        self.assertFalse(any('Continue' in text or 'Add to cart' in text for text in found))

    def test_the_crawl_follows_links_and_names_each_defect_once_with_its_pages(self):
        pages = {'/': SNAPSHOT, '/a': SNAPSHOT, '/b': '- heading "B"', '/c': SNAPSHOT, '/d': SNAPSHOT}
        links = {'/': ['/a', '/b', 'http://other.example/x', '/logout'], '/a': ['/c', '/d'], '/b': [], '/c': [], '/d': []}

        class Page:
            def __init__(self):
                self.url = '/'

            async def wait_for_load_state(self, *args, **kwargs):
                return None

            def locator(self, selector):
                page = self

                class Body:
                    async def aria_snapshot(self):
                        return pages[page.url]
                return Body()

            async def eval_on_selector_all(self, selector, script):
                return ['http://127.0.0.1:3100' + path if path.startswith('/') else path for path in links[self.url]]

        class Browser:
            page = Page()

            async def action(self, action, url):
                self.page.url = url.replace('http://127.0.0.1:3100', '') or '/'
                return {}

        found, count = asyncio.run(crawl_findings(Browser(), 'http://127.0.0.1:3100', {'blue mug'}))
        self.assertEqual(count, 5)
        clothes = [text for text in found if 'CLOTHES' in text]
        self.assertEqual(len(clothes), 1)
        self.assertTrue(clothes[0].startswith('/, /a, /c and 1 more pages: 2 links named'))


class AgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_findings_of_a_passing_round_are_shown_once_before_the_end(self):
        async def crawl(browser, base_url, stated, **kwargs):
            return ['/: 2 links named "A" / "a" inside navigation "Main"; tests match names exactly'], 3
        with TemporaryDirectory() as tmp:
            model = ScriptedModel([tools(call('write_file', 'w', path='behaviors.txt', content='SCN-A-1 SCN-A-2')),
                ModelResponse('Done.'), ModelResponse('Fixed the duplicate.')])
            agent, tooling, _ = make_agent(Path(tmp), model, generate=False, structure_check=True)
            try:
                with patch('infrastructure.verification.structure.crawl_findings', crawl):
                    outcome = await agent.generate(tooling=tooling)
                self.assertEqual(outcome.status, 'accepted')
                shown = [m.content for m in agent.state.messages if m.role == 'user' and 'Host structure check' in m.content]
                self.assertEqual(len(shown), 1)
                self.assertIn('2 links named "A" / "a" inside navigation "Main"', shown[0])
                self.assertIn('Every acceptance test passed, but the hidden tests also fail on these', shown[0])
                stage = next(s for s in outcome.verification['stages'] if s['stage'] == 'structure')
                self.assertEqual((stage['findings'], stage['pages']), (1, 3))
                self.assertEqual(outcome.verification['stage'], 'acceptance')        # The verdict stage is unchanged.
            finally:
                await agent.aclose()


if __name__ == '__main__':
    unittest.main()
