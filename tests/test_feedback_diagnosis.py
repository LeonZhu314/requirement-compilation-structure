"""Repair feedback names a cause shared by many failures and a regression since the previous round."""

import unittest

from infrastructure.verification.driver import diagnosis, evidence, feedback

LOGIN = 'Please enter your username/email/phone number and password.'


def failure(scenario, alert=None, locator=None):
    errors = [f"Error: expect(locator).toBeVisible() failed\n\nLocator: {locator}\nExpected: visible"] if locator else ['x']
    return {'stage': 'acceptance', 'key': scenario, 'title': f'{scenario}: t', 'covers': [scenario], 'errors': errors,
        'page_alerts': [alert] if alert else []}


def report(round_, failures):
    return {'round': round_, 'clean_state': False, 'stage': 'acceptance', 'status': 'failed', 'failures': failures,
        'disputed': [], 'stages': [], 'stopped_services': [], 'evidence': 'e'}


class DiagnosisTests(unittest.TestCase):
    def test_many_failures_with_one_alert_are_named_one_cause(self):
        failures = [failure(f'SCN-{i}', alert=LOGIN) for i in range(6)] + [failure('SCN-9', locator="getByRole('x')")]
        text = diagnosis(report(4, failures))
        self.assertIn('6 of the 7 failures show the same evidence', text)
        self.assertIn(LOGIN, text)
        self.assertIn('one cause', text)
        self.assertIn(text, feedback(report(4, failures), repeated=False, remaining={}))

    def test_the_same_missing_element_counts_as_shared_evidence(self):
        locator = "getByRole('navigation', { name: 'Personal center menu', exact: true })"
        failures = [failure(f'SCN-{i}', locator=locator) for i in range(3)]
        self.assertEqual(evidence(failures[0]), 'the test waited for ' + locator)
        self.assertIn('3 of the 3 failures', diagnosis(report(2, failures)))

    def test_distinct_failures_give_no_shared_cause(self):
        failures = [failure(f'SCN-{i}', locator=f"getByRole('button', {{ name: 'B{i}' }})") for i in range(5)]
        self.assertEqual(diagnosis(report(2, failures)), '')

    def test_a_drop_in_passing_tests_names_the_broken_scenarios(self):
        history = [{'round': 3, 'passed': 44, 'failing': ['SCN-A'], 'usable': True},
            {'round': 4, 'passed': 21, 'failing': ['SCN-A', 'SCN-B', 'SCN-C', 'SCN-D'], 'usable': True}]
        text = diagnosis(report(4, [failure('SCN-A'), failure('SCN-B'), failure('SCN-C'), failure('SCN-D')]), history)
        self.assertIn('Regression: 3 scenarios passed in round 3 and fail now (SCN-B, SCN-C, SCN-D)', text)
        self.assertIn('from 44 to 21', text)

    def test_progress_is_not_a_regression(self):
        history = [{'round': 1, 'passed': 18, 'failing': ['SCN-A', 'SCN-B'], 'usable': True},
            {'round': 2, 'passed': 29, 'failing': ['SCN-C', 'SCN-D'], 'usable': True}]
        self.assertNotIn('Regression', diagnosis(report(2, [failure('SCN-C'), failure('SCN-D')]), history))


class PersistentFailureTests(unittest.TestCase):
    def rounds(self, failing_sets):
        return [{'round': index + 1, 'failing': failing, 'passed': 20 + index, 'usable': True}
            for index, failing in enumerate(failing_sets)]

    def test_a_scenario_failing_every_round_is_named_and_then_ends_the_work(self):
        from infrastructure.verification.driver import failure_streaks, persistent_only
        history = self.rounds([['SCN-A', 'SCN-B']] + [['SCN-A', f'SCN-X{i}'] for i in range(4)] + [['SCN-A']] * 2)
        self.assertEqual(failure_streaks(history), {'SCN-A': 7})
        self.assertTrue(persistent_only(history))
        self.assertFalse(persistent_only(history[:5]))                   # Not yet 6 rounds.
        text = diagnosis(report(7, [failure('SCN-A')]), history)
        self.assertIn('SCN-A failed in each of the last 4 or more rounds', text)

    def test_many_remaining_failures_or_a_new_one_do_not_end_the_work(self):
        from infrastructure.verification.driver import persistent_only
        self.assertFalse(persistent_only(self.rounds([['SCN-A', 'SCN-B', 'SCN-C']] * 7)))     # More than 2 left.
        self.assertFalse(persistent_only(self.rounds([['SCN-A']] * 6 + [['SCN-A', 'SCN-N']])))  # A new failure.
        self.assertFalse(persistent_only([]))


