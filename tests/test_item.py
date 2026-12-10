import unittest
from datetime import datetime
from event import Event
from item import Item, Priority, Status
from time_range import TimeRange

class TestItem(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 4, 9)
        self.item = Event(
            title="Review notes",
            id="item-1",
            creation_date=datetime(2026, 11, 1),
            time_range=TimeRange(self.start, datetime(2026, 12, 4, 10)),
        )

    # Unit tests
    def test_required_and_default_values(self):
        self.assertEqual(self.item.get_title(), "Review notes")
        self.assertEqual(self.item.get_id(), "item-1")
        self.assertEqual(self.item.get_status(), Status.NOT_STARTED)
        self.assertIsNone(self.item.get_priority())
        self.assertEqual(self.item.get_description(), "")

    def test_title_cannot_be_empty(self):
        with self.assertRaises(ValueError):
            Event(
                title="",
                id="item-2",
                creation_date=datetime(2026, 11, 1),
                time_range=TimeRange(self.start),
            )

    def test_change_title_and_status(self):
        self.item.change_title("Final review")
        self.item.change_status(Status.IN_PROGRESS)

        self.assertEqual(self.item.get_title(), "Final review")
        self.assertEqual(self.item.get_status(), Status.IN_PROGRESS)

    def test_optional_fields_can_be_updated(self):
        self.item.set_priority(Priority.HIGH)
        self.item.set_description("Use the lecture notes.")

        self.assertEqual(self.item.get_priority(), Priority.HIGH)
        self.assertEqual(self.item.get_description(), "Use the lecture notes.")
    def test_base_item_is_abstract(self):
        with self.assertRaises(TypeError):
            Item("Title", "id", datetime(2026, 1, 1), TimeRange(self.start))

    def test_identifier_creation_date_and_title_setters(self):
        self.item.set_id("item-2")
        self.item.set_creation_date(datetime(2026, 11, 2))
        self.item.set_title("Updated notes")

        self.assertEqual(self.item.get_id(), "item-2")
        self.assertEqual(self.item.get_creation_date(), datetime(2026, 11, 2))
        self.assertEqual(self.item.get_title(), "Updated notes")
        with self.assertRaises(ValueError):
            self.item.set_id(" ")
        with self.assertRaises(TypeError):
            self.item.set_creation_date("2026-11-02")

    def test_string_status_priority_and_invalid_values(self):
        self.item.set_status("in progress")
        self.item.set_priority("low")
        self.assertEqual(self.item.get_status(), Status.IN_PROGRESS)
        self.assertEqual(self.item.get_priority(), Priority.LOW)

        self.item.set_priority("")
        self.assertIsNone(self.item.get_priority())
        with self.assertRaises(ValueError):
            self.item.set_status("blocked")
        with self.assertRaises(ValueError):
            self.item.set_priority("urgent")
        with self.assertRaises(TypeError):
            self.item.set_description(None)

    def test_all_time_range_mutators(self):
        self.item.change_start_time(datetime(2026, 12, 4, 8, 30))
        self.item.change_end_date(datetime(2026, 12, 5).date())
        self.item.change_start_date(datetime(2026, 12, 5).date())
        self.item.change_end_time(datetime(2026, 12, 5, 10, 30))
        self.item.add_end_date_time(datetime(2026, 12, 5, 12))

        self.assertEqual(self.item.get_time_range().get_start_datetime(), datetime(2026, 12, 5, 8, 30))
        self.assertEqual(self.item.get_time_range().get_end_datetime(), datetime(2026, 12, 5, 12))

        self.item.set_time_range(TimeRange(datetime(2026, 12, 5, 9)))
        self.item.remove_end_date_time()
        self.assertIsNone(self.item.get_time_range().get_end_datetime())
        with self.assertRaises(TypeError):
            self.item.set_time_range(None)

    def test_string_representation_contains_item_title(self):
        self.assertIn("Review notes", str(self.item))

    # Integration tests
    def test_start_date_time_changes_delegate_to_time_range(self):
        new_start = datetime(2026, 12, 5, 11)
        self.item.add_start_date_time(new_start)

        self.assertEqual(self.item.get_time_range().get_start_datetime(), new_start)


if __name__ == "__main__":
    unittest.main()