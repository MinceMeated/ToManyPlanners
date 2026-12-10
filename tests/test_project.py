import unittest
from datetime import datetime

from project import Project
from time_range import TimeRange


class TestProject(unittest.TestCase):
    # Integration tests
    def test_project_requires_both_dates(self):
        with self.assertRaises((TypeError, ValueError)):
            Project(
                title="Study for final",
                id="project-1",
                creation_date=datetime(2026, 11, 1),
                time_range=TimeRange(datetime(2026, 12, 4)),
            )

    def test_project_accepts_a_valid_date_range(self):
        start = datetime(2026, 12, 4)
        end = datetime(2026, 12, 13)
        project = Project(
            title="Study for final",
            id="project-2",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(start, end),
        )

        self.assertEqual(project.get_time_range().get_start_datetime(), start)
        self.assertEqual(project.get_time_range().get_end_datetime(), end)

    def test_project_rejects_end_before_start(self):
        with self.assertRaises(ValueError):
            Project(
                title="Study for final",
                id="project-3",
                creation_date=datetime(2026, 11, 1),
                time_range=TimeRange(datetime(2026, 12, 13), datetime(2026, 12, 4)),
            )


if __name__ == "__main__":
    unittest.main()