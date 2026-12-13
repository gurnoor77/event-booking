import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User

bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    user = None
    if credentials:
        try:
            claims = jwt.decode(
                credentials.credentials, settings.jwt_secret, algorithms=["HS256"]
            )
            user = db.get(User, int(claims["sub"]))
        except (jwt.InvalidTokenError, KeyError, ValueError):
            pass
    if user is None:
        raise HTTPException(401, "Please log in")
    return user


def admin_user(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Admin access required")
    return user
