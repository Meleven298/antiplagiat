from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_user
from app.etl import process_upload, ETLError
from app.models.assignment import Assignment

router = APIRouter()

MAX_SIZE = 1_000_000


@router.post('/assignments/{assign_id}/submit')
def submit(assign_id: int, file: UploadFile = File(),
           db: Session = Depends(get_db), user=Depends(require_user)):
    if db.get(Assignment, assign_id) is None:
        raise HTTPException(status_code=404, detail='Задание не найдено')

    def back(error):
        return RedirectResponse(f'/assignments/{assign_id}?error={error}', status_code=302)

    if not (file.filename or '').lower().endswith('.txt'):
        return back('Нужен файл .txt')
    raw = file.file.read(MAX_SIZE + 1)
    if len(raw) > MAX_SIZE:
        return back('Файл больше 1 МБ')

    try:
        process_upload(db, assign_id, user.id, raw)
    except ETLError as e:
        return back(str(e))
    return RedirectResponse(f'/assignments/{assign_id}', status_code=302)