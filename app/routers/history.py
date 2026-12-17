from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import WatchHistory, Content, User
from ..schemas import HistoryCreate, HistoryOut
from ..dependencies import get_current_user

router = APIRouter(prefix="/history", tags=["Watch History"])

@router.get("", response_model=list[HistoryOut])
def list_history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(WatchHistory).filter(WatchHistory.user_id == user.id).order_by(WatchHistory.updated_at.desc()).all()

@router.post("", response_model=HistoryOut)
def save_progress(data: HistoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    content = db.query(Content).filter(Content.id == data.content_id, Content.is_active == True).first()
    if not content: raise HTTPException(404, "Content not found")
    row = db.query(WatchHistory).filter_by(user_id=user.id, content_id=content.id).first()
    if row: row.progress_minutes = data.progress_minutes
    else:
        row = WatchHistory(user_id=user.id, content_id=content.id, progress_minutes=data.progress_minutes)
        db.add(row)
    db.commit(); db.refresh(row)
    return row
