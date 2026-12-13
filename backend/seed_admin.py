"""Create an admin: python seed_admin.py admin@example.com a-strong-password"""
import sys

from sqlalchemy.orm import Session

from app.database import Base, engine
from app.schemas import Registration
from app.services.auth import register

details = Registration(email=sys.argv[1], password=sys.argv[2])
Base.metadata.create_all(engine)
with Session(engine) as db:
    user = register(db, details.email, details.password)
    user.role = "admin"
    db.commit()
print("Admin created")
