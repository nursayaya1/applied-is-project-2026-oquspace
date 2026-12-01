import hashlib
import time
import pytest
from sqlmodel import Session, select
from app.database.db import get_session
from app.database.models import User, AccessToken
from app.main import app


def credentials():
    return {'username':'secure_student','password':'Learning-987654'}


def sign_in(client):
    data=credentials()
    assert client.post('/auth/register',json=data).status_code==201
    return client.post('/auth/login',json=data).json()['access_token']


@pytest.mark.parametrize('password',['','123','abcdefghijk','12345678901','password123'])
def test_weak_password(raw_client,password):
    response=raw_client.post('/auth/register',json=credentials()|{'password':password})
    assert response.status_code==422
    assert 'input' not in response.json()['detail'][0]


def test_wrong_login(raw_client):
    assert raw_client.post('/auth/login',json=credentials()).status_code==401


def test_no_token(raw_client):
    assert raw_client.get('/auth/me').status_code==401
    assert raw_client.post('/tasks',json={}).status_code==401


def test_invalid_token(raw_client):
    assert raw_client.get('/auth/me',headers={'Authorization':'Bearer invalid'}).status_code==401


def test_student_forbidden_admin(raw_client):
    token=sign_in(raw_client)
    assert raw_client.get('/auth/admin-summary',headers={'Authorization':'Bearer '+token}).status_code==403


def test_registration_cannot_set_role(raw_client):
    assert raw_client.post('/auth/register',json=credentials()|{'role':'admin'}).status_code==422


def test_admin_allowed(raw_client):
    token=sign_in(raw_client)
    dependency=app.dependency_overrides[get_session]
    generator=dependency()
    session=next(generator)
    user=session.exec(select(User)).first()
    user.role='admin'
    session.add(user);session.commit();generator.close()
    assert raw_client.get('/auth/admin-summary',headers={'Authorization':'Bearer '+token}).status_code==200


def test_logout_revokes_token(raw_client):
    token=sign_in(raw_client)
    headers={'Authorization':'Bearer '+token}
    assert raw_client.get('/auth/me',headers=headers).status_code==200
    assert raw_client.delete('/auth/logout',headers=headers).status_code==204
    assert raw_client.get('/auth/me',headers=headers).status_code==401


def test_hashes_and_expiration(raw_client):
    token=sign_in(raw_client)
    generator=app.dependency_overrides[get_session]()
    session=next(generator)
    user=session.exec(select(User)).first()
    entry=session.exec(select(AccessToken)).first()
    assert user.password_hash.startswith('$argon2')
    assert credentials()['password'] not in user.password_hash
    assert entry.token_hash==hashlib.sha256(token.encode()).hexdigest()
    entry.expires_at=int(time.time())-1
    session.add(entry);session.commit();generator.close()
    assert raw_client.get('/auth/me',headers={'Authorization':'Bearer '+token}).status_code==401


def test_malformed_json(client):
    response=client.post('/tasks',content='{broken',headers={'Content-Type':'application/json'})
    assert response.status_code==400
    assert 'Traceback' not in response.text


def test_secret_not_in_errors(raw_client):
    secret='secret-marker-12345'
    response=raw_client.post('/auth/register',json={'username':'!','password':secret})
    assert response.status_code==422
    assert secret not in response.text
    assert 'password_hash' not in response.text


def test_put_replaces(client,payload=None):
    data=dict(title='Жоспар',subject_id=1,type_id=1,estimated_minutes=30)
    task=client.post('/tasks',json=data).json()
    result=client.put(f'/tasks/{task["id"]}',json=data|{'title':'Жаңа жоспар','status':'done'})
    assert result.status_code==200
    assert result.json()['title']=='Жаңа жоспар'
