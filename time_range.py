from calendar import month_name
from datetime import date, datetime, time, timedelta


class TimeRange:
    def __init__(self, start_datetime=None, end_datetime=None, all_day_flag=False):
        self.start_datetime = self._coerce_datetime(start_datetime)
        self.end_datetime = self._coerce_datetime(end_datetime)
        self.all_day_flag = bool(all_day_flag)
        if self.all_day_flag:
            self.end_datetime = self.start_datetime
        if not self.verify_start_less_than_end():
            raise ValueError("End date/time cannot be earlier than start date/time.")

    @staticmethod
    def _coerce_datetime(value):
        if value is None or isinstance(value, datetime):
            return value
        if isinstance(value, date):
            return datetime.combine(value, time.min)
        raise TypeError("Date/time values must be datetime, date, or None.")

    def get_all_day_flag(self):
        return self.all_day_flag

    def set_all_day_flag(self, value):
        self.all_day_flag = bool(value)
        if self.all_day_flag:
            self.end_datetime = self.start_datetime

    def set_all_day_flag_true(self):
        self.set_all_day_flag(True)

    def set_all_day_flag_false(self):
        self.set_all_day_flag(False)

    def get_start_datetime(self):
        return self.start_datetime

    def set_start_datetime(self, value):
        self.start_datetime = self._coerce_datetime(value)
        if self.all_day_flag:
            self.end_datetime = self.start_datetime

    def get_end_datetime(self):
        return self.end_datetime

    def set_end_datetime(self, value):
        self.end_datetime = self._coerce_datetime(value)
        if self.all_day_flag:
            self.end_datetime = self.start_datetime

    def change_start_time(self, new_time):
        self.start_datetime = self._replace_time(self.start_datetime, new_time)
        if self.all_day_flag:
            self.end_datetime = self.start_datetime

    def change_start_date(self, new_date):
        self.start_datetime = self._replace_date(self.start_datetime, new_date)
        if self.all_day_flag:
            self.end_datetime = self.start_datetime

    def add_start_date_time(self, new_datetime):
        self.set_start_datetime(new_datetime)

    def change_end_time(self, new_time):
        if self.end_datetime is None:
            raise ValueError("Cannot change the time of a missing end date.")
        if not self.all_day_flag:
            self.end_datetime = self._replace_time(self.end_datetime, new_time)

    def change_end_date(self, new_date):
        if self.end_datetime is None:
            raise ValueError("Cannot change the date of a missing end date.")
        if not self.all_day_flag:
            self.end_datetime = self._replace_date(self.end_datetime, new_date)

    def add_end_date_time(self, new_datetime):
        self.set_end_datetime(new_datetime)

    def remove_end_date_time(self):
        self.end_datetime = None

    def verify_start_less_than_end(self):
        return (
            self.start_datetime is None
            or self.end_datetime is None
            or self.end_datetime >= self.start_datetime
        )

    def overlaps(self, other):
        if not isinstance(other, TimeRange):
            raise TypeError("other must be a TimeRange.")
        if self.start_datetime is None or other.start_datetime is None:
            return False
        self_end = self.end_datetime or self.start_datetime
        other_end = other.end_datetime or other.start_datetime
        return self.start_datetime <= other_end and other.start_datetime <= self_end

    def month(self):
        months = self._represented_months()
        if not months:
            return "Unknown"
        return " - ".join(
            f"{month_name[month]} {year}" for year, month in months
        )

    def year(self):
        if self.start_datetime is None:
            return "Unknown"
        end = self.end_datetime or self.start_datetime
        years = range(self.start_datetime.year, end.year + 1)
        return " - ".join(str(year) for year in years)

    def _represented_months(self):
        if self.start_datetime is None:
            return []
        end = self.end_datetime or self.start_datetime
        result = []
        current_year = self.start_datetime.year
        current_month = self.start_datetime.month
        while (current_year, current_month) <= (end.year, end.month):
            result.append((current_year, current_month))
            if current_month == 12:
                current_year += 1
                current_month = 1
            else:
                current_month += 1
        return result

    @staticmethod
    def _replace_time(current, new_time):
        if current is None:
            raise ValueError("Cannot change the time of a missing date.")
        if isinstance(new_time, datetime):
            new_time = new_time.time()
        if not isinstance(new_time, time):
            raise TypeError("new_time must be a datetime.time value.")
        return datetime.combine(current.date(), new_time)

    @classmethod
    def _replace_date(cls, current, new_date):
        if current is None:
            raise ValueError("Cannot change the date of a missing date.")
        new_date = cls._coerce_datetime(new_date)
        return datetime.combine(new_date.date(), current.time())

    def __str__(self):
        if self.start_datetime is None:
            return "Unscheduled"
        start = self._format_datetime(self.start_datetime)
        if self.end_datetime is None or self.end_datetime == self.start_datetime:
            return start
        end = self._format_datetime(self.end_datetime)
        return f"{start} - {end}"

    @staticmethod
    def _format_datetime(value):
        if value.time() in (time.min, time(23, 59)):
            return value.strftime("%m/%d/%Y")
        return value.strftime("%m/%d/%Y %H:%M")