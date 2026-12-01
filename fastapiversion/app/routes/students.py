from fastapi import FastAPI, Request, APIRouter
from fastapi.params import Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy import select

from app.calculations import calculate
from app.db_api import get_student_by_id, get_student_stats, update_student_by_id
from app.db_api import get_students
from app.data.auth import check_credentials, login_user, get_current_user, logout_user
from app.dependencies import require_role, require_user
from app.models.students import Students
from app.models.users import Users
from app.stat_calc import score_stats
from app.routes.auth import router as auth_router
from app.templates import templates
from app.database import SessionLocal, get_db

from sqlalchemy.orm import Session

router = APIRouter()

CAN_EDIT_STUDENT = ("admin", "moderator")

'''@router.get("/")
def require_user(db: Session, request: Request):
    
    user = get_current_user(db, request)

    if user is None:
        return RedirectResponse("/login", status_code = 302)
    
    return user'''

def read_root():

    return {"message": "API is working"}

@router.get("/hello", response_class = HTMLResponse)
def get_message_hello(
    request: Request, 
    name: str = "Гость", 
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    
    # user = require_user(db, request)
        
    # if isinstance(user, RedirectResponse):
    #     return user 
        
    return templates.TemplateResponse(
        request = request,
        name = "hello.html",
        context = {"name": name, "default_names": ["Piter", "John"], "user": user}
    )

@router.get("/say-hello", response_class = HTMLResponse)
def say_hello(
    request: Request, 
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    
    # user = require_user(db, request)
        
    # if isinstance(user, RedirectResponse):
    #     return user 
        
    return templates.TemplateResponse(
        request = request,
        name = "say-hello.html",
        context = {"user": user},
    )
    
@router.get("/calculation", response_class=HTMLResponse)
def get_sum(
    request: Request, 
    a: int|float = None, 
    b: int|float = None, 
    operation: str = "+",
    user: Users = Depends(require_user)
):
    
    # user = require_user(db, request)
        
    # if isinstance(user, RedirectResponse):
    #     return user 
    
    result = calculate(a, b, operation)

    return templates.TemplateResponse(
        request = request,
        name = "calculation.html",
        context = {
            "a": a,
            "b": b,
            "operation": operation,
            "result": result,
            "user": user
        },
    )

@router.get("/student/{id}", response_class=HTMLResponse)
def student(
    id: int, 
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):

    #user = require_user(db, request)
        
    #if isinstance(user, RedirectResponse):
    #    return user 
    
    student = get_student_by_id(db, id)
    
    return templates.TemplateResponse(
        request = request,
        name = "student.html",
        context = {"student": student, "user": user},
    )
    
@router.get("/students", response_class=HTMLResponse)
def students(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
        
    #db = SessionLocal()
    students = db.scalars(select(Students).order_by(Students.id)).all()
    # try:
    #     students = db.query(Students).order_by(Students.id).all()
        
    #     return templates.TemplateResponse(
    #         request = request,
    #         name = "students.html",
    #         context = {"students": students},
    #     )
    # finally:
    #     db.close()
    return templates.TemplateResponse(
        request=request, 
        name = "students.html",
        context = {"students": students, "user": user},
    )

#старый стат без базы данных     
@router.get("/stat", response_class=HTMLResponse)
def stat_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):

    students = get_students()
    scores543list = score_stats(students)
    
    return templates.TemplateResponse(
        request = request,
        name = "stat.html",
        context = {"students": students, "scores543list": scores543list, "user": user},
    )

@router.get("/stats", response_class=HTMLResponse)
def stat_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    
    stats = get_student_stats(db)
    
    return templates.TemplateResponse(
        request=request,
        name="stats.html",
        context={"stats": stats, "user": user}
    )
    
@router.get("/students/{student_id}/edit", response_class=HTMLResponse)
def student_edit_page(
    student_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("moderator")),
):

    student = get_student_by_id(db, student_id)
    
    return templates.TemplateResponse(
        request=request,
        name="student_edit.html",
        context={"student": student, "user": user},
    )
    
@router.post("/students/{student_id}/edit", response_class=RedirectResponse)
def student_edit_page(
    student_id : int,
    request: Request,
    db: Session = Depends(get_db),
    inf_score: int = Form(),
    math_score: int = Form(),
    history_score: int = Form(),
    user: Users = Depends(require_role("moderator")),
):

    student_data = {
        "inf_score": inf_score,
        "math_score": math_score,
        "history_score": history_score,
    }
    
    update_student_by_id(db, student_id, student_data)
    
    return RedirectResponse(
        "/students/{id}/edit".format(id=student_id),
        status_code=302,
    )
    