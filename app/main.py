from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse

from app.templates import templates
from app.seed import init_db
from app.routes import auth, assignments, submissions, antiplagiat

init_db()

app = FastAPI()


app.include_router(auth.router)
app.include_router(assignments.router)
app.include_router(submissions.router)
app.include_router(antiplagiat.router)


@app.exception_handler(401)
def not_logged_in(request: Request, exc: HTTPException):
    response = RedirectResponse('/login', status_code=302)
    response.delete_cookie('session_id')

    return response

@app.exception_handler(403)
def forbidden(request: Request, exc: HTTPException):
    return templates.TemplateResponse(
        request = request,
        name='forbidden.html',
        context = {"needed_role": exc.detail.get('needed_role')}
    )
