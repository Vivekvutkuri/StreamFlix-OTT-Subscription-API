from datetime import date, timedelta
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Subscription, SubscriptionPlan, Payment, User
from ..schemas import SubscriptionCreate, SubscriptionOut, PaymentOut
from ..dependencies import get_current_user

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])

@router.post("", response_model=SubscriptionOut, status_code=201)
def purchase(data: SubscriptionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == data.plan_id, SubscriptionPlan.is_active == True).first()
    if not plan: raise HTTPException(404, "Active plan not found")
    today = date.today()
    current = db.query(Subscription).filter(Subscription.user_id == user.id, Subscription.status == "active", Subscription.end_date >= today).order_by(Subscription.end_date.desc()).first()
    start = current.end_date + timedelta(days=1) if current else today
    sub = Subscription(user_id=user.id, plan_id=plan.id, start_date=start,
                       end_date=start + timedelta(days=plan.duration_days - 1), status="active")
    db.add(sub); db.flush()
    # Demonstration-only simulated successful payment. Replace with verified gateway callbacks in production.
    payment = Payment(subscription_id=sub.id, amount=plan.price, payment_method=data.payment_method,
                      transaction_reference=f"DEMO-{uuid4().hex[:16].upper()}", status="success")
    db.add(payment); db.commit(); db.refresh(sub)
    return sub

@router.get("/my", response_model=list[SubscriptionOut])
def my_subscriptions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Subscription).filter(Subscription.user_id == user.id).order_by(Subscription.created_at.desc()).all()

@router.get("/my/payments", response_model=list[PaymentOut])
def my_payments(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (db.query(Payment).join(Subscription).filter(Subscription.user_id == user.id)
            .order_by(Payment.created_at.desc()).all())

@router.put("/{subscription_id}/cancel", response_model=SubscriptionOut)
def cancel(subscription_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sub = db.query(Subscription).filter(Subscription.id == subscription_id, Subscription.user_id == user.id).first()
    if not sub: raise HTTPException(404, "Subscription not found")
    if sub.status != "active": raise HTTPException(400, "Subscription is not active")
    sub.status = "cancelled"
    db.commit(); db.refresh(sub)
    return sub
