from datetime import datetime

from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_user, require_role
from app.models.assignment import Assignment
from app.models.submission import Submission
from app.models.report import Report
from app.templates import templates

router = APIRouter()


def validate(requirements: str) -> str | None:
    if not 5 <= len(requirements.strip()) <= 5000:
        return 'Условие должно быть от 5 до 5000 символов'
    return None


def get_or_404(db: Session, assign_id: int) -> Assignment:
    a = db.get(Assignment, assign_id)
    if a is None:
        raise HTTPException(status_code=404, detail='Задание не найдено')
    return a


def form_page(request, user, a=None, error=None):
    return templates.TemplateResponse(request=request, name='assignment_form.html',
                                      context={'user': user, 'a': a, 'error': error})


@router.get('/main')
def main_page():
    return RedirectResponse('/assignments', status_code=302)


@router.get('/assignments', response_class=HTMLResponse)
def list_assignments(request: Request, db: Session = Depends(get_db), user=Depends(require_user)):
    items = db.scalars(select(Assignment).order_by(Assignment.deadline)).all()
    return templates.TemplateResponse(request=request, name='assignments.html',
                                      context={'user': user, 'items': items})


@router.get('/assignments/new', response_class=HTMLResponse)
def new_form(request: Request, user=Depends(require_role('teacher'))):
    return form_page(request, user)


@router.post('/assignments')
def create(request: Request, requirements: str = Form(), deadline: datetime = Form(),
           db: Session = Depends(get_db), user=Depends(require_role('teacher'))):
    error = validate(requirements)
    if error:
        return form_page(request, user, error=error)
    a = Assignment(requirements=requirements.strip(), deadline=deadline, uploaded_by_id=user.id)
    db.add(a)
    db.commit()
    return RedirectResponse(f'/assignments/{a.assign_id}', status_code=302)


@router.get('/assignments/{assign_id}', response_class=HTMLResponse)
def detail(request: Request, assign_id: int, error: str | None = None,
           db: Session = Depends(get_db), user=Depends(require_user)):
    a = get_or_404(db, assign_id)
    query = select(Submission).where(Submission.assign_id == assign_id)
    if user.role != 'teacher': 
        query = query.where(Submission.submitted_by_id == user.id)
    subs = db.scalars(query.order_by(Submission.submitted_at)).all()
    return templates.TemplateResponse(request=request, name='assignment.html',
                                      context={'user': user, 'a': a, 'subs': subs, 'error': error})


@router.get('/assignments/{assign_id}/edit', response_class=HTMLResponse)
def edit_form(request: Request, assign_id: int, db: Session = Depends(get_db),
              user=Depends(require_role('teacher'))):
    return form_page(request, user, a=get_or_404(db, assign_id))


@router.post('/assignments/{assign_id}/edit')
def edit(request: Request, assign_id: int, requirements: str = Form(), deadline: datetime = Form(),
         db: Session = Depends(get_db), user=Depends(require_role('teacher'))):
    a = get_or_404(db, assign_id)
    error = validate(requirements)
    if error:
        return form_page(request, user, a=a, error=error)
    a.requirements = requirements.strip()
    a.deadline = deadline
    db.commit()
    return RedirectResponse(f'/assignments/{assign_id}', status_code=302)


@router.post('/assignments/{assign_id}/delete')
def delete(assign_id: int, db: Session = Depends(get_db), user=Depends(require_role('teacher'))):
    a = get_or_404(db, assign_id)
    ids = db.scalars(select(Submission.submit_id).where(Submission.assign_id == assign_id)).all()
    if ids:
        for r in db.scalars(select(Report).where(or_(Report.submission_id.in_(ids), Report.matched_id.in_(ids)))):
            db.delete(r)
        for s in db.scalars(select(Submission).where(Submission.assign_id == assign_id)):
            db.delete(s)
    db.delete(a)
    db.commit()
    return RedirectResponse('/assignments', status_code=302)
