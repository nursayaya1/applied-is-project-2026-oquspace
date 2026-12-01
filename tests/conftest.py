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
def raw_client():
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
def client(raw_client):
    credentials={'username':'test_student','password':'Test-only-987654'}
    assert raw_client.post('/auth/register',json=credentials).status_code==201
    token=raw_client.post('/auth/login',json=credentials).json()['access_token']
    raw_client.headers['Authorization']='Bearer '+token
    return raw_client
