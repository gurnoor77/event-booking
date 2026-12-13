from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.database import engine
from app.models import User
from app.security import create_token, hash_password


def headers(email="user@example.com", role="user"):
    with Session(engine) as db:
        user = User(email=email, password_hash=hash_password("s3cret-pass"), role=role)
        db.add(user)
        db.commit()
        return {"Authorization": f"Bearer {create_token(user.id, role)}"}


def admin_headers():
    return headers("admin@example.com", "admin")


def event_body(**changes):
    starts = datetime.now(timezone.utc) + timedelta(days=7)
    body = {
        "code": "ROCK-1",
        "name": "Rock Night",
        "venue": "City Hall",
        "category": "concert",
        "starts_at": starts.isoformat(),
        "price": 500,
        "seats": 10,
    }
    return {**body, **changes}
