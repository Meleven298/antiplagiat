from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.minhash import lsh_candidates, similarity, sig_from_str
from app.models.report import Report
from app.models.submission import Submission
from app.templates import templates

router = APIRouter()


@router.get('/antiplagiat', response_class=HTMLResponse)
def reports_page(request: Request, db: Session = Depends(get_db), user=Depends(require_role('teacher'))):
    reports = db.scalars(select(Report).order_by(Report.made_at.desc())).all()
    return templates.TemplateResponse(request=request, name='antiplagiat.html',
                                      context={'user': user, 'reports': reports})

@router.post('/api/submissions/{submit_id}/check')
def check(submit_id: int, db: Session = Depends(get_db), user = Depends(require_role('teacher'))):
    sub = db.get(Submission, submit_id)
    if sub is None:
        raise HTTPException(status_code=404, detail='Работа не найдена')

    others = db.scalars(select(Submission).where(
        Submission.assign_id == sub.assign_id,
        Submission.submitted_by_id != sub.submitted_by_id,
    )).all()

    by_id = {}
    for o in others:
        by_id[o.submit_id] = o

    sigs = {}
    for oid, o in by_id.items():
        sigs[oid] = sig_from_str(o.signature)


    my_sig = sig_from_str(sub.signature)

    best_id, best = None, 0.0
    for oid in lsh_candidates(my_sig, sigs):
        s = similarity(my_sig, sigs[oid])
        if s > best:
            best_id, best = oid, s

    percent = round(best * 100)
    db.add(Report(percent=percent, submission_id=sub.submit_id, matched_id=best_id, check_by_id=user.id))
    db.commit()
    matched_user = by_id[best_id].submitted_by.username if best_id else None
    return {'percent': percent, 'matched_user': matched_user}
