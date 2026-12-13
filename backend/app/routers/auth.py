from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import Credentials, Registration, Token, UserOut
from app.security import create_token
from app.services import auth

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: Registration, db: Session = Depends(get_db)):
    try:
        return auth.register(db, body.email, body.password)
    except auth.EmailTaken:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email is already registered")


@router.post("/login", response_model=Token)
def login(body: Credentials, db: Session = Depends(get_db)):
    user = auth.authenticate(db, body.email, body.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    return Token(access_token=create_token(user.id, user.role))
