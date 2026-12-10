from item import Item


class Project(Item):
    def _validate_time_range(self, time_range):
        if time_range.start_datetime is None or time_range.end_datetime is None:
            raise ValueError("A project must have both a start and end date/time.")
        if time_range.end_datetime < time_range.start_datetime:
            raise ValueError("End date/time cannot be earlier than start date/time.")