"""Оқуға арналған жергілікті сервердегі GET жүктемесі."""
from locust import HttpUser, task, between


class Student(HttpUser):
    wait_time=between(0.2,0.8)

    @task(4)
    def browse_tasks(self):
        self.client.get('/tasks',name='Тапсырмалар')

    @task(2)
    def search(self):
        self.client.get('/tasks?search=SQL&min_minutes=0&max_minutes=120',name='Іздеу')

    @task(1)
    def subjects(self):
        self.client.get('/subjects',name='Пәндер')

    @task(1)
    def journal(self):
        self.client.get('/study-sessions',name='Оқу журналы')
