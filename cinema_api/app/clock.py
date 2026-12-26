from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings

LOCAL_TZ = ZoneInfo(settings.timezone)


def now_local() -> datetime:
    # the db stores cinema time without a timezone, server clock may be utc
    return datetime.now(LOCAL_TZ).replace(tzinfo=None)


def to_local(value: datetime) -> datetime:
    # "19:00Z" or "19:00+03:00" -> cinema time, plain "19:00" stays as is
    if value.tzinfo is None:
        return value
    return value.astimezone(LOCAL_TZ).replace(tzinfo=None)
