from datetime import date, timedelta
from sqlmodel import Session, select
from app.database.db import engine, init_db
from app.database.models import Subject, TaskType, Task, StudySession


def seed():
    init_db()
    with Session(engine) as session:
        if session.exec(select(Subject)).first():
            return
        subjects = [Subject(name=n) for n in ['Қолданбалы бағдарламалау', 'Дерекқорлар', 'Ағылшын тілі']]
        types = [TaskType(name=n) for n in ['Зертханалық жұмыс', 'Үй тапсырмасы', 'Емтиханға дайындық']]
        session.add_all(subjects + types)
        session.flush()
        data = [
            ('FastAPI арқылы сұраулар құру', 0, 0, 0, 3, 90, 'in_progress', 'GET және POST сұрауларын тексеріп, нәтижесін есепке енгізу.'),
            ('SQL кестелерінің байланысын жасау', 1, 0, 1, 3, 60, 'todo', 'Бастапқы және сыртқы кілттерді қолдану. ER сызбасын дайындау.'),
            ('Жаңа сөздерді қайталау', 2, 1, 2, 1, 25, 'todo', 'Оқу және технология тақырыбындағы 20 сөзді қайталау.'),
            ('Python функцияларын қайталау', 0, 2, -1, 2, 45, 'todo', 'Аргументтер, қайтарылатын мән және қателерді өңдеу.'),
            ('Дерекқор моделін жобалау', 1, 0, -2, 2, 80, 'done', 'Төрт кестеден тұратын оқу жүйесінің моделін құру.'),
        ]
        for index, (title, sub, kind, offset, priority, minutes, status, description) in enumerate(data):
            task = Task(title=title, description=description, subject_id=subjects[sub].id,
                        type_id=types[kind].id, due_date=date.today()+timedelta(days=offset),
                        priority=priority, estimated_minutes=minutes, status=status)
            session.add(task)
            session.flush()
            session.add(StudySession(task_id=task.id, minutes=20+index*5,
                                     studied_on=date.today()-timedelta(days=index), note='Бастапқы оқу жазбасы'))
        session.commit()


if __name__ == '__main__':
    seed()
    print('OquSpace: OK')
