from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select
from app.database.db import get_session
from app.database.seed import seed
from app.database.models import Subject, TaskType, StudySession
from app.schemas import SubjectCreate
from app.routers.items import router


@asynccontextmanager
async def lifespan(app):
    seed()
    yield


app = FastAPI(title='OquSpace API', version='1.0.0',
              description='Студенттің оқу көмекшісі: пәндер, тапсырмалар және оқу уақыты.', lifespan=lifespan)
app.include_router(router)


@app.get('/', summary='Сервер күйі')
def status():
    return {'status': 'ok', 'project': 'OquSpace'}


@app.get('/subjects', response_model=list[Subject], tags=['Пәндер'], summary='Пәндер тізімі')
def subjects(session: Session = Depends(get_session)):
    return session.exec(select(Subject)).all()


@app.post('/subjects', response_model=Subject, status_code=201, tags=['Пәндер'], summary='Пән қосу')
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
