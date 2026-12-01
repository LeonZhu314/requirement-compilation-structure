"""Large sites of the full Arcbench (12306: 142 scenarios, requirements too large to stay in the task message)."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from infrastructure.runtime.messages import ModelResponse
from infrastructure.runtime.model import ScriptedModel
from infrastructure.verification.driver import NO_PROGRESS_REQUESTS, no_progress_limit
from infrastructure.verification.verifier import MAX_REVIEW_FILES, review_selection
from tests.verification_support import call, make_agent, tools


class NoProgressLimitTests(unittest.TestCase):
    def test_the_limit_grows_with_the_failures_of_the_best_round(self):
        rounds = [{'passed': 69, 'failing': [f'S{i}' for i in range(73)], 'requests': 150},
            {'passed': 48, 'failing': [f'S{i}' for i in range(87)], 'requests': 348}]
        self.assertEqual(no_progress_limit(rounds), 219)                 # 3 per failure of the best round (73).
        self.assertEqual(no_progress_limit([{'passed': 9, 'failing': ['A'], 'requests': 1}]), NO_PROGRESS_REQUESTS)
        self.assertEqual(no_progress_limit([]), NO_PROGRESS_REQUESTS)


class ReviewSelectionTests(unittest.TestCase):
    def test_at_most_a_dozen_files_are_reviewed_least_reviewed_and_partial_failures_first(self):
        tests = []
        for index in range(30):
            tests.append({'file': f'f{index:02}.spec.ts', 'status': 'failed'})
            if index % 3 == 0:
                tests.append({'file': f'f{index:02}.spec.ts', 'status': 'passed'})   # Only part of this file fails.
        suspects = sorted({t['file'] for t in tests})
        attempts = {'f00.spec.ts': 2, 'f03.spec.ts': 1}
        chosen = review_selection(suspects, tests, attempts)
        self.assertEqual(len(chosen), MAX_REVIEW_FILES)
        self.assertNotIn('f00.spec.ts', chosen)                  # Reviewed twice already.
        self.assertEqual(chosen[:3], ['f06.spec.ts', 'f09.spec.ts', 'f12.spec.ts'])   # Partial failures first.
        self.assertEqual(review_selection(suspects[:5], tests, {}), suspects[:5])


class VerifyReminderTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_long_repair_without_a_round_is_reminded_once(self):
        from infrastructure.runtime import loop as loop_module
        with TemporaryDirectory() as tmp:
            reads = [tools(call('read_file', f'r{index}', path='package.json')) for index in range(5)]
            agent, _, _ = make_agent(Path(tmp), ScriptedModel([*reads, ModelResponse('done')]))
            original = loop_module.VERIFY_STEPS
            loop_module.VERIFY_STEPS = 3
            try:
                agent.tools.acceptance_runner = lambda *args: None
                agent.state.verifications.append({'round': 1, 'passed': 69, 'requests': 0})
                await agent.loop.run('Repair.')
                notices = [m.content for m in agent.state.messages if m.role == 'tool' and 'run_acceptance_tests now' in m.content]
                self.assertEqual(len(notices), 1)
                self.assertIn('since acceptance round 1 (69 tests passed then)', notices[0])
            finally:
                loop_module.VERIFY_STEPS = original
                await agent.aclose()


class DraftRequirementsTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_catalogue_only_task_gives_the_draft_the_requirements_text(self):
        from infrastructure.runtime.draft import DraftWriter
        with TemporaryDirectory() as tmp:
            agent, _, _ = make_agent(Path(tmp), ScriptedModel([]))
            try:
                writer = DraftWriter(agent)
                agent.catalog.inline = True
                self.assertEqual(writer.requirements_message(), [])
                agent.catalog.inline = False
                message = writer.requirements_message()[0].content
                self.assertIn('The complete requirements for this draft', message)
                self.assertIn('SCN-A-1', message)
                self.assertIs(writer.model, agent.loop.model)            # Scripted models are used as they are.
            finally:
                await agent.aclose()


class ContractProseTests(unittest.TestCase):
    def test_long_names_prose_titles_and_named_roles_enter_the_contract(self):
        from infrastructure.requirements.contract import extract
        agreement = 'I have read and agree to abide by Terms of Service and Privacy Policy of 12306.cn.'
        found = {(role, name) for role, name, _ in extract(
            f'Users accept "{agreement}"(role=checkbox) and click "Register"(role=button). '
            'Display the booking information section with the title "Train Information:" and the train details. '
            'A navigation landmark named "Personal center menu" contains links "Order center"(role=link).')}
        self.assertIn(('checkbox', agreement), found)                  # 82 characters: beyond the old 80.
        self.assertIn(('heading', 'Train Information:'), found)        # Punctuation kept.
        self.assertIn(('navigation', 'Personal center menu'), found)
        self.assertIn(('link', 'Order center'), found)
        self.assertNotIn(('heading', 'Register'), found)
        more = {(role, name) for role, name, _ in extract(
            'Typing "shang" exposes a list headed "Top destinations" containing exactly one selectable button named '
            '"Shanghai". The page shows a visible image named "No trains" and the message "0 results".')}
        self.assertTrue({('heading', 'Top destinations'), ('button', 'Shanghai'), ('img', 'No trains')} <= more, more)
        roles = {(role, name) for role, name, _ in extract(
            'Within "Filter"(role=region) and "Train type"(role=group), select "G/C/D"(role=checkbox). '
            'When the tab has no order, show the image from "assets/empty.png" with accessible name "No orders". '
            '"Quantity"(role=spinbutton) accepts digits.')}
        self.assertTrue({('group', 'Train type'), ('img', 'No orders'), ('spinbutton', 'Quantity')} <= roles, roles)

    def test_named_and_plural_prose_regions_yield_to_explicit_roles(self):
        from types import SimpleNamespace
        from infrastructure.requirements.contract import contract, extract
        found = {(role, name) for role, name, _ in extract(
            'Account overview is a named region. Flight details and Baggage carousel are named regions. '
            'Add traveler, Add address and Edit traveler forms are named regions.')}
        self.assertTrue({('region', 'Account overview'), ('region', 'Flight details'), ('region', 'Baggage carousel'),
            ('region', 'Add traveler'), ('region', 'Add address'), ('region', 'Edit traveler')} <= found, found)
        self.assertNotIn(('region', 'Edit traveler forms'), found)
        catalog = SimpleNamespace(nodes={
            'REQ-1': {'description': 'Breadcrumb and Subcategories are named regions.'},
            'REQ-2': {'description': '"Breadcrumb"(role=navigation) presents Home and Men in order.'}})
        entries = {(e['role'], e['name']) for values in contract(catalog).values() for e in values}
        self.assertEqual(entries, {('region', 'Subcategories'), ('navigation', 'Breadcrumb')})

    def test_quoted_messages_missing_from_every_source_are_named(self):
        from infrastructure.verification.structure import message_findings
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'frontend/src').mkdir(parents=True)
            (root / 'backend/src').mkdir(parents=True)
            (root / 'frontend/src/App.tsx').write_text('<p>Passport number already exists</p>\n', encoding='utf-8')
            (root / 'backend/src/api.ts').write_text('throw new Error("Order submitted successfully.");\n', encoding='utf-8')
            requirements = ('Reject it and show the message "Passport number already exists.". Confirm displays '
                '"Order submitted successfully.". Searching "***" displays "Please enter a valid search condition.". '
                'The page shows "Available stock: <number>".')
            found = message_findings(root, requirements)
            self.assertEqual(len(found), 1, found)
            self.assertIn('"Please enter a valid search condition."', found[0])


class NearNameTests(unittest.TestCase):
    def test_a_stated_name_written_in_other_words_is_found(self):
        from infrastructure.verification.structure import near_names, static_findings
        agreement = 'I have read and agree to abide by Terms of Service and Privacy Policy of 12306.cn.'
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'frontend/src/pages').mkdir(parents=True)
            (root / 'frontend/src/pages/Auth.tsx').write_text(
                '<input type="checkbox" aria-label="I have read and agree to the Terms of Service and Privacy Policy" />\n'
                '<Section title="Train Information" />\n<Link to="/register">Register</Link>\n'
                '<p>Choose a size</p>\n<button>Add to cart</button>\n', encoding='utf-8')
            entries = [{'role': 'checkbox', 'name': agreement}, {'role': 'checkbox', 'name': agreement},
                {'role': 'heading', 'name': 'Train Information:'}, {'role': 'link', 'name': 'Register'},
                {'role': 'button', 'name': 'Click Add to cart'}, {'role': 'radio', 'name': 'M and White'}]
            found = near_names(root, entries)
            self.assertEqual(len(found), 2, found)                         # Once each; actions and pairs skipped.
            self.assertIn('the sources only have "I have read and agree to the Terms of Service and Privacy Policy"', found[0])
            self.assertIn('"Train Information:"(role=heading)', found[1])
            # A header link satisfies a stated link even when a form button has the same name.
            (root / 'frontend/src/pages/Form.tsx').write_text('<button type="submit">Register</button>\n', encoding='utf-8')
            nav = '<NavMenu label="Account">\n  <Link to="/register">Register</Link>\n</NavMenu>\n'
            (root / 'frontend/src/pages/Auth.tsx').write_text(nav, encoding='utf-8')
            self.assertEqual(static_findings(root, {'R': [{'role': 'link', 'name': 'Register'},
                {'role': 'button', 'name': 'Register'}]}), [])


class CtripStructureTests(unittest.TestCase):
    def test_a_stated_container_role_rendered_as_another_container_is_named(self):
        from infrastructure.verification.structure import container_findings
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'frontend/src').mkdir(parents=True)
            (root / 'frontend/src/Flights.tsx').write_text(
                '<Section title="Economy fare"><button>Book</button></Section>\n'
                '<Section name="Flight list" title="Flights">x</Section>\n'
                '<div role="group" aria-label="Business fare">y</div>\n'
                '<fieldset><legend>Stops</legend></fieldset>\n'
                '<nav aria-label="Global navigation"></nav>\n', encoding='utf-8')
            entries = [{'role': 'group', 'name': 'Economy fare'}, {'role': 'region', 'name': 'Flight list'},
                {'role': 'group', 'name': 'Business fare'}, {'role': 'group', 'name': 'Stops'},
                {'role': 'navigation', 'name': 'Global navigation'}, {'role': 'dialog', 'name': 'Not rendered'}]
            findings = container_findings(root, entries)
            self.assertEqual(len(findings), 1, findings)
            self.assertIn('"Economy fare" is role=group', findings[0])
            self.assertIn('as region (frontend/src/Flights.tsx:1)', findings[0])

    def test_unquoted_outcome_messages_are_checked_but_descriptions_are_not(self):
        from infrastructure.verification.structure import message_findings
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'frontend/src').mkdir(parents=True)
            (root / 'frontend/src/App.tsx').write_text('<p role="alert">Enter your account</p>\n', encoding='utf-8')
            requirements = ('Then: Enter your account alert appears.\n'
                'Then: Origin and destination cannot be the same alert appears; editable search remains.\n'
                'Then: A visible validation alert appears.\nThen: Registration successful status appears and login opens.')
            text = ' '.join(message_findings(root, requirements))
            self.assertIn('"Origin and destination cannot be the same"', text)
            self.assertIn('"Registration successful"', text)
            self.assertNotIn('Enter your account', text)
            self.assertNotIn('visible validation', text)

    def test_a_label_written_with_its_value_must_keep_the_colon_in_one_element(self):
        from infrastructure.verification.structure import label_findings
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'frontend/src').mkdir(parents=True)
            (root / 'frontend/src/Booking.tsx').write_text('<li><span>Order total</span><span>¥{total}</span></li>\n'
                '<p>Combo insurance: ¥{insurance}</p>\n', encoding='utf-8')
            requirements = ('Fee breakdown shows Order total: ¥530 and Combo insurance: ¥40.\n'
                'Then: ¥460 appears. Refund fee: ¥100 is never shown here.')
            findings = label_findings(root, requirements)
            self.assertEqual(len(findings), 1, findings)
            self.assertIn('"Order total: <value>" (e.g. "Order total: ¥530")', findings[0])

    def test_two_names_joined_before_one_role_are_two_controls_when_one_is_stated_alone(self):
        from types import SimpleNamespace
        from infrastructure.requirements.contract import contract
        catalog = SimpleNamespace(nodes={
            'REQ-1': {'description': 'Signed-out entry displays one Log in and Register link in Global navigation. '
                'Footer shows a Terms and Conditions link.'},
            'REQ-2': {'description': 'Clicking "Register"(role=link) opens registration.'}})
        entries = {(e['role'], e['name']) for values in contract(catalog).values() for e in values}
        self.assertTrue({('link', 'Log in'), ('link', 'Register')} <= entries, entries)
        self.assertNotIn(('link', 'Terms'), entries)
        self.assertNotIn(('link', 'Log in and Register'), entries)


if __name__ == '__main__':
    unittest.main()
