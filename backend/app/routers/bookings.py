from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.booking_schemas import BookingIn, BookingOut, SeatsIn
from app.database import get_db
from app.event_schemas import EventOut
from app.models import Booking, Event, User
from app.security_deps import admin_user, current_user
from app.services import bookings

router = APIRouter(prefix="/api", tags=["bookings"])


def find_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, "Event not found")
    return event


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book(
    event_id: int,
    body: BookingIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    find_event(db, event_id)
    try:
        return bookings.book(db, user.id, event_id, body.tickets)
    except bookings.Rejected as error:
        raise HTTPException(409, str(error))


@router.post(
    "/events/{event_id}/add-seats",
    response_model=EventOut,
    dependencies=[Depends(admin_user)],
)
def add_seats(event_id: int, body: SeatsIn, db: Session = Depends(get_db)):
    event = find_event(db, event_id)
    bookings.add_seats(db, event_id, body.seats)
    return event


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return bookings.for_user(db, user.id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(
    booking_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(404, "Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(403, "This is not your booking")
    try:
        return bookings.cancel(db, booking)
    except bookings.Rejected as error:
        raise HTTPException(409, str(error))
