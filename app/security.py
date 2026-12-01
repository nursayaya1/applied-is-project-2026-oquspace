"""Ортақ оқу кеңістігіне кіру және әкімші құқықтарын тексеру."""
import hashlib
import secrets
import time

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.database.db import get_session
from app.database.models import User, AccessToken, Task

router = APIRouter(prefix='/auth', tags=['Жүйеге кіру'])
bearer = HTTPBearer(auto_error=False)
passwords = PasswordHash.recommended()
dummy_hash = passwords.hash(secrets.token_urlsafe(24))


class Credentials(BaseModel):
    model_config = ConfigDict(extra='forbid')
    username: str = Field(min_length=3, max_length=40, pattern=r'^[a-zA-Z0-9_]+$')
    password: str = Field(min_length=1, max_length=128, repr=False)

    @field_validator('username')
    @classmethod
    def lowercase(cls, value):
        return value.lower()


class Register(Credentials):
    @field_validator('password')
    @classmethod
    def strength(cls, value):
        if len(value) < 10 or not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
            raise ValueError('Құпиясөз кемінде 10 таңбадан, әріп пен саннан тұруы керек')
        if value.lower() in {'password123', 'qwerty12345', '1234567890'}:
            raise ValueError('Оңай болжанатын құпиясөзді қолданбаңыз')
        return value


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 session: Session = Depends(get_session)):
    denied = HTTPException(401, 'Алдымен жүйеге кіріңіз', headers={'WWW-Authenticate':'Bearer'})
    if credentials is None:
        raise denied
    digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    token = session.exec(select(AccessToken).where(AccessToken.token_hash == digest)).first()
    if token is None or token.expires_at <= int(time.time()):
        raise denied
    user = session.get(User, token.user_id)
    if user is None:
        raise denied
    return user


def require_admin(user: User = Depends(current_user)):
    if user.role != 'admin':
        raise HTTPException(403, 'Бұл әрекет тек әкімшіге қолжетімді')
    return user


@router.post('/register', status_code=201, summary='Студент тіркелгісін құру')
def register(data: Register, session: Session = Depends(get_session)):
    user = User(username=data.username, password_hash=passwords.hash(data.password))
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, 'Бұл пайдаланушы аты бос емес')
    session.refresh(user)
    return {'id':user.id, 'username':user.username, 'role':user.role}


@router.post('/login', summary='Кіру токенін алу')
def login(data: Credentials, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == data.username)).first()
    valid = passwords.verify(data.password, user.password_hash if user else dummy_hash)
    if user is None or not valid:
        raise HTTPException(401, 'Пайдаланушы аты немесе құпиясөз қате')
    raw = secrets.token_urlsafe(32)
    session.add(AccessToken(token_hash=hashlib.sha256(raw.encode()).hexdigest(),
                            user_id=user.id, expires_at=int(time.time())+8*3600))
    session.commit()
    # HTTP authentication scheme; this literal is not a secret.
    return {'access_token':raw, 'token_type':'bearer', 'expires_in':8*3600}  # nosec B105


@router.get('/me', summary='Өз тіркелгімді көру')
def me(user: User = Depends(current_user)):
    return {'id':user.id, 'username':user.username, 'role':user.role}


@router.delete('/logout', status_code=204, summary='Токенді жарамсыз ету')
def logout(credentials: HTTPAuthorizationCredentials = Depends(bearer),
           user: User = Depends(current_user), session: Session = Depends(get_session)):
    digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    token = session.exec(select(AccessToken).where(AccessToken.token_hash == digest)).first()
    session.delete(token)
    session.commit()


@router.get('/admin-summary', summary='Әкімшіге арналған тексеріс')
def admin_summary(user: User = Depends(require_admin), session: Session = Depends(get_session)):
    return {'users':len(session.exec(select(User)).all()), 'tasks':len(session.exec(select(Task)).all())}
