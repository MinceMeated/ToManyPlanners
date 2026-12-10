import unittest
from datetime import datetime
from io import StringIO
from unittest.mock import patch
from main import Main, ViewType
from viewer import ViewMode
from item import Priority, Status
from project import Project
from time_range import TimeRange

class TestMain(unittest.TestCase):
    def setUp(self):
        self.app = Main()

    # Unit tests
    def test_prompt_menus_route_to_requested_action(self):
        with patch("builtins.input", side_effect=["1"]), patch.object(self.app, "change_view") as action:
            self.app.prompt_calendar_action()
        action.assert_called_once()

        with patch("builtins.input", side_effect=["2"]), patch.object(self.app, "delete_selected_item") as action:
            self.app.prompt_inspect_action()
        action.assert_called_once()

        with patch("builtins.input", side_effect=["4"]):
            self.app.prompt_inspect_action()
        self.assertTrue(self.app.should_quit)

    def test_add_item_menu_routes_each_item_type(self):
        for choice, method in (("1", "create_goal"), ("2", "create_event"), ("3", "create_project")):
            with self.subTest(choice=choice), patch("builtins.input", side_effect=[choice]), patch.object(self.app, method) as create:
                self.app._choose_item_type_and_create()
            create.assert_called_once()

    # Integration tests
    def test_startup_item_ids_are_unique(self):
        ids = [item.get_id() for item in self.app.item_list]

        self.assertEqual(len(ids), len(set(ids)))

    def test_sync_viewer_copies_application_state(self):
        self.app.sync_viewer()

        self.assertEqual(self.app.viewer.all_items, self.app.item_list)
        self.assertEqual(self.app.viewer.current_inspecting_item, self.app.selected_item)

    def test_change_view_to_selected_week(self):
        with patch("builtins.input", side_effect=["2", "2"]):
            self.app.change_view()

        self.assertEqual(self.app.viewer.view_mode, ViewMode.WEEK)
        self.assertEqual(self.app.viewer.current_date_range.get_start_datetime().date(), datetime(2026, 12, 6).date())
        self.assertEqual(self.app.viewer.current_date_range.get_end_datetime().date(), datetime(2026, 12, 12).date())

    def test_change_view_reprompts_invalid_selection(self):
        with patch("builtins.input", side_effect=["9", "3", "2026-12-06"]):
            self.app.change_view()

        self.assertEqual(self.app.viewer.view_mode, ViewMode.DAY)
        self.assertEqual(self.app.viewer.current_date_range.get_start_datetime().date(), datetime(2026, 12, 6).date())
        self.assertEqual(self.app.viewer.current_date_range.get_end_datetime().date(), datetime(2026, 12, 6).date())

    def test_deleted_selected_item_returns_to_calendar(self):
        selected = self.app.item_list[0]
        self.app.item_list = [selected]
        self.app.selected_item = selected
        self.app.view_type = ViewType.INSPECT

        with patch("builtins.input", side_effect=["1"]):
            self.app.delete_item()

        self.assertNotIn(selected, self.app.item_list)
        self.assertIsNone(self.app.selected_item)
        self.assertEqual(self.app.view_type, ViewType.CALENDAR)

    def test_create_goal_reprompts_and_sets_optional_fields(self):
        answers = ["", "Presentation goal", "invalid", "2026-12-20", "9", "3", "8", "1", "Finish slides"]
        with patch("builtins.input", side_effect=answers):
            goal = self.app.create_goal()

        self.assertIn(goal, self.app.item_list)
        self.assertEqual(goal.get_title(), "Presentation goal")
        self.assertEqual(goal.get_status(), Status.COMPLETED)
        self.assertEqual(goal.get_priority(), Priority.HIGH)
        self.assertEqual(goal.get_description(), "Finish slides")

    def test_create_event_accepts_date_time_and_optional_defaults(self):
        answers = ["Study session", "bad date", "2026-12-08 09:30", "", "", ""]
        with patch("builtins.input", side_effect=answers):
            event = self.app.create_event()

        self.assertIn(event, self.app.item_list)
        self.assertEqual(event.get_time_range().get_start_datetime(), datetime(2026, 12, 8, 9, 30))
        self.assertIsNone(event.get_priority())

    def test_create_project_rejects_end_before_start(self):
        answers = [
            "Final project", "2026-12-04 09:30", "2026-12-04 08:30",
            "2026-12-05 10:00", "", "", "",
        ]
        with patch("builtins.input", side_effect=answers):
            project = self.app.create_project()

        self.assertIsInstance(project, Project)
        self.assertEqual(project.get_time_range().get_end_datetime(), datetime(2026, 12, 5, 10))

    def test_inspect_item_reprompts_for_invalid_index(self):
        with patch("builtins.input", side_effect=["0", "1"]):
            self.app.inspect_item()

        self.assertIs(self.app.selected_item, self.app.viewer.get_displayed_items()[0])
        self.assertEqual(self.app.view_type, ViewType.INSPECT)

    def test_inspect_and_delete_with_no_visible_items(self):
        self.app.current_date_range = TimeRange(datetime(2027, 2, 1))
        output = StringIO()
        with patch("sys.stdout", output):
            self.app.inspect_item()
            self.app.delete_item()

        self.assertIn("no displayed items", output.getvalue().lower())

    def test_edit_selected_item_fields(self):
        selected = self.app.item_list[0]
        self.app.selected_item = selected

        with patch("builtins.input", side_effect=["1", "Updated groceries"]):
            self.app.edit_item()
        self.assertEqual(selected.get_title(), "Updated groceries")

        with patch("builtins.input", side_effect=["2", "3"]):
            self.app.edit_item()
        self.assertEqual(selected.get_status(), Status.COMPLETED)

        with patch("builtins.input", side_effect=["3", "2"]):
            self.app.edit_item()
        self.assertEqual(selected.get_priority(), Priority.MEDIUM)

        with patch("builtins.input", side_effect=["4", "Buy milk"]):
            self.app.edit_item()
        self.assertEqual(selected.get_description(), "Buy milk")

    def test_edit_start_and_optional_end_dates(self):
        selected = self.app.item_list[0]
        self.app.selected_item = selected

        with patch("builtins.input", side_effect=["5", "2026-12-05"]):
            self.app.edit_item()
        self.assertEqual(selected.get_time_range().get_start_datetime().date(), datetime(2026, 12, 5).date())

        with patch("builtins.input", side_effect=["6", "2026-12-04", "2026-12-06"]):
            self.app.edit_item()
        self.assertEqual(selected.get_time_range().get_end_datetime().date(), datetime(2026, 12, 6).date())

    def test_edit_project_end_date_reprompts_for_invalid_range(self):
        self.app.selected_item = self.app.item_list[1]
        with patch("builtins.input", side_effect=["6", "2026-12-01", "2026-12-14"]):
            self.app.edit_item()

        self.assertEqual(
            self.app.selected_item.get_time_range().get_end_datetime().date(),
            datetime(2026, 12, 14).date(),
        )

    def test_change_view_from_inspect_returns_to_calendar_with_new_range(self):
        self.app.selected_item = self.app.item_list[0]
        self.app.view_type = ViewType.INSPECT

        with patch("builtins.input", side_effect=["1", "2", "2"]):
            self.app.prompt_inspect_action()

        self.assertEqual(self.app.view_type, ViewType.CALENDAR)
        self.assertEqual(self.app.view_mode, ViewMode.WEEK)
        self.assertEqual(self.app.viewer.view_mode, ViewMode.WEEK)
        self.assertEqual(self.app.current_date_range.get_start_datetime().date(), datetime(2026, 12, 6).date())

    def test_confirmed_inspect_delete_removes_selected_item_and_returns_to_month(self):
        selected = self.app.item_list[0]
        self.app.selected_item = selected
        self.app.view_type = ViewType.INSPECT
        self.app.view_mode = ViewMode.WEEK
        output = StringIO()

        with patch("builtins.input", side_effect=["2", "yes"]) as mocked_input, patch("sys.stdout", output):
            self.app.prompt_inspect_action()

        self.assertIn('Delete "Get Groceries"?', mocked_input.call_args_list[1].args[0])
        self.assertNotIn(selected, self.app.item_list)
        self.assertIsNone(self.app.selected_item)
        self.assertEqual(self.app.view_type, ViewType.CALENDAR)
        self.assertEqual(self.app.view_mode, ViewMode.MONTH)
        self.assertEqual(self.app.viewer.view_mode, ViewMode.MONTH)
        self.assertEqual(
            self.app.current_date_range.get_start_datetime().date(),
            datetime(2026, 11, 29).date(),
        )

    def test_cancelled_inspect_delete_keeps_item_and_inspect_view(self):
        selected = self.app.item_list[0]
        self.app.selected_item = selected
        self.app.view_type = ViewType.INSPECT

        with patch("builtins.input", side_effect=["2", "no"]):
            self.app.prompt_inspect_action()

        self.assertIn(selected, self.app.item_list)
        self.assertIs(self.app.selected_item, selected)
        self.assertEqual(self.app.view_type, ViewType.INSPECT)

    def test_inspect_delete_confirms_again_after_invalid_answer(self):
        selected = self.app.item_list[0]
        self.app.selected_item = selected
        output = StringIO()
        with patch("builtins.input", side_effect=["2", "maybe", "y"]), patch("sys.stdout", output):
            self.app.prompt_inspect_action()

        self.assertNotIn(selected, self.app.item_list)
        self.assertIn("Please answer yes or no.", output.getvalue())

    def test_main_loop_renders_calendar_then_exits(self):
        with patch.object(self.app.viewer, "display_items") as display, patch.object(
            self.app, "prompt_calendar_action", side_effect=lambda: setattr(self.app, "should_quit", True)
        ):
            self.app.main()

        display.assert_called_once()

    def test_main_loop_recovers_from_missing_inspected_item(self):
        calendar_calls = 0

        def navigate_without_selection():
            nonlocal calendar_calls
            calendar_calls += 1
            if calendar_calls == 1:
                self.app.view_type = ViewType.INSPECT
            else:
                self.app.should_quit = True

        with patch.object(self.app.viewer, "display_inspect_view") as inspect, patch.object(
            self.app.viewer, "display_items"
        ) as display, patch.object(
            self.app, "prompt_calendar_action", side_effect=navigate_without_selection
        ):
            self.app.main()

        inspect.assert_called_once()
        self.assertEqual(display.call_count, 2)

    def test_main_loop_renders_existing_inspected_item(self):
        selected = self.app.item_list[0]

        def navigate_to_inspect():
            self.app.selected_item = selected
            self.app.view_type = ViewType.INSPECT

        with patch.object(self.app.viewer, "display_inspect_view") as inspect, patch.object(
            self.app, "prompt_calendar_action", side_effect=navigate_to_inspect
        ) as calendar_action, patch.object(
            self.app, "prompt_inspect_action", side_effect=lambda: setattr(self.app, "should_quit", True)
        ):
            self.app.main()

        inspect.assert_called_once()
        calendar_action.assert_called_once()


if __name__ == "__main__":
    unittest.main()