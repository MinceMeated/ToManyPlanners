from datetime import datetime
from enum import Enum


class ViewMode(Enum):
    MONTH = "Month"
    WEEK = "Week"
    DAY = "Day"


class Viewer:
    def __init__(self, current_date_range, all_items=None, view_mode=ViewMode.MONTH):
        self.current_date_range = current_date_range
        self.all_items = list(all_items or [])
        self.view_mode = view_mode
        self.current_inspecting_item = None
        self.month_label = None

    def get_displayed_items(self):
        if self.current_date_range is None:
            return []
        visible_items = [
            item
            for item in self.all_items
            if item.get_time_range().overlaps(self.current_date_range)
        ]
        return sorted(
            visible_items,
            key=lambda item: item.get_time_range().get_start_datetime() or datetime.max,
        )

    def display_items(self):
        self._display_banner()
        displayed_items = self.get_displayed_items()
        if not displayed_items:
            print("No items in this time range.")
        for index, item in enumerate(displayed_items, start=1):
            print(f"{index}. {item.get_time_range()}  {item.get_title()} [{item.get_status().value}]")
        return displayed_items

    def display_time_range(self):
        start = self.current_date_range.get_start_datetime()
        end = self.current_date_range.get_end_datetime() or start
        if start is None:
            return "Unscheduled"
        start_text = f"{start.month}/{start.day}/{start.year}"
        end_text = f"{end.month}/{end.day}/{end.year}"
        if start.date() == end.date():
            return start_text
        return f"{start_text} - {end_text}"

    def _display_banner(self):
        print("-----------------------------------ToManyPlanners----------------------------------")
        month = self.month_label or self.current_date_range.month()
        print(f"MONTH: {month}")
        print(f"VIEW MODE: {self.view_mode.value}")
        print(f"TIME RANGE: {self.display_time_range()}")

    def display_inspect_view(self):
        item = self.current_inspecting_item
        if item is None:
            print("No item is selected for inspection.")
            return
        print("-----------------------------------ToManyPlanners----------------------------------")
        print(f"TITLE: {item.get_title()}")
        print(f"CLASS: {item.__class__.__name__}")
        print(f"CREATION DATE: {item.get_creation_date().strftime('%m/%d/%Y %H:%M')}")
        print(f"STATUS: {item.get_status().value}")
        print(f"TIME RANGE: {item.get_time_range()}")
        priority = item.get_priority()
        print(f"PRIORITY: {priority.value if priority is not None else 'None'}")
        print("DESCRIPTION:")
        print(f'"{item.get_description()}"')