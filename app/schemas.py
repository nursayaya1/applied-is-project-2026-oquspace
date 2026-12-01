from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

TaskStatus = Literal['todo', 'in_progress', 'done']


class InputModel(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class SubjectCreate(InputModel):
    name: str = Field(min_length=1, max_length=80)
    teacher: str = Field(default='', max_length=100)


class TaskCreate(InputModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default='', max_length=3000)
    subject_id: int = Field(gt=0)
    type_id: int = Field(gt=0)
    due_date: date = Field(default_factory=date.today)
    priority: int = Field(default=2, ge=1, le=3)
    estimated_minutes: int = Field(default=60, ge=1, le=1440)
    status: TaskStatus = 'todo'


class TaskUpdate(InputModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=3000)
    subject_id: int | None = Field(default=None, gt=0)
    type_id: int | None = Field(default=None, gt=0)
    due_date: date | None = None
    priority: int | None = Field(default=None, ge=1, le=3)
    estimated_minutes: int | None = Field(default=None, ge=1, le=1440)
    status: TaskStatus | None = None

    @field_validator('*', mode='before')
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError('Өріс мәні null болмауы керек')
        return value


class SessionCreate(InputModel):
    minutes: int = Field(ge=1, le=720)
    studied_on: date = Field(default_factory=date.today)
    note: str = Field(default='', max_length=1000)

    @field_validator('studied_on')
    @classmethod
    def not_future(cls, value):
        if value > date.today():
            raise ValueError('Оқу күні бүгіннен кейін болмауы керек')
        return value
