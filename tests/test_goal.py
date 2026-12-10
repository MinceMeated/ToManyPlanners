import unittest
from datetime import datetime
from goal import Goal
from time_range import TimeRange

class TestGoal(unittest.TestCase):
    # Integration tests
    def test_goal_requires_a_start_date(self):
        with self.assertRaises((TypeError, ValueError)):
            Goal(
                title="Submit proposal",
                id="goal-1",
                creation_date=datetime(2026, 11, 1),
                time_range=TimeRange(),
            )

    def test_goal_can_have_no_end_date(self):
        start = datetime(2026, 12, 4)
        goal = Goal(
            title="Submit proposal",
            id="goal-2",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(start),
        )

        self.assertEqual(goal.get_time_range().get_start_datetime(), start)
        self.assertIsNone(goal.get_time_range().get_end_datetime())


if __name__ == "__main__":
    unittest.main()