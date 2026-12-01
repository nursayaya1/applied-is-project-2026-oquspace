from datetime import date
from sqlmodel import Field, Relationship, SQLModel


class Subject(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    teacher: str = ''
    tasks: list['Task'] = Relationship(back_populates='subject')


class TaskType(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    tasks: list['Task'] = Relationship(back_populates='task_type')


class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: str = ''
    subject_id: int = Field(foreign_key='subject.id')
    type_id: int = Field(foreign_key='tasktype.id')
    due_date: date = Field(default_factory=date.today)
    priority: int = 2
    estimated_minutes: int = 60
    status: str = 'todo'
    subject: Subject = Relationship(back_populates='tasks')
    task_type: TaskType = Relationship(back_populates='tasks')
    sessions: list['StudySession'] = Relationship(back_populates='task', cascade_delete=True)


class StudySession(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key='task.id', ondelete='CASCADE', index=True)
    minutes: int
    studied_on: date = Field(default_factory=date.today)
    note: str = ''
    task: Task = Relationship(back_populates='sessions')


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password_hash: str
    role: str = 'student'


class AccessToken(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    token_hash: str = Field(unique=True, index=True)
    user_id: int = Field(foreign_key='user.id', ondelete='CASCADE')
    expires_at: int
