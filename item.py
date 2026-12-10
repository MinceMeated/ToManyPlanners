from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum

from time_range import TimeRange


class Status(Enum):
    NOT_STARTED = "Not Started"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"


class Priority(Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class Item(ABC):
    def __init__(
        self,
        title,
        id,
        creation_date,
        time_range,
        status=Status.NOT_STARTED,
        priority=None,
        description="",
    ):
        self.change_title(title)
        if not isinstance(id, str) or not id.strip():
            raise ValueError("ID cannot be empty.")
        if not isinstance(creation_date, datetime):
            raise TypeError("creation_date must be a datetime.")
        if not isinstance(time_range, TimeRange):
            raise TypeError("time_range must be a TimeRange.")
        if not time_range.verify_start_less_than_end():
            raise ValueError("End date/time cannot be earlier than start date/time.")
        self._validate_time_range(time_range)
        self.id = id
        self.creation_date = creation_date
        self.time_range = time_range
        self.change_status(status)
        self.set_priority(priority)
        self.set_description(description)

    def get_title(self):
        return self.title

    def set_title(self, title):
        self.change_title(title)

    def change_title(self, title):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title cannot be empty.")
        self.title = title.strip()

    def get_id(self):
        return self.id

    def set_id(self, item_id):
        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError("ID cannot be empty.")
        self.id = item_id

    def get_creation_date(self):
        return self.creation_date

    def set_creation_date(self, creation_date):
        if not isinstance(creation_date, datetime):
            raise TypeError("creation_date must be a datetime.")
        self.creation_date = creation_date

    def get_status(self):
        return self.status

    def set_status(self, status):
        self.change_status(status)

    def change_status(self, status):
        if isinstance(status, str):
            try:
                status = Status[status.strip().upper().replace(" ", "_")]
            except KeyError as error:
                raise ValueError("Invalid status.") from error
        if not isinstance(status, Status):
            raise ValueError("status must be a Status value.")
        self.status = status

    def get_priority(self):
        return self.priority

    def set_priority(self, priority):
        if isinstance(priority, str):
            if not priority.strip():
                priority = None
            else:
                try:
                    priority = Priority[priority.strip().upper()]
                except KeyError as error:
                    raise ValueError("Invalid priority.") from error
        if priority is not None and not isinstance(priority, Priority):
            raise ValueError("priority must be a Priority value or None.")
        self.priority = priority

    def get_description(self):
        return self.description

    def set_description(self, description):
        if not isinstance(description, str):
            raise TypeError("description must be a string.")
        self.description = description

    def get_time_range(self):
        return self.time_range

    def set_time_range(self, time_range):
        if not isinstance(time_range, TimeRange):
            raise TypeError("time_range must be a TimeRange.")
        if not time_range.verify_start_less_than_end():
            raise ValueError("End date/time cannot be earlier than start date/time.")
        self._validate_time_range(time_range)
        self.time_range = time_range

    @abstractmethod
    def _validate_time_range(self, time_range):
        raise NotImplementedError

    def change_start_time(self, new_time):
        updated = self._copy_time_range()
        updated.change_start_time(new_time)
        self.set_time_range(updated)

    def change_start_date(self, new_date):
        updated = self._copy_time_range()
        updated.change_start_date(new_date)
        self.set_time_range(updated)

    def add_start_date_time(self, new_datetime):
        updated = self._copy_time_range()
        old_start = updated.start_datetime
        updated.add_start_date_time(new_datetime)
        if old_start is not None and updated.end_datetime is not None and updated.end_datetime < updated.start_datetime:
            updated.end_datetime += updated.start_datetime - old_start
        self.set_time_range(updated)

    def change_end_time(self, new_time):
        updated = self._copy_time_range()
        updated.change_end_time(new_time)
        self.set_time_range(updated)

    def change_end_date(self, new_date):
        updated = self._copy_time_range()
        updated.change_end_date(new_date)
        self.set_time_range(updated)

    def add_end_date_time(self, new_datetime):
        updated = self._copy_time_range()
        updated.add_end_date_time(new_datetime)
        self.set_time_range(updated)

    def remove_end_date_time(self):
        updated = self._copy_time_range()
        updated.remove_end_date_time()
        self.set_time_range(updated)

    def _copy_time_range(self):
        return TimeRange(
            self.time_range.start_datetime,
            self.time_range.end_datetime,
            self.time_range.all_day_flag,
        )

    def __str__(self):
        return f"{self.title} ({self.time_range})"