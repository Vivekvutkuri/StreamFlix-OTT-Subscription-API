from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Subscription, Payment
from ..dependencies import require_admin

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users")
def users(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return [{"id": u.id, "name": u.name, "email": u.email, "role": u.role, "is_active": u.is_active}
            for u in db.query(User).all()]

@router.get("/subscriptions")
def subscriptions(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(Subscription).all()

@router.get("/payments")
def payments(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(Payment).order_by(Payment.created_at.desc()).all()

@router.get("/summary")
def summary(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return {"total_users": db.query(User).count(),
            "total_subscriptions": db.query(Subscription).count(),
            "successful_payments": db.query(Payment).filter(Payment.status == "success").count()}
