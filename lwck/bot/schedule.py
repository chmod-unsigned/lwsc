import datetime

DAYS_OF_WEEK = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

class ModeSchedule:
    def __init__(self, enabled: bool = True, days: list[str] = None, start_time: str = "00:00", end_time: str = ""):
        self.enabled = enabled
        self.days = [d.lower() for d in (days if days is not None else DAYS_OF_WEEK)]
        self.start_time_str = start_time or "00:00"
        self.end_time_str = end_time or ""

    @classmethod
    def from_dict(cls, data: dict) -> "ModeSchedule":
        if not data:
            return cls()
        return cls(
            enabled=data.get("enabled", True),
            days=data.get("days", DAYS_OF_WEEK),
            start_time=data.get("start_time", "00:00"),
            end_time=data.get("end_time", "")
        )

    def to_dict(self) -> dict:
        res = {
            "enabled": self.enabled,
            "days": self.days,
            "start_time": self.start_time_str,
        }
        if self.end_time_str:
            res["end_time"] = self.end_time_str
        return res

    def is_active_at(self, dt: datetime.datetime = None) -> bool:
        if not self.enabled:
            return False
        
        if dt is None:
            dt = datetime.datetime.now()

        # Check day of week
        weekday_name = DAYS_OF_WEEK[dt.weekday()]
        if weekday_name not in self.days:
            return False

        # Parse start time
        try:
            sh, sm = map(int, self.start_time_str.split(":"))
            start_time = datetime.time(sh, sm)
            curr_time = dt.time()
        except ValueError:
            return False

        # If end_time is not set, active if current time is after start_time
        if not self.end_time_str:
            return curr_time >= start_time

        # Parse end time
        try:
            eh, em = map(int, self.end_time_str.split(":"))
            end_time = datetime.time(eh, em)
            
            if start_time <= end_time:
                return start_time <= curr_time <= end_time
            else:
                # Overnight window (e.g. 22:00 to 04:00)
                return curr_time >= start_time or curr_time <= end_time
        except ValueError:
            return curr_time >= start_time
