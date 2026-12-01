from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlmodel import Session, select
from app.database.db import get_session
from app.database.models import Task, Subject, TaskType, StudySession
from app.schemas import TaskCreate, TaskUpdate, SessionCreate, TaskStatus
from app.security import current_user

router = APIRouter(prefix='/tasks', tags=['Тапсырмалар'])


def find_task(task_id, session):
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(404, 'Тапсырма табылмады')
    return task


def check_references(data, session):
    for field, model in [('subject_id', Subject), ('type_id', TaskType)]:
        if field in data and not session.get(model, data[field]):
            raise HTTPException(422, f'{field} мәні табылмады')


@router.get('', response_model=list[Task], summary='Тапсырмалар тізімін алу')
def list_tasks(search: str = Query('', max_length=100), subject_id: int | None = None,
               type_id: int | None = None, status: TaskStatus | None = None,
               min_minutes: int = Query(0, ge=0), max_minutes: int | None = Query(None, ge=0),
               session: Session = Depends(get_session)):
    if max_minutes is not None and max_minutes < min_minutes:
        raise HTTPException(422, 'Ең жоғарғы уақыт ең төменгі уақыттан аз')
    query = select(Task).where(Task.estimated_minutes >= min_minutes)
    if max_minutes is not None:
        query = query.where(Task.estimated_minutes <= max_minutes)
    if subject_id is not None:
        query = query.where(Task.subject_id == subject_id)
    if type_id is not None:
        query = query.where(Task.type_id == type_id)
    if status is not None:
        query = query.where(Task.status == status)
    rows = session.exec(query.order_by(Task.due_date, Task.id)).all()
    return [task for task in rows if search.strip().casefold() in task.title.casefold()]


@router.get('/{task_id}', response_model=Task, summary='Бір тапсырманы алу')
def get_task(task_id: int, session: Session = Depends(get_session)):
    return find_task(task_id, session)


@router.post('', response_model=Task, status_code=201, summary='Тапсырма қосу', dependencies=[Depends(current_user)])
def create_task(data: TaskCreate, session: Session = Depends(get_session)):
    check_references(data.model_dump(), session)
    task = Task.model_validate(data.model_dump())
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@router.patch('/{task_id}', response_model=Task, summary='Тапсырманы өзгерту', dependencies=[Depends(current_user)])
def update_task(task_id: int, data: TaskUpdate, session: Session = Depends(get_session)):
    task = find_task(task_id, session)
    updates = data.model_dump(exclude_unset=True)
    check_references(updates, session)
    task.sqlmodel_update(updates)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@router.delete('/{task_id}', status_code=204, summary='Тапсырманы жою', dependencies=[Depends(current_user)])
def delete_task(task_id: int, session: Session = Depends(get_session)):
    session.delete(find_task(task_id, session))
    session.commit()
    return Response(status_code=204)


@router.post('/{task_id}/sessions', response_model=StudySession, status_code=201, summary='Оқу уақытын жазу', dependencies=[Depends(current_user)])
def add_session(task_id: int, data: SessionCreate, session: Session = Depends(get_session)):
    find_task(task_id, session)
    entry = StudySession(task_id=task_id, **data.model_dump())
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


@router.put('/{task_id}', response_model=Task, summary='Тапсырманы толық алмастыру', dependencies=[Depends(current_user)])
def replace_task(task_id: int, data: TaskCreate, session: Session = Depends(get_session)):
    task = find_task(task_id, session)
    check_references(data.model_dump(), session)
    task.sqlmodel_update(data.model_dump())
    session.add(task)
    session.commit()
    session.refresh(task)
    return task
