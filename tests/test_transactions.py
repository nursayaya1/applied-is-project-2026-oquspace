import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import SQLModel, Session, create_engine, select
from app.database.models import Subject


def test_transaction_rollback():
    engine=create_engine('sqlite://')
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Subject(name='Бастапқы пән'))
        session.commit()
        session.add(Subject(name='Сақталмауы тиіс пән'))
        session.flush()
        session.add(Subject(name=None))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
        assert [x.name for x in session.exec(select(Subject)).all()]==['Бастапқы пән']
    engine.dispose()
