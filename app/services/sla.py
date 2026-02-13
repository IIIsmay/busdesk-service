from datetime import datetime, timedelta, timezone

from app.models.ticket import TicketPriority


PRIORITY_HOURS: dict[TicketPriority, int] = {
    TicketPriority.RED: 3,
    TicketPriority.YELLOW: 12,
    TicketPriority.GREEN: 72,
    TicketPriority.WHITE: 168,
}


def calc_sla_deadline(priority: TicketPriority, now: datetime | None = None) -> datetime:
    """
    Рассчитывает SLA-дедлайн по приоритету заявки.

    Правила:
        RED    -> 3 часа
        YELLOW -> 12 часов
        GREEN  -> 72 часа
        WHITE  -> 168 часов

    Аргументы:
        priority: Приоритет заявки.
        now: Текущее время (для тестов). Если None — берётся текущее UTC-время.

    Возвращает:
        datetime: Дедлайн в UTC (timezone-aware).
    """
    if now is None:
        now = datetime.now(timezone.utc)

    hours = PRIORITY_HOURS[priority]
    return now + timedelta(hours=hours)
