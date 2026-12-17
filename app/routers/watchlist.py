from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Watchlist, Content, User
from ..schemas import WatchlistCreate
from ..dependencies import get_current_user

router = APIRouter(prefix="/watchlist", tags=["Watchlist"])

@router.get("")
def list_watchlist(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Watchlist).filter(Watchlist.user_id == user.id).all()
    return [{"id": r.id, "content": {"id": r.content.id, "title": r.content.title,
            "genre": r.content.genre, "language": r.content.language}} for r in rows]

@router.post("", status_code=201)
def add(data: WatchlistCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    content = db.query(Content).filter(Content.id == data.content_id, Content.is_active == True).first()
    if not content: raise HTTPException(404, "Content not found")
    if db.query(Watchlist).filter_by(user_id=user.id, content_id=content.id).first():
        raise HTTPException(409, "Already in watchlist")
    row = Watchlist(user_id=user.id, content_id=content.id)
    db.add(row); db.commit(); db.refresh(row)
    return {"message": "Added to watchlist", "watchlist_id": row.id}

@router.delete("/{content_id}")
def remove(content_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.query(Watchlist).filter_by(user_id=user.id, content_id=content_id).first()
    if not row: raise HTTPException(404, "Watchlist item not found")
    db.delete(row); db.commit()
    return {"message": "Removed from watchlist"}