class PageExcerptTests(unittest.TestCase):
    def test_the_feedback_shows_the_page_around_the_missing_name(self):
        from infrastructure.verification.driver import page_excerpt
        failing = {'stage': 'acceptance', 'covers': ['SCN-A'], 'title': 'SCN-A: t', 'page_alerts': [],
            'errors': ["TimeoutError: locator.click: Timeout 8000ms exceeded.\n  - waiting for getByRole('link', "
                "{ name: 'Orders', exact: true })"],
            'page': '- banner:\n  - link "Flights"\n- main:\n  - heading "My account"\n  - link "My Orders"\n'
                + '\n'.join(f'  - text "filler {i}"' for i in range(40))}
        excerpt = page_excerpt(failing)
        self.assertIn('link "My Orders"', excerpt)
        self.assertNotIn('filler 30', excerpt)
        self.assertIn('link "My Orders"', feedback(report(3, [failing]), repeated=False, remaining={}))
        self.assertEqual(page_excerpt({'errors': ['x']}), '')


class StrictGeneratedTestsTests(unittest.TestCase):
    def test_generated_tests_are_as_strict_as_the_evaluator(self):
        from infrastructure.verification.acceptance import AUTHOR, REVIEWER
        self.assertIn('without .first(), .last() or\n.nth()', AUTHOR)
        self.assertIn('Never correct it with .first(), .last() or .nth().', REVIEWER)
        self.assertIn('case-insensitive exact', AUTHOR)


