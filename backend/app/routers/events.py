from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.event_schemas import EventFilters, EventIn, EventOut
from app.models import Event
from app.security_deps import admin_user, current_user
from app.services import bookings, events

router = APIRouter(
    prefix="/api/events", tags=["events"], dependencies=[Depends(current_user)]
)
admin_only = [Depends(admin_user)]


def find(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, "Event not found")
    return event


def save(db: Session, event: Event, body: EventIn) -> Event:
    try:
        return events.save(db, event, body)
    except events.DuplicateCode:
        raise HTTPException(409, "Event code already exists")


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return events.upcoming(db, EventFilters())


@router.get("/search", response_model=list[EventOut])
def search(filters: EventFilters = Depends(), db: Session = Depends(get_db)):
    return events.upcoming(db, filters)


@router.post("", response_model=EventOut, status_code=201, dependencies=admin_only)
def create(body: EventIn, db: Session = Depends(get_db)):
    return save(db, Event(), body)


@router.put("/{event_id}", response_model=EventOut, dependencies=admin_only)
def update(event_id: int, body: EventIn, db: Session = Depends(get_db)):
    return save(db, find(db, event_id), body)


@router.delete("/{event_id}", status_code=204, dependencies=admin_only)
def delete(event_id: int, db: Session = Depends(get_db)):
    event = find(db, event_id)
    if bookings.event_has_bookings(db, event_id):
        raise HTTPException(409, "An event with bookings cannot be deleted")
    db.delete(event)
    db.commit()
