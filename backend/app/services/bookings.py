from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Booking, Event, utc_now


class Rejected(Exception):
    pass


def book(db: Session, user_id: int, event_id: int, tickets: int) -> Booking:
    # Check and reduce in one statement, so two requests cannot oversell.
    price = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.starts_at > utc_now(),
            Event.seats >= tickets,
        )
        .values(seats=Event.seats - tickets)
        .returning(Event.price)
    ).scalar_one_or_none()
    if price is None:
        raise Rejected("Not enough seats, or the event has already started")
    booking = Booking(
        user_id=user_id, event_id=event_id, tickets=tickets, total_price=price * tickets
    )
    db.add(booking)
    db.commit()
    return booking


def cancel(db: Session, booking: Booking) -> Booking:
    if booking.event.starts_at <= utc_now():
        raise Rejected("The event has already started")
    changed = db.execute(
        update(Booking)
        .where(Booking.id == booking.id, Booking.status == "confirmed")
        .values(status="cancelled")
    )
    if changed.rowcount == 0:
        raise Rejected("Booking is already cancelled")
    add_seats(db, booking.event_id, booking.tickets)
    return booking


def add_seats(db: Session, event_id: int, seats: int) -> None:
    db.execute(
        update(Event).where(Event.id == event_id).values(seats=Event.seats + seats)
    )
    db.commit()


def for_user(db: Session, user_id: int) -> list[Booking]:
    query = select(Booking).where(Booking.user_id == user_id).order_by(Booking.id.desc())
    return list(db.scalars(query))


def event_has_bookings(db: Session, event_id: int) -> bool:
    query = select(Booking.id).where(Booking.event_id == event_id).limit(1)
    return db.scalar(query) is not None
