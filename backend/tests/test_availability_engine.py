from datetime import date, time, datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from app.modules.availability.engine import AvailabilityEngine


def make_rule(day_of_week: int, start: str, end: str):
    class FakeRule:
        pass
    r = FakeRule()
    r.day_of_week = day_of_week
    r.start_time = time.fromisoformat(start)
    r.end_time = time.fromisoformat(end)
    return r


def make_booking(starts_at: datetime, ends_at: datetime):
    class FakeBooking:
        pass
    b = FakeBooking()
    b.starts_at = starts_at
    b.ends_at = ends_at
    return b


def test_generates_slots_from_rule():
    # Lunes 2026-06-01, de 9 a 11, servicio de 60 min → 2 slots
    tz = ZoneInfo("America/Bogota")
    target_date = date(2026, 6, 1)  # Lunes
    rules = [make_rule(0, "09:00", "11:00")]
    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=60)
    slots = engine.compute_slots(target_date, rules, existing_bookings=[], exceptions=[])
    assert len(slots) == 2
    assert slots[0].astimezone(tz).hour == 9
    assert slots[1].astimezone(tz).hour == 10


def test_existing_booking_removes_slot():
    tz = ZoneInfo("America/Bogota")
    target_date = date(2026, 6, 1)  # Lunes
    rules = [make_rule(0, "09:00", "11:00")]

    # 9am Bogotá = 14:00 UTC (UTC-5)
    booked_start = datetime(2026, 6, 1, 14, 0, tzinfo=timezone.utc)
    booked_end = datetime(2026, 6, 1, 15, 0, tzinfo=timezone.utc)
    bookings = [make_booking(booked_start, booked_end)]

    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=60)
    slots = engine.compute_slots(target_date, rules, existing_bookings=bookings, exceptions=[])
    assert len(slots) == 1


def test_full_day_exception_returns_no_slots():
    target_date = date(2026, 6, 1)
    rules = [make_rule(0, "09:00", "18:00")]

    class FakeException:
        exception_date = target_date
        is_full_day = True
        start_time = None
        end_time = None

    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=30)
    slots = engine.compute_slots(target_date, rules, existing_bookings=[], exceptions=[FakeException()])
    assert slots == []


def test_no_rule_for_day_returns_no_slots():
    target_date = date(2026, 6, 2)  # Martes
    rules = [make_rule(0, "09:00", "18:00")]  # solo Lunes
    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=30)
    slots = engine.compute_slots(target_date, rules, existing_bookings=[], exceptions=[])
    assert slots == []
