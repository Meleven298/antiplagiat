from datetime import datetime

from app.minhash import normalize, minhash, sig_to_str
from app.models.submission import Submission

MIN_WORDS = 20


class ETLError(Exception):
    pass


def extract(data: bytes) -> str:
    """Байты - текст."""
    if b"\x00" in data:
        raise ETLError("Не удалось прочитать файл")
    for enc in ("utf-8-sig", "cp1251"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            pass
    raise ETLError("Не удалось прочитать файл")


def make_signature(text: str) -> str:
    if len(normalize(text)) < MIN_WORDS:
        raise ETLError(f"Слишком короткий текст (минимум {MIN_WORDS} слов)")
    return sig_to_str(minhash(text))


def process_upload(db, assign_id, user_id, data: bytes) -> Submission:
    text = extract(data)
    sub = Submission(
        answer=text,
        signature=make_signature(text),
        submitted_at=datetime.now(),
        submitted_by_id=user_id,
        assign_id=assign_id,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub