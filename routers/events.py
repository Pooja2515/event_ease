from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import date, datetime

import models
from dependencies import get_db

router = APIRouter(tags=["Events"])
templates = Jinja2Templates(directory="templates")

@router.get("/events")
def view_events(
    request: Request,
    db: Session = Depends(get_db)
):
    events = db.query(models.Event).filter(
        models.Event.date >= date.today()
    ).order_by(models.Event.date.asc()).all()
    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={
            "events": events
        }
    )

@router.get("/admin/add-event")
def add_event_page(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return templates.TemplateResponse(
        request=request,
        name="add_event.html",
        context={}
    )

@router.post("/admin/add-event")
def create_event(
    request: Request,
    title: str = Form(),
    description: str = Form(),
    date: date = Form(),
    location: str = Form(),
    capacity: int = Form(),
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    new_event = models.Event(
        title=title,
        description=description,
        date=date,
        location=location,
        capacity=capacity
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return RedirectResponse(
        url="/admin-dashboard",
        status_code=303
    )

@router.get("/admin/manage-events")
def manage_events(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    events = db.query(models.Event).all()
    return templates.TemplateResponse(
        request=request,
        name="manage_events.html",
        context={"events": events}
    )

@router.get("/admin/edit-event/{event_id}")
def edit_event_page(
    event_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()
    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )
    return templates.TemplateResponse(
        request=request,
        name="edit_event.html",
        context={"event": event}
    )

@router.post("/admin/edit-event/{event_id}")
def update_event(
    event_id: int,
    request: Request,
    title: str = Form(),
    description: str = Form(),
    date: str = Form(),
    location: str = Form(),
    capacity: int = Form(),
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    if not user or user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()
    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )
    event.title = title
    event.description = description
    event.date = datetime.strptime(date, "%Y-%m-%d")
    event.location = location
    event.capacity = capacity
    db.commit()
    return RedirectResponse(
        url="/admin/manage-events",
        status_code=303
    )

@router.post("/admin/delete-event/{event_id}")
def delete_event(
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
    if not user or user.role != "admin":
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )
    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()
    if not event:
        return RedirectResponse(
            url="/admin/manage-events",
            status_code=303
        )
    registration = db.query(models.Registration).filter(
        models.Registration.event_id == event_id
    ).first()
    if registration:
        return RedirectResponse(
            url="/admin/manage-events?error=registered",
            status_code=303
        )
    db.delete(event)
    db.commit()
    return RedirectResponse(
        url="/admin/manage-events",
        status_code=303
    )
