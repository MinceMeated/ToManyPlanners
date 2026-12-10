from datetime import date, datetime, time, timedelta
from enum import Enum
from uuid import uuid4

from event import Event
from goal import Goal
from item import Priority, Status
from project import Project
from time_range import TimeRange
from viewer import ViewMode, Viewer


class ViewType(Enum):
    CALENDAR = "Calendar"
    INSPECT = "Inspect"


class Main:
    DECEMBER_START = date(2026, 12, 1)
    DECEMBER_END = date(2026, 12, 31)
    CALENDAR_START = date(2026, 11, 29)
    CALENDAR_END = date(2027, 1, 2)
    WEEK_RANGES = (
        (date(2026, 11, 29), date(2026, 12, 5)),
        (date(2026, 12, 6), date(2026, 12, 12)),
        (date(2026, 12, 13), date(2026, 12, 19)),
        (date(2026, 12, 20), date(2026, 12, 26)),
        (date(2026, 12, 27), date(2027, 1, 2)),
    )

    def __init__(self):
        self.item_list = self._make_demo_items()
        self.view_mode = ViewMode.MONTH
        self.current_date_range = self._date_range(self.CALENDAR_START, self.CALENDAR_END)
        self.viewer = Viewer(
            current_date_range=self.current_date_range,
            all_items=self.item_list,
            view_mode=self.view_mode,
        )
        self.viewer.month_label = "December"
        self.selected_item = None
        self.view_type = ViewType.CALENDAR
        self.should_quit = False
        self._day_selection_bounds = (self.DECEMBER_START, self.DECEMBER_END)

    @staticmethod
    def _date_range(start_date, end_date=None):
        start = datetime.combine(start_date, time.min)
        end = datetime.combine(end_date, time.max) if end_date else None
        return TimeRange(start, end)

    @staticmethod
    def _make_demo_items():
        creation_date = datetime(2026, 11, 1, 9)
        groceries = Event(
            title="Get Groceries",
            id="demo-event-groceries",
            creation_date=creation_date,
            time_range=TimeRange(datetime(2026, 12, 4)),
            description="Pick up groceries for the week.",
        )
        final_project = Project(
            title="Study for CS 333 Final Exam",
            id="demo-project-cs333-final",
            creation_date=creation_date,
            time_range=TimeRange(datetime(2026, 12, 4), datetime(2026, 12, 13, 23, 59)),
            priority=Priority.HIGH,
            description="Review course material and practice problems.",
        )
        goal = Goal(
            title="Complete final project presentation",
            id="demo-goal-presentation",
            creation_date=creation_date,
            time_range=TimeRange(datetime(2026, 12, 18)),
        )
        return [groceries, final_project, goal]

    #def sync_viewer(self):
        #self.viewer.all_items = self.item_list
        #self.viewer.current_date_range = self.current_date_range
        #self.viewer.view_mode = self.view_mode
        #self.viewer.current_inspecting_item = self.selected_item
        #self.viewer.month_label = "December"

    def change_view(self):
        print("Change view mode: 1. Month  2. Week  3. Day")
        selection = self._prompt_choice("Select view mode: ", 1, 3)
        previous_mode = self.view_mode
        previous_range = self.current_date_range

        if selection == 1:
            self.view_mode = ViewMode.MONTH
            self.current_date_range = self._date_range(self.CALENDAR_START, self.CALENDAR_END)
            self._day_selection_bounds = (self.DECEMBER_START, self.DECEMBER_END)
        elif selection == 2:
            self.view_mode = ViewMode.WEEK
            self._choose_week()
            self._day_selection_bounds = (
                self.current_date_range.get_start_datetime().date(),
                self.current_date_range.get_end_datetime().date(),
            )
        else:
            if previous_mode is ViewMode.WEEK:
                bounds = (
                    previous_range.get_start_datetime().date(),
                    previous_range.get_end_datetime().date(),
                )
            else:
                bounds = self._day_selection_bounds
            self.view_mode = ViewMode.DAY
            self._choose_day(*bounds)

        self.sync_viewer()

    def _choose_week(self):
        print("Select week:")
        for index, (start, end) in enumerate(self.WEEK_RANGES, start=1):
            print(f"{index}. {start.strftime('%b %-d')} - {end.strftime('%b %-d')}")
        selection = self._prompt_choice("Select week: ", 1, len(self.WEEK_RANGES))
        start, end = self.WEEK_RANGES[selection - 1]
        self.current_date_range = self._date_range(start, end)

    def _choose_day(self, first_day, last_day):
        while True:
            raw_value = input(
                f"Enter a date from {first_day.isoformat()} through {last_day.isoformat()}: "
            ).strip()
            try:
                selected = self._parse_date(raw_value)
            except ValueError:
                print("Enter a valid date in YYYY-MM-DD or M/D/YYYY format.")
                continue
            if not first_day <= selected <= last_day:
                print("That date is outside the currently selected range.")
                continue
            self.current_date_range = self._date_range(selected, selected)
            return

    @staticmethod
    def _parse_date(value):
        for pattern in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
            try:
                return datetime.strptime(value, pattern).date()
            except ValueError:
                pass
        raise ValueError("Invalid date.")

    @staticmethod
    def _parse_time(value):
        for pattern in ("%H:%M", "%I:%M %p", "%I %p"):
            try:
                return datetime.strptime(value, pattern).time()
            except ValueError:
                pass
        raise ValueError("Invalid time.")

    @staticmethod
    def _prompt_choice(prompt, minimum, maximum):
        while True:
            raw_value = input(prompt).strip()
            try:
                value = int(raw_value)
            except ValueError:
                value = None
            if value is not None and minimum <= value <= maximum:
                return value
            print(f"Enter a number from {minimum} to {maximum}.")

    def create_goal(self):
        title = self._prompt_title()
        start = self._prompt_date("Start date (YYYY-MM-DD): ")
        goal = Goal(
            title=title,
            id=self._new_id(),
            creation_date=datetime.now(),
            time_range=TimeRange(start),
        )
        self._prompt_optional_fields(goal)
        self.item_list.append(goal)
        self.sync_viewer()
        return goal

    def create_event(self):
        title = self._prompt_title()
        start = self._prompt_datetime("Start date/time (YYYY-MM-DD HH:MM): ")
        event = Event(
            title=title,
            id=self._new_id(),
            creation_date=datetime.now(),
            time_range=TimeRange(start),
        )
        self._prompt_optional_fields(event)
        self.item_list.append(event)
        self.sync_viewer()
        return event

    def create_project(self):
        title = self._prompt_title()
        start = self._prompt_datetime("Start date/time (YYYY-MM-DD HH:MM): ")
        end = self._prompt_datetime("End date/time (YYYY-MM-DD HH:MM): ", minimum=start)
        project = Project(
            title=title,
            id=self._new_id(),
            creation_date=datetime.now(),
            time_range=TimeRange(start, end),
        )
        self._prompt_optional_fields(project)
        self.item_list.append(project)
        self.sync_viewer()
        return project

    def _new_id(self):
        existing_ids = {item.get_id() for item in self.item_list}
        item_id = str(uuid4())
        while item_id in existing_ids:
            item_id = str(uuid4())
        return item_id

    @staticmethod
    def _prompt_title():
        while True:
            title = input("Title: ").strip()
            if title:
                return title
            print("Title cannot be empty.")

    def _prompt_date(self, prompt):
        while True:
            try:
                return datetime.combine(self._parse_date(input(prompt).strip()), time.min)
            except ValueError:
                print("Enter a valid date in YYYY-MM-DD or M/D/YYYY format.")

    def _prompt_datetime(self, prompt, minimum=None):
        while True:
            raw_value = input(prompt).strip()
            try:
                if " " in raw_value:
                    date_text, time_text = raw_value.rsplit(" ", 1)
                    result = datetime.combine(self._parse_date(date_text), self._parse_time(time_text))
                else:
                    result = datetime.combine(self._parse_date(raw_value), time.min)
            except ValueError:
                print("Enter a valid date/time, for example 2026-12-04 09:30.")
                continue
            if minimum is not None and result < minimum:
                print("End date/time cannot be earlier than start date/time.")
                continue
            return result

    @staticmethod
    def _prompt_optional_fields(item):
        status_value = input("Status (1 Not Started, 2 In Progress, 3 Completed; blank to skip): ").strip()
        if status_value:
            while status_value not in {"1", "2", "3"}:
                status_value = input("Enter 1, 2, or 3: ").strip()
            item.change_status((Status.NOT_STARTED, Status.IN_PROGRESS, Status.COMPLETED)[int(status_value) - 1])

        priority_value = input("Priority (1 High, 2 Medium, 3 Low; blank for none): ").strip()
        while priority_value and priority_value not in {"1", "2", "3"}:
            priority_value = input("Enter 1, 2, 3, or blank: ").strip()
        if priority_value:
            item.set_priority((Priority.HIGH, Priority.MEDIUM, Priority.LOW)[int(priority_value) - 1])

        description = input("Description (blank for none): ")
        item.set_description(description)

    def inspect_item(self):
        self.sync_viewer()
        displayed = self.viewer.get_displayed_items()
        if not displayed:
            print("There are no displayed items to inspect.")
            return
        index = self._prompt_choice("Item number to inspect: ", 1, len(displayed))
        self.selected_item = displayed[index - 1]
        self.view_type = ViewType.INSPECT
        self.sync_viewer()

    def delete_item(self):
        self.sync_viewer()
        displayed = self.viewer.get_displayed_items()
        if not displayed:
            print("There are no displayed items to remove.")
            return
        index = self._prompt_choice("Item number to remove: ", 1, len(displayed))
        item = displayed[index - 1]
        self.item_list.remove(item)
        if item is self.selected_item:
            self.selected_item = None
            self.view_type = ViewType.CALENDAR
        self.sync_viewer()

    def delete_selected_item(self):
        item = self.selected_item
        if item is None:
            print("No item is selected for removal.")
            self.view_type = ViewType.CALENDAR
            self.sync_viewer()
            return
        if not self._prompt_confirmation(f'Delete "{item.get_title()}"? (y/n): '):
            return

        if item in self.item_list:
            self.item_list.remove(item)
        self.selected_item = None
        self.view_type = ViewType.CALENDAR
        self.view_mode = ViewMode.MONTH
        self.current_date_range = self._date_range(self.CALENDAR_START, self.CALENDAR_END)
        self._day_selection_bounds = (self.DECEMBER_START, self.DECEMBER_END)
        self.sync_viewer()

    @staticmethod
    def _prompt_confirmation(prompt):
        while True:
            answer = input(prompt).strip().lower()
            if answer in {"y", "yes"}:
                return True
            if answer in {"n", "no"}:
                return False
            print("Please answer yes or no.")

    def edit_item(self):
        item = self.selected_item
        if item is None:
            print("No item is selected for editing.")
            return
        print("Edit item: 1. Title  2. Status  3. Priority  4. Description  5. Start Date  6. End Date")
        selection = self._prompt_choice("Select field to edit: ", 1, 6)
        try:
            if selection == 1:
                item.change_title(self._prompt_title())
            elif selection == 2:
                status_index = self._prompt_choice("Status (1 Not Started, 2 In Progress, 3 Completed): ", 1, 3)
                item.change_status((Status.NOT_STARTED, Status.IN_PROGRESS, Status.COMPLETED)[status_index - 1])
            elif selection == 3:
                priority_index = self._prompt_choice("Priority (1 High, 2 Medium, 3 Low): ", 1, 3)
                item.set_priority((Priority.HIGH, Priority.MEDIUM, Priority.LOW)[priority_index - 1])
            elif selection == 4:
                item.set_description(input("Description: "))
            elif selection == 5:
                self._edit_item_date(item, is_start=True)
            else:
                self._edit_item_date(item, is_start=False)
        except ValueError as error:
            print(error)
        self.sync_viewer()

    def _edit_item_date(self, item, is_start):
        current_range = item.get_time_range()
        field_name = "start" if is_start else "end"
        start = current_range.get_start_datetime()
        end = current_range.get_end_datetime()
        while True:
            new_date = self._prompt_date(f"New {field_name} date (YYYY-MM-DD): ").date()
            if is_start:
                updated_start = datetime.combine(new_date, start.time())
                if end is not None and updated_start > end:
                    print("Start date/time cannot be later than end date/time.")
                    continue
                item.change_start_date(new_date)
                return

            updated_end = datetime.combine(new_date, end.time() if end is not None else start.time())
            if updated_end < start:
                print("End date/time cannot be earlier than start date/time.")
                continue
            if end is None:
                item.add_end_date_time(updated_end)
            else:
                item.change_end_date(new_date)
            return

    def prompt_calendar_action(self):
        print("What do you want to do?")
        print("1. Change View Mode\n2. Add Item\n3. Inspect Item\n4. Remove Item\n5. Exit")
        selection = self._prompt_choice("Choose an action: ", 1, 5)
        if selection == 1:
            self.change_view()
        elif selection == 2:
            self._choose_item_type_and_create()
        elif selection == 3:
            self.inspect_item()
        elif selection == 4:
            self.delete_item()
        else:
            self.should_quit = True

    def prompt_inspect_action(self):
        print("What do you want to do?")
        print("1. Change View Mode\n2. Remove Item\n3. Edit Item\n4. Exit")
        selection = self._prompt_choice("Choose an action: ", 1, 4)
        if selection == 1:
            self.change_view()
            self.view_type = ViewType.CALENDAR
        elif selection == 2:
            self.delete_selected_item()
        elif selection == 3:
            self.edit_item()
        else:
            self.should_quit = True

    def _choose_item_type_and_create(self):
        print("Add item: 1. Goal  2. Event  3. Project")
        selection = self._prompt_choice("Select item type: ", 1, 3)
        if selection == 1:
            self.create_goal()
        elif selection == 2:
            self.create_event()
        else:
            self.create_project()

    def main(self):
        self.view_type = ViewType.CALENDAR
        self.should_quit = False
        while not self.should_quit:
            self.sync_viewer()
            if self.view_type is ViewType.CALENDAR:
                self.viewer.display_items()
                self.prompt_calendar_action()
            else:
                if self.viewer.current_inspecting_item is None:
                    self.viewer.display_inspect_view()
                    self.view_type = ViewType.CALENDAR
                    continue
                self.viewer.display_inspect_view()
                self.prompt_inspect_action()


def main():
    Main().main()


if __name__ == "__main__":
    main()