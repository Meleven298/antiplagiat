import random
from datetime import datetime, timedelta

from app.minhash import minhash, sig_to_str
from app.models.assignment import Assignment
from app.models.submission import Submission

TASKS = [
    ("Объясните, что такое хеш-таблица.", [
        "Хеш-таблица хранит пары ключ и значение.",
        "Хеш-функция превращает ключ в номер ячейки массива.",
        "Коллизия это когда два ключа попали в одну ячейку.",
        "Для решения коллизий можно хранить в ячейке список элементов.",
        "Поиск по ключу в среднем работает очень быстро.",
    ]),
    ("Опишите, как работают cookie-сессии.", [
        "После входа сервер создаёт случайный идентификатор сессии.",
        "Идентификатор сохраняется в cookie в браузере пользователя.",
        "При каждом запросе браузер отправляет cookie на сервер.",
        "Сервер находит по идентификатору пользователя в базе данных.",
        "При выходе сессия удаляется из базы.",
    ]),
    ("Расскажите, что такое Git.", [
        "Git хранит историю изменений проекта.",
        "Каждое сохранение называется коммитом.",
        "Ветки нужны, чтобы разрабатывать новые функции отдельно.",
        "Командой merge ветки объединяют в одну.",
        "Репозиторий на сервере позволяет работать над проектом командой.",
    ]),
]


def generate(db, teacher, students):
    for i, (requirements, phrases) in enumerate(TASKS):
        a = Assignment(requirements=requirements,
                       deadline=datetime.now() + timedelta(days=7 + i),
                       uploaded_by_id=teacher.id)
        db.add(a)
        db.flush()

        authors = random.sample(students, random.choice([2, 3]))
        for user in authors:
            text = ' '.join(random.sample(phrases, 3))
            db.add(Submission(answer=text, signature=sig_to_str(minhash(text)),
                              submitted_by_id=user.id, assign_id=a.assign_id))