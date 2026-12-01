import json
import unittest

from infrastructure.requirements.clock import benchmark_clock, config_source
from infrastructure.runtime.requirements import without_seed_payloads


class BenchmarkClockTest(unittest.TestCase):
    def test_advancing_clock_with_zone_from_another_sentence(self):
        text = ('Dates and times use Asia/Shanghai. The application, client, server and evaluator start at '
                '2026-07-21T00:00:00+08:00; client and server clocks advance together with elapsed time.')
        self.assertEqual(benchmark_clock(text),
                         {'start': '2026-07-21T00:00:00+08:00', 'timeZone': 'Asia/Shanghai', 'advances': True})

    def test_shared_clock_sentence(self):
        text = 'Dates and public countdowns use Asia/Shanghai and the shared application/evaluator clock 2026-07-19T08:00:00+08:00.'
        self.assertEqual(benchmark_clock(text)['start'], '2026-07-19T08:00:00+08:00')

    def test_fixed_time_does_not_advance(self):
        text = ('The application, server and evaluator use the fixed UTC time 2026-07-21T12:02:00Z. '
                'Missing timestamps use 2026-07-15T12:00:00Z.')
        self.assertEqual(benchmark_clock(text),
                         {'start': '2026-07-21T12:02:00Z', 'timeZone': 'UTC', 'advances': False})

    def test_default_values_are_not_a_clock(self):
        self.assertIsNone(benchmark_clock('Missing timestamps use 2026-07-15T12:00:00Z.'))
        self.assertIsNone(benchmark_clock('No fixed benchmark clock or historical seed data is required.'))

    def test_config_source(self):
        self.assertIn('= null;', config_source(None))
        source = config_source({'start': '2026-10-06T12:00:00Z', 'timeZone': 'UTC', 'advances': True})
        self.assertIn('{ start: "2026-10-06T12:00:00Z", timeZone: "UTC", advances: true }', source)


class SeedPayloadTest(unittest.TestCase):
    def test_json_records_become_pointers(self):
        record = json.dumps({'accounts': [{'username': 'a', 'password': 'p'}]})
        source = f'      Given: |-\n        A user exists.\n        Seed prerequisites:\n        - account directory: {record}\n'
        compact = without_seed_payloads(source)
        self.assertNotIn('"username"', compact)
        self.assertIn('- account directory: (record merged into SEED_DATA.json under "account directory")', compact)

    def test_other_lines_are_kept(self):
        source = '  - id: REQ-1\n  - note: {not json}\n'
        self.assertEqual(without_seed_payloads(source), source)


class DeclaredAccountTests(unittest.TestCase):
    def test_the_declared_account_is_seeded_besides_its_scenario_copies(self):
        from infrastructure.runtime.requirements import account_identities, declared_accounts
        texts = ['Scenario account identities: {"user@example.com": "user+a1@example.com"}. Use the declared login.',
            'Scenario account identities: {"user@example.com": "user+b2@example.com"}.']
        identities = account_identities(texts)
        self.assertEqual(identities, {'user@example.com': {'user+a1@example.com', 'user+b2@example.com'}})
        seeds = {'customers': {'accounts': [{'email': 'user+a1@example.com', 'password': 'Pass123!', 'name': 'Store'},
            {'email': 'user+b2@example.com', 'password': 'Pass123!', 'name': 'Store'}]}}
        accounts = declared_accounts(seeds, identities)['customers']['accounts']
        self.assertEqual(len(accounts), 3)
        self.assertIn({'email': 'user@example.com', 'password': 'Pass123!', 'name': 'Store'}, accounts)
        # Already declared: nothing is added; no identities: unchanged.
        self.assertEqual(len(declared_accounts(seeds, identities)['customers']['accounts']), 3)
        self.assertEqual(declared_accounts({'a': [1]}, {}), {'a': [1]})


if __name__ == '__main__':
    unittest.main()
