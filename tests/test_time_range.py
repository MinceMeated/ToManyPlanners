import unittest
from datetime import date, datetime, time, timedelta

from time_range import TimeRange


class TestTimeRange(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 4, 9)
        self.end = datetime(2026, 12, 4, 10)

    # Unit tests
    def test_stores_start_and_end(self):
        time_range = TimeRange(self.start, self.end)

        self.assertEqual(time_range.get_start_datetime(), self.start)
        self.assertEqual(time_range.get_end_datetime(), self.end)

    def test_rejects_end_before_start(self):
        with self.assertRaises(ValueError):
            TimeRange(self.end, self.start)

    def test_verify_start_less_than_end(self):
        time_range = TimeRange(self.start, self.end)
        self.assertTrue(time_range.verify_start_less_than_end())

        time_range.set_end_datetime(self.start - timedelta(hours=1))
        self.assertFalse(time_range.verify_start_less_than_end())

    def test_all_day_range_uses_same_start_and_end(self):
        time_range = TimeRange(self.start, self.end)
        time_range.set_all_day_flag_true()

        self.assertTrue(time_range.get_all_day_flag())
        self.assertEqual(time_range.get_end_datetime(), time_range.get_start_datetime())

    def test_changing_start_date_preserves_time(self):
        time_range = TimeRange(self.start, self.end)
        new_date = datetime(2026, 12, 6).date()

        time_range.change_start_date(new_date)

        self.assertEqual(time_range.get_start_datetime(), datetime(2026, 12, 6, 9))

    def test_month_and_year_include_both_ends(self):
        time_range = TimeRange(self.start, datetime(2027, 1, 2, 10))

        self.assertIn("December", time_range.month())
        self.assertIn("January", time_range.month())
        self.assertIn("2026", time_range.year())
        self.assertIn("2027", time_range.year())

    def test_remove_end_date_time_makes_range_open_ended(self):
        time_range = TimeRange(self.start, self.end)

        time_range.remove_end_date_time()

        self.assertIsNone(time_range.get_end_datetime())

    def test_accepts_dates_and_rejects_other_types(self):
        time_range = TimeRange(date(2026, 12, 4))
        self.assertEqual(time_range.get_start_datetime(), datetime(2026, 12, 4))
        with self.assertRaises(TypeError):
            TimeRange("2026-12-04")

    def test_start_and_end_setters_and_date_time_mutators(self):
        time_range = TimeRange(self.start, self.end)
        time_range.change_start_time(time(8, 30))
        time_range.change_start_date(date(2026, 12, 5))
        time_range.set_end_datetime(datetime(2026, 12, 5, 11))
        time_range.change_end_time(time(12))
        time_range.change_end_date(date(2026, 12, 6))

        self.assertEqual(time_range.get_start_datetime(), datetime(2026, 12, 5, 8, 30))
        self.assertEqual(time_range.get_end_datetime(), datetime(2026, 12, 6, 12))

    def test_all_day_false_and_add_date_time_methods(self):
        time_range = TimeRange(self.start, self.end)
        time_range.set_all_day_flag_true()
        time_range.set_all_day_flag_false()
        time_range.add_start_date_time(datetime(2026, 12, 5, 9))
        time_range.add_end_date_time(datetime(2026, 12, 5, 10))

        self.assertFalse(time_range.get_all_day_flag())
        self.assertEqual(time_range.get_start_datetime(), datetime(2026, 12, 5, 9))
        self.assertEqual(time_range.get_end_datetime(), datetime(2026, 12, 5, 10))

    def test_missing_dates_reject_time_mutation_and_unknown_ranges(self):
        time_range = TimeRange()
        self.assertEqual(time_range.month(), "Unknown")
        self.assertEqual(time_range.year(), "Unknown")
        with self.assertRaises(ValueError):
            time_range.change_start_time(time(9))
        with self.assertRaises(ValueError):
            time_range.change_end_date(date(2026, 12, 5))
        with self.assertRaises(TypeError):
            time_range.overlaps(None)

    def test_overlap_includes_boundary_and_rejects_separate_ranges(self):
        first = TimeRange(self.start, self.end)
        touching = TimeRange(self.end, self.end + timedelta(hours=1))
        separate = TimeRange(self.end + timedelta(days=1))

        self.assertTrue(first.overlaps(touching))
        self.assertFalse(first.overlaps(separate))
        self.assertFalse(first.overlaps(TimeRange()))

if __name__ == "__main__":
    unittest.main()