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


class StrictGeneratedTestsTests(unittest.TestCase):
    def test_generated_tests_are_as_strict_as_the_evaluator(self):
        from infrastructure.verification.acceptance import AUTHOR, REVIEWER
        self.assertIn('without .first(), .last() or\n.nth()', AUTHOR)
        self.assertIn('Never correct it with .first(), .last() or .nth().', REVIEWER)


if __name__ == '__main__':
    unittest.main()
