from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

import models
from dependencies import get_db
from schemas import UserCreate
from auth_utils import hash_password
from datetime import datetime

router = APIRouter(tags=["Registration"])

templates = Jinja2Templates(directory="templates")

@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={
            "message": None,
            "success": False
        }
    )

@router.post("/register")
def register_form(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    existing_user = db.query(models.User).filter(
        models.User.email == email
    ).first()
    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={
                "message": "Email already registered. Please use another email.",
                "success": False
            },
            status_code=400
        )
    hashed_password = hash_password(password)
    new_user = models.User(
        name=name,
        email=email,
        password=hashed_password
    )
    db.add(new_user)
    db.commit()
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={
            "message": "Registration successful! You can now login.",
            "success": True
        }
    )

@router.post("/auth/register")
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    hashed_password = hash_password(user.password)
    new_user = models.User(
        name=user.name,
        email=user.email,
        password=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "message": "User registered successfully",
        "user_id": new_user.id,
        "name": new_user.name,
        "email": new_user.email
    }


@router.post("/events/{event_id}/register")
def register_for_event(
    event_id: int,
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
    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()
    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )
    if event.date.date() < datetime.today().date():
        return RedirectResponse(
            url="/events?error=past_event",
            status_code=303
        )
    existing_registration = db.query(
        models.Registration
    ).filter(
        models.Registration.user_id == user_id,
        models.Registration.event_id == event_id
    ).first()
    if existing_registration:
        return RedirectResponse(
            url="/events?error=already_registered",
            status_code=303
        )
    registered_count = db.query(
        models.Registration
    ).filter(
        models.Registration.event_id == event_id
    ).count()
    if registered_count >= event.capacity:
        return RedirectResponse(
            url="/events?error=event_full",
            status_code=303
        )
    new_registration = models.Registration(
        user_id=user_id,
        event_id=event_id
    )
    db.add(new_registration)
    db.commit()
    return RedirectResponse(
        url="/my-registrations",
        status_code=303
    )

@router.get("/my-registrations")
def my_registrations(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/auth/login", status_code=303)
    registrations = db.query(models.Registration).filter(
        models.Registration.user_id == user_id
    ).all()
    return templates.TemplateResponse(
        request=request,
        name="my_registrations.html",
        context={
            "registrations": registrations
        }
    )

@router.get("/admin/registrations")
def admin_registrations(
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
    registrations = db.query(
        models.Registration
    ).order_by(
        models.Registration.registered_at.desc()
    ).all()
    return templates.TemplateResponse(
        request=request,
        name="admin_registrations.html",
        context={
            "registrations": registrations
        }
    )