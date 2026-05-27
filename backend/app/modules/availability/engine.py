from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo


class AvailabilityEngine:
    """Calcula slots disponibles dado un conjunto de reglas y reservas existentes."""

    def __init__(self, timezone_str: str, duration_min: int):
        self.tz = ZoneInfo(timezone_str)
        self.duration = timedelta(minutes=duration_min)

    def compute_slots(
        self,
        target_date: date,
        rules: list,
        existing_bookings: list,
        exceptions: list,
    ) -> list[datetime]:
        # 1. Verificar excepciones de día completo
        for exc in exceptions:
            if exc.exception_date == target_date and exc.is_full_day:
                return []

        # 2. Encontrar regla para el día de la semana (0=Lunes via .weekday())
        day_of_week = target_date.weekday()
        applicable_rules = [r for r in rules if r.day_of_week == day_of_week]
        if not applicable_rules:
            return []

        # 3. Generar todos los slots posibles
        all_slots = []
        for rule in applicable_rules:
            start_local = datetime(
                target_date.year, target_date.month, target_date.day,
                rule.start_time.hour, rule.start_time.minute,
                tzinfo=self.tz,
            )
            end_local = datetime(
                target_date.year, target_date.month, target_date.day,
                rule.end_time.hour, rule.end_time.minute,
                tzinfo=self.tz,
            )
            current = start_local
            while current + self.duration <= end_local:
                all_slots.append(current.astimezone(timezone.utc))
                current += self.duration

        # 4. Eliminar slots que se superponen con reservas existentes
        available = []
        for slot_start in all_slots:
            slot_end = slot_start + self.duration
            conflict = any(
                not (slot_end <= b.starts_at or slot_start >= b.ends_at)
                for b in existing_bookings
            )
            if not conflict:
                available.append(slot_start)

        return available