class RoleConflictTests(unittest.TestCase):
    def test_generated_tests_giving_one_control_two_roles_are_named(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        from infrastructure.verification.acceptance import AcceptanceSuite
        from infrastructure.verification.driver import role_conflicts
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {
                'generated/a.spec.ts': "test('SCN-4.3: open', async ({ page }) => {\n  await page.getByRole('menu')"
                    ".getByRole('button', { name: 'Orders', exact: true }).click();\n});\n",
                'generated/b.spec.ts': "test('SCN-4.2: find', async ({ page }) => {\n  await page.getByRole('link', "
                    "{ name: /^Orders$/i }).click();\n  await page.getByRole('heading', { name: 'Orders' });\n"
                    "  await page.getByRole('link', { name: 'Help' }).or(page.getByRole('button', { name: 'Help' }));\n});\n",
                'generated/c.spec.ts': "test('SCN-9: x', async ({ page }) => {\n  await page.getByRole('button', "
                    "{ name: 'Help' });\n});\n",
                'external/d.spec.ts': "test('REQ: y', async ({ page }) => {\n  page.getByRole('tab', { name: 'Orders' });\n});\n"}
            for relative, text in files.items():
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_text(text, encoding='utf-8')
            suite = SimpleNamespace(directory=root, disputed=set(), files={relative: {'origin': relative.split('/')[0]
                .replace('external', 'external')} for relative in files})
            conflicts = AcceptanceSuite.role_conflicts(suite)
            # One generated test with each role; .or() accepts both; external tests and headings do not count.
            self.assertEqual(conflicts, {'orders': {'button': ['SCN-4.3'], 'link': ['SCN-4.2']}})
            failing = report(5, [failure('SCN-4.2', locator="getByRole('link', { name: /^Orders$/i })")])
            failing['role_conflicts'] = conflicts
            text = role_conflicts(failing)
            self.assertIn("'orders': button in SCN-4.3; link in SCN-4.2", text)
            self.assertIn('a menu a control opens that opens a page is a link', text)
            self.assertIn(text, feedback(failing, repeated=False, remaining={}))
            # A conflict no failing test touches stays out of the feedback.
            failing['failures'] = [failure('SCN-9', locator="getByRole('button', { name: 'Save' })")]
            self.assertEqual(role_conflicts(failing), '')
            suite.disputed = {'generated/a.spec.ts'}
            self.assertEqual(AcceptanceSuite.role_conflicts(suite), {})

    def test_the_author_knows_the_role_of_menu_entries(self):
        from infrastructure.verification.acceptance import AUTHOR, REVIEWER
        self.assertIn('a link for an entry that opens a page, a menuitem for an action', AUTHOR)
        self.assertIn('or opens a page from a navigation or a menu', REVIEWER)
        self.assertIn('getByText(text, { exact: true })', AUTHOR)


class RelaxedRoleTests(unittest.TestCase):
    def test_a_widget_role_the_requirements_never_state_also_accepts_a_link_or_a_button(self):
        from infrastructure.verification.acceptance import relax_roles, role_uses
        source = ("test('SCN-4.3: open', async ({ page }) => {\n"
            "  const menu = page.getByRole('menu', { name: 'Account (main)' });\n"
            "  await menu.getByRole('menuitem', { name: 'Orders', exact: true }).click();\n"
            "  await expect(page.getByRole('menu')\n    .getByRole('menuitem', { name: /^Log out$/i })).toBeVisible();\n"
            "  await page.getByRole('tab', { name: 'Details' }).click();\n"
            "  await page.getByRole('button', { name: 'Pay' }).click();\n});\n")
        relaxed = relax_roles(source, {'tab'})
        self.assertIn("menu.getByRole('link', { name: 'Orders', exact: true }).or(menu.getByRole('button', "
            "{ name: 'Orders', exact: true })).or(menu.getByRole('menuitem', { name: 'Orders', exact: true })).click()",
            relaxed)
        self.assertIn(".or(page.getByRole('menu')\n    .getByRole('menuitem', { name: /^Log out$/i }))).toBeVisible()",
            relaxed)
        self.assertIn("page.getByRole('tab', { name: 'Details' }).click()", relaxed)    # Stated: kept strict.
        self.assertIn("page.getByRole('button', { name: 'Pay' }).click()", relaxed)
        self.assertEqual(relaxed.count('(') - relaxed.count(')'), source.count('(') - source.count(')'))
        self.assertEqual(relax_roles(relaxed, {'tab'}), relaxed)                         # Applied once.
        self.assertEqual(relax_roles(source, set(WIDGETS)), source)
        # Relaxed lines no longer count as a role conflict between generated tests.
        self.assertNotIn('orders', {name for _, _, name in role_uses(relaxed)})

    def test_the_conventions_of_lean_reach_the_agent(self):
        from pathlib import Path
        from infrastructure.runtime.delegation import acceptance_rules
        rules = acceptance_rules((Path(__file__).parents[1] / 'profiles/arcbench-app/workflow.md').read_text(encoding='utf-8'))
        for rule in ('joins children without spaces', 'never shares its name with another control',
                'a covered button cannot be clicked', 'never by a timestamp', "within that\n  user's items only",
                'starts at its first step again', 'belongs to the visitor', 'a heading with exactly that text'):
            self.assertIn(rule, rules)


WIDGETS = ('menuitem', 'menuitemcheckbox', 'menuitemradio', 'tab', 'treeitem', 'switch')


class StatedLocatorTests(unittest.TestCase):
    def test_a_test_failing_on_an_element_the_requirement_states_is_never_set_aside(self):
        from types import SimpleNamespace
        from infrastructure.verification.acceptance import AcceptanceSuite
        contract = [{'role': 'link', 'name': 'Terms and conditions'}, {'role': 'checkbox', 'name': 'Terms and conditions'},
            {'role': 'link', 'name': 'x', 'pattern': True}]
        suite = SimpleNamespace(files={'generated/p.spec.ts': {'origin': 'generated', 'requirement': 'REQ-5.4'}},
            catalog=SimpleNamespace(contract_for=lambda requirement: contract), disputed={'generated/p.spec.ts'},
            review_attempts={'generated/p.spec.ts': 2}, reviews=[{'file': 'generated/p.spec.ts', 'decision': 'corrected'}],
            _manifest=lambda: None)
        suite.stated_missing = lambda relative, errors: AcceptanceSuite.stated_missing(suite, relative, errors)
        errors = ["TimeoutError: locator.click: Timeout 8000ms exceeded.\n  - waiting for getByRole('region', { name: "
            "'Payment', exact: true }).getByRole('link', { name: 'Terms and conditions', exact: true })"]
        self.assertEqual(suite.stated_missing('generated/p.spec.ts', errors), ["'Terms and conditions' (role=link)"])
        self.assertFalse(AcceptanceSuite.dispute(suite, 'generated/p.spec.ts', errors))
        self.assertEqual(suite.disputed, set())                     # Counted again.
        self.assertTrue(AcceptanceSuite.dispute(suite, 'generated/p.spec.ts', ["getByRole('button', { name: 'Pay' })"]))
        failing = failure('SCN-5.4')
        failing['stated'] = ["'Terms and conditions' (role=link)"]
        self.assertIn("The requirement states 'Terms and conditions' (role=link)",
            feedback(report(3, [failing]), repeated=False, remaining={}))


if __name__ == '__main__':
    unittest.main()
