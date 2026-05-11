import datetime
from pytz import timezone  # type: ignore
from core.conf import settings


def now():
    return datetime.datetime.now(tz=timezone(settings.TIMEZONE))
