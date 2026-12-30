"""Executable checks using only synthetic data and the Python standard library."""

import unittest
from datetime import timedelta

from examples.kpi_lab.lab import (
    Counters, Minute, Phase, Receipt, RepairAction, counters_for,
    demo_receipts, plan_recovery, select_receipt, six_hour_rollup,
)


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.start, self.early, self.full, self.rest = demo_receipts()

    def test_full_wins_before_filter_even_when_empty(self):
        empty = Receipt(self.start, Phase.FULL, self.full.expected_sources,
                        self.full.proven_sources, ())
        selected = select_receipt((self.early, empty), self.start)
        self.assertIs(selected, empty)
        self.assertEqual(counters_for(selected, "Group-A"), Counters())

    def test_no_receipt_means_missing_not_empty(self):
        self.assertIsNone(select_receipt((), self.start))

    def test_early_is_available(self):
        self.assertIs(select_receipt((self.early,), self.start), self.early)

    def test_ambiguous_phase_is_rejected(self):
        with self.assertRaises(ValueError):
            select_receipt((self.full, self.full), self.start)

    def test_incomplete_source_set_is_rejected(self):
        with self.assertRaises(ValueError):
            Receipt(self.start, Phase.FULL, self.full.expected_sources,
                    frozenset({"Source-A"}), ())

    def test_duplicate_native_identity_is_rejected(self):
        row = self.full.rows[0]
        with self.assertRaises(ValueError):
            Receipt(self.start, Phase.FULL, self.full.expected_sources,
                    self.full.proven_sources, (row, row))

    def test_out_of_early_scope_is_rejected(self):
        with self.assertRaises(ValueError):
            Receipt(self.start, Phase.EARLY, self.full.expected_sources,
                    self.full.proven_sources,
                    (Minute(self.start + timedelta(minutes=50), "Group-A", Counters()),))

    def test_weighted_ratios_and_mean(self):
        result = six_hour_rollup((self.early, self.full, *self.rest), self.start)
        self.assertEqual(result, Counters(110, 19, 2900, 19))
        self.assertAlmostEqual(result.asr_percent, 19 / 110 * 100)
        self.assertAlmostEqual(result.mean_delay_ms, 2900 / 19)

    def test_missing_and_early_only_contributor_refuse_rollup(self):
        for rows in ((self.full, *self.rest[:-1]), (self.early, *self.rest)):
            self.assertIsNone(six_hour_rollup(rows, self.start))

    def test_complete_zero_is_not_missing(self):
        result = six_hour_rollup((self.full, *self.rest), self.start, "Group-B")
        self.assertEqual(result, Counters())
        self.assertIsNone(result.asr_percent)
        self.assertIsNone(result.mean_delay_ms)

    def test_misaligned_rollup_is_rejected(self):
        with self.assertRaises(ValueError):
            six_hour_rollup((self.full, *self.rest), self.start + timedelta(hours=1))


class RecoveryTests(unittest.TestCase):
    expected = {"attempts": 110, "answers": 19}

    def plan(self, observed, **kwargs):
        return plan_recovery(self.expected, observed,
                             source_certified=kwargs.pop("source_certified", True), **kwargs)

    def test_exact_match_reuses(self):
        self.assertEqual(self.plan(self.expected).action, RepairAction.REUSE)

    def test_missing_only_preserves_existing(self):
        result = self.plan({"attempts": 110})
        self.assertEqual(result.action, RepairAction.MISSING_ONLY)
        self.assertEqual(result.missing, ("answers",))

    def test_conflicting_value_type_or_identity_does_not_send(self):
        for observed in ({"attempts": 111}, {"attempts": 110.0},
                         {"attempts": True}, {"extra": 1}):
            result = self.plan(observed)
            self.assertEqual(result.action, RepairAction.CONFLICT)
            self.assertEqual(result.missing, ())

    def test_unresolved_send_is_quarantined(self):
        self.assertEqual(self.plan({}, unresolved_send=True).action, RepairAction.QUARANTINE)

    def test_unproved_source_is_not_repaired(self):
        self.assertEqual(self.plan({}, source_certified=False).action, RepairAction.UNPROVEN)

    def test_empty_expected_and_observed_is_valid_reuse(self):
        self.assertEqual(plan_recovery({}, {}, source_certified=True).action, RepairAction.REUSE)


if __name__ == "__main__":
    unittest.main()
