from datetime import datetime

import pytest
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Event
from helpers import admin_headers, event_body, headers


@pytest.fixture
def setup(client):
    admin, user = admin_headers(), headers()
    event = client.post("/api/events", json=event_body(), headers=admin).json()
    return admin, user, event["id"]


def book(client, event_id, auth, tickets=2):
    return client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=auth
    )


def seats(client, auth):
    return client.get("/api/events", headers=auth).json()[0]["seats"]


def start_event_in_the_past(event_id):
    with Session(engine) as db:
        db.get(Event, event_id).starts_at = datetime(2020, 1, 1)
        db.commit()


def test_booking_reduces_seats_and_stores_total(client, setup):
    _, user, event_id = setup

    response = book(client, event_id, user)

    assert response.status_code == 201
    assert response.json()["total_price"] == 1000
    assert response.json()["status"] == "confirmed"
    assert seats(client, user) == 8


@pytest.mark.parametrize("tickets", [0, -1, 2.5, "2", None, 11])
def test_invalid_ticket_count_changes_nothing(client, setup, tickets):
    _, user, event_id = setup

    assert book(client, event_id, user, tickets).status_code in (409, 422)
    assert seats(client, user) == 10


def test_past_event_cannot_be_booked(client, setup):
    _, user, event_id = setup
    start_event_in_the_past(event_id)

    assert book(client, event_id, user).status_code == 409


def test_my_bookings_shows_only_mine(client, setup):
    _, user, event_id = setup
    book(client, event_id, user)
    other = headers("other@example.com")

    assert len(client.get("/api/bookings/me", headers=user).json()) == 1
    assert client.get("/api/bookings/me", headers=other).json() == []


def test_cancel_returns_seats_only_once(client, setup):
    _, user, event_id = setup
    url = f"/api/bookings/{book(client, event_id, user).json()['id']}/cancel"

    assert client.post(url, headers=user).json()["status"] == "cancelled"
    assert client.post(url, headers=user).status_code == 409
    assert seats(client, user) == 10


def test_only_the_owner_can_cancel(client, setup):
    admin, user, event_id = setup
    booking_id = book(client, event_id, user).json()["id"]

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=admin)

    assert response.status_code == 403


def test_cannot_cancel_after_the_event_started(client, setup):
    _, user, event_id = setup
    booking_id = book(client, event_id, user).json()["id"]
    start_event_in_the_past(event_id)

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user)

    assert response.status_code == 409


def test_admin_adds_seats(client, setup):
    admin, user, event_id = setup
    url = f"/api/events/{event_id}/add-seats"

    assert client.post(url, json={"seats": 5}, headers=user).status_code == 403
    assert client.post(url, json={"seats": 0}, headers=admin).status_code == 422
    assert client.post(url, json={"seats": 5}, headers=admin).json()["seats"] == 15


def test_booked_event_cannot_be_deleted(client, setup):
    admin, user, event_id = setup
    book(client, event_id, user)

    assert client.delete(f"/api/events/{event_id}", headers=admin).status_code == 409
