import os
import time
from datetime import date, datetime, time as dt_time, timedelta
from zoneinfo import ZoneInfo

# NSE cash / index session window (IST), Monday–Friday only
MARKET_TIMEZONE = ZoneInfo(
    os.environ.get("MARKET_TIMEZONE", "Asia/Kolkata")
)
MARKET_OPEN_HOUR = int(os.environ.get("MARKET_OPEN_HOUR", "9"))
MARKET_OPEN_MINUTE = int(os.environ.get("MARKET_OPEN_MINUTE", "0"))
MARKET_CLOSE_HOUR = int(os.environ.get("MARKET_CLOSE_HOUR", "16"))
MARKET_CLOSE_MINUTE = int(os.environ.get("MARKET_CLOSE_MINUTE", "0"))

MARKET_OPEN = dt_time(MARKET_OPEN_HOUR, MARKET_OPEN_MINUTE)
MARKET_CLOSE = dt_time(MARKET_CLOSE_HOUR, MARKET_CLOSE_MINUTE)


def now_market() -> datetime:
    return datetime.now(MARKET_TIMEZONE)


def is_weekday(at: datetime) -> bool:
    """Monday=0 … Friday=4 in IST."""
    return at.weekday() < 5


def is_within_session_hours(at: datetime) -> bool:
    current_time = at.time()
    return MARKET_OPEN <= current_time < MARKET_CLOSE


def is_market_open(at: datetime | None = None) -> bool:
    """True on Mon–Fri from 9:00 inclusive until 16:00 exclusive (IST)."""
    current = now_market() if at is None else at.astimezone(MARKET_TIMEZONE)
    return is_weekday(current) and is_within_session_hours(current)


def _datetime_at_open(on_day: date) -> datetime:
    return datetime(
        on_day.year,
        on_day.month,
        on_day.day,
        MARKET_OPEN_HOUR,
        MARKET_OPEN_MINUTE,
        tzinfo=MARKET_TIMEZONE,
    )


def next_market_open(at: datetime | None = None) -> datetime:
    current = now_market() if at is None else at.astimezone(MARKET_TIMEZONE)
    today_open = _datetime_at_open(current.date())

    if is_weekday(current) and current < today_open:
        return today_open

    probe_day = current.date() + timedelta(days=1)
    for _ in range(10):
        if is_weekday(_datetime_at_open(probe_day)):
            return _datetime_at_open(probe_day)
        probe_day += timedelta(days=1)

    raise RuntimeError("Could not find next weekday within 10 days")


def seconds_until_market_open(at: datetime | None = None) -> int:
    if is_market_open(at):
        return 0

    current = now_market() if at is None else at.astimezone(MARKET_TIMEZONE)
    target = next_market_open(current)
    return max(0, int((target - current).total_seconds()))


def format_duration(total_seconds: int) -> str:
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours}h {minutes}m {seconds}s"

    if minutes:
        return f"{minutes}m {seconds}s"

    return f"{seconds}s"


def market_hours_label() -> str:
    open_label = MARKET_OPEN.strftime("%H:%M")
    close_label = MARKET_CLOSE.strftime("%H:%M")
    tz_name = now_market().tzname() or "IST"
    return f"Mon–Fri {open_label}–{close_label} {tz_name}"


def _closed_reason(at: datetime) -> str:
    if not is_weekday(at):
        return "Weekend"
    return "Outside session hours"


def market_status_message() -> str:
    current = now_market()
    clock = current.strftime("%H:%M:%S")

    if is_market_open(current):
        return (
            f"Market open ({market_hours_label()}). "
            f"Current time: {clock}."
        )

    wait_seconds = seconds_until_market_open(current)
    next_open = next_market_open(current).strftime("%a %d %b, %H:%M")
    reason = _closed_reason(current)

    return (
        f"Market closed — {reason} ({market_hours_label()}). "
        f"Current time: {clock}. "
        f"Next session: {next_open} "
        f"(in {format_duration(wait_seconds)})."
    )


def sleep_until_market_open(log_fn=print, poll_seconds: int = 60) -> None:
    """Block until the next Mon–Fri 9:00 AM open (checks every minute)."""
    while not is_market_open():
        wait_seconds = seconds_until_market_open()
        log_fn(
            f"Outside market hours. {market_status_message()} "
            f"Checking again in {min(poll_seconds, wait_seconds)}s."
        )
        time.sleep(min(poll_seconds, max(1, wait_seconds)))
