from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ContentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content_type: str = Field(pattern="^(movie|series)$")
    genre: str
    language: str
    release_year: int = Field(ge=1888, le=2100)
    duration_minutes: int | None = Field(default=None, gt=0)
    description: str | None = None
    is_premium: bool = True

class ContentOut(ContentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool

class ContentUpdate(BaseModel):
    title: str | None = None
    content_type: str | None = Field(default=None, pattern="^(movie|series)$")
    genre: str | None = None
    language: str | None = None
    release_year: int | None = None
    duration_minutes: int | None = None
    description: str | None = None
    is_premium: bool | None = None
    is_active: bool | None = None

class PlanCreate(BaseModel):
    name: str
    duration_days: int = Field(gt=0)
    price: Decimal = Field(gt=0)
    quality: str

class PlanOut(PlanCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool

class SubscriptionCreate(BaseModel):
    plan_id: int
    payment_method: str = "UPI"

class SubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    plan_id: int
    start_date: date
    end_date: date
    status: str

class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    subscription_id: int
    amount: Decimal
    payment_method: str
    transaction_reference: str
    status: str
    created_at: datetime

class WatchlistCreate(BaseModel):
    content_id: int

class HistoryCreate(BaseModel):
    content_id: int
    progress_minutes: int = Field(ge=0)

class HistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    content_id: int
    progress_minutes: int
    updated_at: datetime
