from datetime import datetime, timezone
import logging

logger = logging.getLogger("autonomous_platform.utils.datetime")

class DatetimeHelper:
    @staticmethod
    def now_utc() -> datetime:
        """Fetch the current timestamp fully wrapped in timezone-aware UTC."""
        return datetime.now(timezone.utc)

    @staticmethod
    def to_iso(dt: datetime) -> str:
        """Convert a datetime object into a clean ISO-8601 string representation."""
        if not dt:
            return ""
        return dt.isoformat()

    @staticmethod
    def from_iso(iso_str: str) -> datetime:
        """Parse a datetime object from an ISO-8601 formatted string."""
        if not iso_str:
            return DatetimeHelper.now_utc()
        return datetime.fromisoformat(iso_str)

# Global class reference
datetime_helper = DatetimeHelper()
