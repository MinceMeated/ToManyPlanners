from item import Item


class Event(Item):
    def _validate_time_range(self, time_range):
        if time_range.start_datetime is None:
            raise ValueError("An event must have a start date/time.")