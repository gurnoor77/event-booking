from datetime import datetime, time

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.event_schemas import EventFilters, EventIn
from app.models import Event, utc_now


class DuplicateCode(Exception):
    pass


def upcoming(db: Session, filters: EventFilters) -> list[Event]:
    query = select(Event).where(Event.starts_at > utc_now()).order_by(Event.starts_at)
    if filters.name:
        query = query.where(Event.name.icontains(filters.name, autoescape=True))
    if filters.venue:
        query = query.where(Event.venue.icontains(filters.venue, autoescape=True))
    if filters.category:
        query = query.where(Event.category == filters.category)
    if filters.date_from:
        query = query.where(Event.starts_at >= datetime.combine(filters.date_from, time.min))
    if filters.date_to:
        query = query.where(Event.starts_at <= datetime.combine(filters.date_to, time.max))
    if filters.min_price is not None:
        query = query.where(Event.price >= filters.min_price)
    if filters.max_price is not None:
        query = query.where(Event.price <= filters.max_price)
    return list(db.scalars(query))


def save(db: Session, event: Event, data: EventIn) -> Event:
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    db.add(event)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise DuplicateCode from error
    return event
