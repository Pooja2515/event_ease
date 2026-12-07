from fastapi import FastAPI, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from database import engine, Base
import models
from routers import auth, registrations, events
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
from dependencies import get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="EventEase",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

app.add_middleware(
    SessionMiddleware,
    secret_key="your-long-random-secret"
)

templates = Jinja2Templates(directory="templates")

app.include_router(auth.router)
app.include_router(registrations.router)
app.include_router(events.router)

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )

@app.get("/login")
def login_redirect():
    return RedirectResponse(url="/auth/login")

@app.get("/student-login")
def student_login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "message": None,
            "success": False,
            "login_role": "student"
        }
    )

@app.get("/admin-login")
def admin_login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "message": None,
            "success": False,
            "login_role": "admin"
        }
    )

@app.get("/student-dashboard")
def student_dashboard(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role !="student":
        request.session.clear()
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    return templates.TemplateResponse(
        request=request,
        name="student_dashboard.html",
        context={
            "user_name": user.name
        }
    )

@app.get("/admin-dashboard")
def admin_dashboard(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "admin":
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={
            "admin_name": user.name
        }
    )

@app.get("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse(
        url="/",
        status_code=303
    )

@app.get("/api")
def api_home():
    return {
        "message": "Welcome to EventEase API",
        "status": "Running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "database": "Connected"
    }

for route in app.routes:
    if hasattr(route, "path"):
        print(route.path, getattr(route, "methods", ""))

@app.get("/profile")
def student_profile(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "student":
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "user": user
        }
    )
