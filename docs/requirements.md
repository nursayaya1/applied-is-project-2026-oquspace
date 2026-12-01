# OquSpace: талаптардың орындалуы

Автор: Нұрсая Жұматай, ИС 24 а1.

| Апта | Жұмыс | Код және дәлел |
|---|---|---|
| 1 | Тақырып, 4 негізгі нысан, орта, Git | README, docs/diagrams/er.png, .gitignore |
| 2 | SQLModel, FK, Relationship, бастапқы деректер | app/database; 3 пән, 3 түр, 5 тапсырма, 5 оқу жазбасы |
| 3 | GET, POST 201, валидация, Swagger | app/routers/items.py, tests/test_api.py |
| 4 | PATCH, DELETE, іздеу және сандық аралық | /tasks; уақыт бойынша сүзу, 404/422 тесттері |
| 5 | Streamlit, requests, кесте және пішіндер | app/frontend/ui.py, docs/verification-ui.json |
| 6 | Dockerfile, Compose, healthcheck, volume | Dockerfile*, docker-compose.yml; GitHub Actions |
| 7 | pytest, код аудиті, нұсқаулық | 26 бастапқы API тесті, 14 UI тексерісі |
| 8 | Интеграция, қауіпсіздік, жүктеме, CI | 44 жалпы тест, 18 HTTP сценарийі, 4 Locust сынағы |

8-аптаның бастапқы тапсырмасы: https://chatgpt.com/s/t_6af4005ed7f88191a5fabf3cf1cedc50

## Шектер мен бейімдеулер

Баға аралығы тақырыпқа сай оқу минуттарының аралығына ауыстырылды. Төрт негізгі кестеге 8-аптада User және AccessToken қосылды. API тексерісі рұқсат етілген Python requests нұсқасымен орындалды.

Жұмыста Codex көмекшісі қолданылды; нақты Cursor/Copilot авторизациясы орындалды деп көрсетілмейді. Docker CI ішінде тексерілді, жергілікті WSL дайын емес. Интернетке жариялау үшін Streamlit сервисіне кіру аяқталуы қажет. Жоба ортақ оқу кеңістігі, жеке деректерді оқшаулау кейінгі жұмысқа жатады.
