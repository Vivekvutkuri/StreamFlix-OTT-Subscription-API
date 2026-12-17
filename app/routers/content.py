from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Content, User, Subscription
from ..schemas import ContentCreate, ContentOut, ContentUpdate
from ..dependencies import get_current_user, require_admin

router = APIRouter(prefix="/content", tags=["Content"])

@router.get("", response_model=list[ContentOut])
def list_content(search: str | None = None, genre: str | None = None,
                 language: str | None = None, content_type: str | None = None,
                 skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db)):
    q = db.query(Content).filter(Content.is_active == True)
    if search: q = q.filter(Content.title.ilike(f"%{search}%"))
    if genre: q = q.filter(Content.genre.ilike(f"%{genre}%"))
    if language: q = q.filter(Content.language.ilike(f"%{language}%"))
    if content_type: q = q.filter(Content.content_type == content_type)
    return q.offset(skip).limit(limit).all()

@router.get("/{content_id}", response_model=ContentOut)
def get_content(content_id: int, db: Session = Depends(get_db)):
    item = db.query(Content).filter(Content.id == content_id, Content.is_active == True).first()
    if not item: raise HTTPException(404, "Content not found")
    return item

@router.post("", response_model=ContentOut, status_code=201)
def create_content(data: ContentCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    item = Content(**data.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.put("/{content_id}", response_model=ContentOut)
def update_content(content_id: int, data: ContentUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    item = db.query(Content).filter(Content.id == content_id).first()
    if not item: raise HTTPException(404, "Content not found")
    for key, value in data.model_dump(exclude_unset=True).items(): setattr(item, key, value)
    db.commit(); db.refresh(item)
    return item

@router.delete("/{content_id}")
def delete_content(content_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    item = db.query(Content).filter(Content.id == content_id).first()
    if not item: raise HTTPException(404, "Content not found")
    item.is_active = False
    db.commit()
    return {"message": "Content deactivated"}
