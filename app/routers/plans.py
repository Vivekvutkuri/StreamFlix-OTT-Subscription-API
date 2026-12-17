from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import SubscriptionPlan, User
from ..schemas import PlanCreate, PlanOut
from ..dependencies import require_admin

router = APIRouter(prefix="/plans", tags=["Subscription Plans"])

@router.get("", response_model=list[PlanOut])
def list_plans(db: Session = Depends(get_db)):
    return db.query(SubscriptionPlan).filter(SubscriptionPlan.is_active == True).all()

@router.post("", response_model=PlanOut, status_code=201)
def create_plan(data: PlanCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if db.query(SubscriptionPlan).filter(SubscriptionPlan.name == data.name).first():
        raise HTTPException(409, "Plan name already exists")
    plan = SubscriptionPlan(**data.model_dump())
    db.add(plan); db.commit(); db.refresh(plan)
    return plan
