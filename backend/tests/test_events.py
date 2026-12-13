import pytest

from helpers import admin_headers, event_body, headers


def create(client, auth, **changes):
    return client.post("/api/events", json=event_body(**changes), headers=auth)


def test_admin_creates_an_event(client):
    response = create(client, admin_headers())

    assert response.status_code == 201
    assert response.json()["code"] == "ROCK-1"


def test_normal_user_cannot_create(client):
    assert create(client, headers()).status_code == 403


def test_events_need_a_token(client):
    assert client.get("/api/events").status_code == 401


def test_duplicate_code_is_rejected(client):
    admin = admin_headers()
    create(client, admin)

    assert create(client, admin).status_code == 409


def test_update_cannot_take_another_code(client):
    admin = admin_headers()
    create(client, admin)
    second = create(client, admin, code="ROCK-2").json()

    response = client.put(
        f"/api/events/{second['id']}", json=event_body(), headers=admin
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "changes",
    [{"price": -1}, {"seats": -1}, {"name": ""}, {"category": "party"}],
)
def test_invalid_event_is_rejected(client, changes):
    assert create(client, admin_headers(), **changes).status_code == 422


def test_list_hides_past_events(client):
    admin = admin_headers()
    create(client, admin)
    create(client, admin, code="OLD", starts_at="2020-01-01T10:00:00Z")

    codes = [e["code"] for e in client.get("/api/events", headers=admin).json()]

    assert codes == ["ROCK-1"]


@pytest.mark.parametrize(
    "query, expected",
    [
        ("name=rock", ["ROCK-1"]),
        ("venue=arena", ["TALK-1"]),
        ("category=conference", ["TALK-1"]),
        ("min_price=600", ["TALK-1"]),
        ("max_price=600", ["ROCK-1"]),
        ("date_from=2099-01-01", ["TALK-1"]),
        ("date_to=2098-01-01", ["ROCK-1"]),
    ],
)
def test_search(client, query, expected):
    admin = admin_headers()
    create(client, admin)
    create(
        client, admin, code="TALK-1", name="Dev Talk", venue="Arena",
        category="conference", price=900, starts_at="2099-06-01T10:00:00Z",
    )

    response = client.get(f"/api/events/search?{query}", headers=admin)

    assert [e["code"] for e in response.json()] == expected


def test_delete_event(client):
    admin = admin_headers()
    event_id = create(client, admin).json()["id"]

    assert client.delete(f"/api/events/{event_id}", headers=admin).status_code == 204
    assert client.get("/api/events", headers=admin).json() == []


def test_delete_missing_event(client):
    assert client.delete("/api/events/99", headers=admin_headers()).status_code == 404
