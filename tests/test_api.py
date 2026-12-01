from datetime import date
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine
from app.main import app
from app.database.db import get_session
from app.database.models import Subject, TaskType


@pytest.fixture
def client():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    @event.listens_for(engine,'connect')
    def foreign_keys(connection,_): connection.execute('PRAGMA foreign_keys=ON')
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Subject(name='Бағдарламалау'))
        session.add(TaskType(name='Зертханалық жұмыс'))
        session.commit()
    def override():
        with Session(engine) as session: yield session
    app.dependency_overrides[get_session]=override
    try: yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


@pytest.fixture
def payload():
    return dict(title='Дерекқор құру',subject_id=1,type_id=1,estimated_minutes=60,priority=2,due_date='2026-12-01')


def test_empty(client):
    assert client.get('/tasks').json()==[]


def test_create_get(client,payload):
    response=client.post('/tasks',json=payload)
    assert response.status_code==201
    assert client.get('/tasks/1').json()['title']==payload['title']


@pytest.mark.parametrize('change',[{'title':''},{'title':'  '},{'estimated_minutes':-1},{'estimated_minutes':1441},
    {'priority':0},{'priority':4},{'subject_id':999},{'type_id':999},{'id':12},{'due_date':'wrong'},{'status':'unknown'}])
def test_invalid_create(client,payload,change):
    assert client.post('/tasks',json=payload|change).status_code==422
    assert client.get('/tasks').json()==[]


def test_patch_preserves_fields(client,payload):
    client.post('/tasks',json=payload)
    response=client.patch('/tasks/1',json={'status':'done'})
    assert response.status_code==200
    assert response.json()['title']==payload['title']
    assert response.json()['status']=='done'
    assert client.patch('/tasks/1',json={'status':'todo'}).json()['status']=='todo'


@pytest.mark.parametrize('change',[{'title':None},{'estimated_minutes':0},{'subject_id':999},{'priority':4},{'status':'bad'}])
def test_invalid_patch(client,payload,change):
    client.post('/tasks',json=payload)
    assert client.patch('/tasks/1',json=change).status_code==422
    assert client.get('/tasks/1').json()['estimated_minutes']==60


def test_filters(client,payload):
    client.post('/tasks',json=payload)
    assert len(client.get('/tasks',params={'search':'ДЕРЕКҚОР'}).json())==1
    for params in [{'min_minutes':61},{'max_minutes':59},{'subject_id':999},{'type_id':999},{'status':'done'},{'search':"' OR 1=1 --"}]:
        assert client.get('/tasks',params=params).json()==[]
    assert client.get('/tasks',params={'min_minutes':10,'max_minutes':5}).status_code==422


def test_session_and_cascade(client,payload):
    client.post('/tasks',json=payload)
    response=client.post('/tasks/1/sessions',json={'minutes':25,'note':'Есеп шығардым'})
    assert response.status_code==201
    assert client.get('/study-sessions').json()[0]['minutes']==25
    assert client.delete('/tasks/1').status_code==204
    assert client.get('/study-sessions').json()==[]
    assert client.get('/tasks/1').status_code==404
    assert client.patch('/tasks/1',json={'title':'Сынақ'}).status_code==404
    assert client.delete('/tasks/1').status_code==404
    assert client.post('/tasks/1/sessions',json={'minutes':25}).status_code==404


@pytest.mark.parametrize('entry',[{'minutes':0},{'minutes':721},{'minutes':25,'studied_on':'2999-01-01'}])
def test_invalid_session(client,payload,entry):
    client.post('/tasks',json=payload)
    assert client.post('/tasks/1/sessions',json=entry).status_code==422
    assert client.get('/study-sessions').json()==[]


def test_subject_create_duplicate(client):
    assert client.post('/subjects',json={'name':'Математика','teacher':'Оқытушы'}).status_code==201
    assert client.post('/subjects',json={'name':'МАТЕМАТИКА'}).status_code==409
    assert client.post('/subjects',json={'name':' '}).status_code==422


def test_reference_routes(client):
    assert client.get('/').json()['project']=='OquSpace'
    assert len(client.get('/subjects').json())==1
    assert len(client.get('/task-types').json())==1
    assert client.get('/openapi.json').status_code==200
