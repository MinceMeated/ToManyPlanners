from item import Item


class Goal(Item):
    def _validate_time_range(self, time_range):
        if time_range.start_datetime is None:
            raise ValueError("A goal must have a start date/time.")