from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse

from sqlalchemy import select
from sqlalchemy.orm import Session
from app.templates import templates
from app.auth import check_credentials, hash_pass, login_user, logout_user
from app.database import get_db
from app.models.user import User

router = APIRouter()


@router.get('/', response_class=RedirectResponse)
def root():
    return '/main'

@router.get('/login', response_class=HTMLResponse)
def login(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name='login.html',
        context={'error': error}
    )

@router.get('/register', response_class=HTMLResponse)
def register(request: Request, error: str | None = None):
    return templates.TemplateResponse(request=request, name='register.html', context={'error': error})

@router.post('/api/register')
def back_register(
    db: Session = Depends(get_db),
    username: str = Form(),
    password: str = Form(),
):
    username = username.strip()
    if not 3 <= len(username) <= 30:
        return RedirectResponse('/register?error=Логин должен быть от 3 до 30 символов', status_code=302)
    if len(password) < 6:
        return RedirectResponse('/register?error=Пароль должен быть не короче 6 символов', status_code=302)
    if db.scalar(select(User).where(User.username == username)):
        return RedirectResponse('/register?error=Такой логин уже занят', status_code=302)

    user = User(username=username, password=hash_pass(password), role='student')
    db.add(user)
    db.commit()
    response = RedirectResponse('/main', status_code=302)
    login_user(db, response, user)
    return response

@router.post('/api/login', response_class=HTMLResponse)
def back_login(
    db: Session = Depends(get_db),
    username: str = Form(),
    password: str = Form()
):
    user = check_credentials(db, username, password)
    if user is None:
        return RedirectResponse('/login?error=wrong', status_code=302)
    response = RedirectResponse('/main', status_code=302)
    login_user(db, response, user)
    return response

@router.post('/api/logout', response_class=RedirectResponse)
def back_logout(
    request: Request,
    db: Session = Depends(get_db)
):
    response = RedirectResponse('/login', status_code=302)
    logout_user(db, response, request)
    return response