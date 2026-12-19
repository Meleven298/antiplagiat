from sqlalchemy import func, select
from datetime import datetime, timedelta

from app.database import Base, engine, SessionLocal
from app.generator import generate
from app.auth import hash_pass
from app.minhash import minhash, sig_to_str

from app.models.user import User
from app.models.sessions import Sessions
from app.models.assignment import Assignment
from app.models.submission import Submission
from app.models.report import Report 

TEXT_A = ("Алгоритм MinHash позволяет быстро оценить сходство двух множеств. "
          "Для каждого документа строится набор шинглов, после чего вычисляется подпись фиксированной длины. "
          "Доля совпавших позиций в подписях приближает коэффициент Жаккара. "
          "Метод LSH разбивает подпись на полосы и помещает документы в корзины.")
TEXT_B = TEXT_A.replace("Метод LSH разбивает подпись на полосы и помещает документы в корзины.",
                        "Далее документы с похожими полосами считаются кандидатами на плагиат.")
TEXT_C = ("Python это язык программирования общего назначения. "
          "Он используется в вебе, анализе данных и автоматизации. "
          "Синтаксис языка простой и хорошо читается даже новичками.")


def init_db():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(User)) == 0:
            teacher = User(username='teacher', password=hash_pass('teacher123'), role='teacher')
            s1 = User(username='student1', password=hash_pass('student123'), role='student')
            s2 = User(username='student2', password=hash_pass('student123'), role='student')
            s3 = User(username='student3', password=hash_pass('student123'), role='student')
            db.add_all([teacher, s1, s2, s3])
            db.flush()

            a = Assignment(requirements='Опишите, как работает MinHash.',
                           deadline=datetime.now() + timedelta(days=7),
                           uploaded_by_id=teacher.id)
            db.add(a)
            db.flush()

            for user, text in ((s1, TEXT_A), (s2, TEXT_B), (s3, TEXT_C)):
                db.add(Submission(answer=text, signature=sig_to_str(minhash(text)),
                                  submitted_by_id=user.id, assign_id=a.assign_id))
                
            generate(db, teacher, [s1, s2, s3])
            db.commit()


if __name__ == '__main__':
    init_db()
