import unittest
from datetime import datetime
from event import Event
from time_range import TimeRange

class TestEvent(unittest.TestCase):
    # Integration tests
    def test_event_requires_a_start_date(self):
        with self.assertRaises((TypeError, ValueError)):
            Event(
                title="Get groceries",
                id="event-1",
                creation_date=datetime(2026, 11, 1),
                time_range=TimeRange(),
            )

    def test_event_accepts_a_start_without_an_end(self):
        start = datetime(2026, 12, 4, 9)
        event = Event(
            title="Get groceries",
            id="event-2",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(start),
        )

        self.assertEqual(event.get_time_range().get_start_datetime(), start)
        self.assertIsNone(event.get_time_range().get_end_datetime())


if __name__ == "__main__":
    unittest.main()