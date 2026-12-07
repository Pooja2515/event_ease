from fastapi import APIRouter, Depends, Form, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

import models
from dependencies import get_db
from auth_utils import verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])
templates = Jinja2Templates(directory="templates")

@router.get("/login")
def login_page(request: Request):
    login_role = request.query_params.get("role", "student")
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "message": None,
            "success": False,
            "login_role": login_role
        }
    )

@router.post("/login")
def login_form(
    request: Request,
    email: str = Form(),
    password: str = Form(),
    login_role: str = Form(),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.email == email
    ).first()
    if not user or not verify_password(password, user.password):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "message": "Invalid email or password",
                "success": False,
                "login_role": "student"
            },
            status_code=401
        )
    if user.role != login_role:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "message": f"This account is not registered as {login_role}. Please use the correct login page.",
                "success": False,
                "login_role": login_role
            },
            status_code=403
        )
    request.session["user_id"] = user.id
    if user.role == "admin":
        return RedirectResponse(
            url="/admin-dashboard",
            status_code=303
        )
    return RedirectResponse(
        url="/student-dashboard",
        status_code=303
    )

