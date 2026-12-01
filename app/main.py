from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select
from app.database.db import get_session
from app.database.seed import seed
from app.database.models import Subject, TaskType, StudySession
from app.schemas import SubjectCreate
from app.routers.items import router
from app.security import router as auth_router, current_user
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


@asynccontextmanager
async def lifespan(app):
    seed()
    yield


app = FastAPI(title='OquSpace API', version='1.0.0',
              description='Студенттің оқу көмекшісі: пәндер, тапсырмалар және оқу уақыты.', lifespan=lifespan)
app.include_router(router)
app.include_router(auth_router)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    # Құпиясөз және бастапқы JSON қате жауабына енгізілмейді.
    errors = [{'loc':list(e['loc']), 'type':e['type'], 'msg':e['msg']} for e in exc.errors()]
    code = 400 if any(e['type'] == 'json_invalid' for e in errors) else 422
    return JSONResponse(status_code=code, content={'detail':errors})


@app.get('/', summary='Сервер күйі')
def status():
    return {'status': 'ok', 'project': 'OquSpace'}


@app.get('/subjects', response_model=list[Subject], tags=['Пәндер'], summary='Пәндер тізімі')
def subjects(session: Session = Depends(get_session)):
    return session.exec(select(Subject)).all()


@app.post('/subjects', response_model=Subject, status_code=201, tags=['Пәндер'], summary='Пән қосу', dependencies=[Depends(current_user)])
def add_subject(data: SubjectCreate, session: Session = Depends(get_session)):
    if any(row.name.casefold() == data.name.casefold() for row in session.exec(select(Subject))):
        raise HTTPException(409, 'Бұл пән бұрын қосылған')
    subject = Subject.model_validate(data.model_dump())
    session.add(subject)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, 'Бұл пән бұрын қосылған')
    session.refresh(subject)
    return subject


@app.get('/task-types', response_model=list[TaskType], summary='Тапсырма түрлері')
def task_types(session: Session = Depends(get_session)):
    return session.exec(select(TaskType)).all()


@app.get('/study-sessions', response_model=list[StudySession], summary='Оқу уақытының журналы')
def study_sessions(session: Session = Depends(get_session)):
    return session.exec(select(StudySession).order_by(StudySession.studied_on.desc(), StudySession.id.desc())).all()
