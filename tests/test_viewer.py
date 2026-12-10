import unittest
from datetime import datetime
from io import StringIO
from unittest.mock import patch

from event import Event
from time_range import TimeRange
from viewer import ViewMode, Viewer


class TestViewer(unittest.TestCase):
    def setUp(self):
        self.visible = Event(
            title="Get groceries",
            id="event-1",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(datetime(2026, 12, 4, 9), datetime(2026, 12, 4, 10)),
        )
        self.overlapping = Event(
            title="Study for final",
            id="event-2",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(datetime(2026, 12, 1), datetime(2026, 12, 13)),
        )
        self.outside = Event(
            title="January event",
            id="event-3",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(datetime(2027, 1, 3), datetime(2027, 1, 4)),
        )
        self.viewer = Viewer(
            current_date_range=TimeRange(datetime(2026, 12, 4), datetime(2026, 12, 10)),
            all_items=[self.outside, self.visible, self.overlapping],
            view_mode=ViewMode.WEEK,
        )

    # Integration tests
    def test_display_items_filters_overlaps_and_sorts_chronologically(self):
        output = StringIO()
        with patch("sys.stdout", output):
            self.viewer.display_items()

        rendered = output.getvalue()
        self.assertIn("Get groceries", rendered)
        self.assertIn("Study for final", rendered)
        self.assertNotIn("January event", rendered)
        self.assertLess(rendered.index("Study for final"), rendered.index("Get groceries"))

    def test_display_inspect_view_shows_item_metadata(self):
        self.viewer.current_inspecting_item = self.visible
        output = StringIO()
        with patch("sys.stdout", output):
            self.viewer.display_inspect_view()

        rendered = output.getvalue()
        for field in ("TITLE:", "CLASS:", "CREATION DATE:", "STATUS:", "TIME RANGE:", "PRIORITY:", "DESCRIPTION:"):
            self.assertIn(field, rendered)
        self.assertIn("Get groceries", rendered)

    def test_inspect_view_without_item_reports_error(self):
        self.viewer.current_inspecting_item = None
        output = StringIO()
        with patch("sys.stdout", output):
            self.viewer.display_inspect_view()

        self.assertTrue(output.getvalue().strip())


if __name__ == "__main__":
    unittest.main()