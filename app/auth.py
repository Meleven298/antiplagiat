import hashlib
import secrets

from fastapi.params import Depends
from fastapi.responses import Response
from sqlalchemy import select
from starlette.requests import Request

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.sessions import Sessions
from app.models.user import User


def hash_pass(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def check_credentials(db: Session, username: str, password: str):
    user = db.scalar(select(User).where(User.username == username))

    if user is None:
        return None
    if user.password != hash_pass(password):
        return None
    return user


def get_user(
    request: Request,
    db: Session = Depends(get_db),
):
    session_id = request.cookies.get("session_id")
    if not session_id:
        return None
    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
    if not session:
        return None
    return session.user

def login_user(
        db: Session,
        response: Response,
        user: User
):
    session_id = secrets.token_hex(16)
    user_id = user.id
    db.add(Sessions(session_id=session_id, user_id = user_id))
    response.set_cookie('session_id', session_id)
    db.commit()

    return session_id

def logout_user(
        db: Session,
        response: Response,
        request: Request
):
    session_id = request.cookies.get('session_id')

    if session_id is not None:
        session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
        if session is not None:
            db.delete(session)
        db.commit()
    response.delete_cookie('session_id')
