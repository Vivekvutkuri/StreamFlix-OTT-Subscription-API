import os
from datetime import date
from fastapi import FastAPI
from .database import Base, engine, SessionLocal
from .models import SubscriptionPlan, User
from .security import hash_password
from .routers import auth, content, plans, subscriptions, watchlist, history, admin

app = FastAPI(
    title="StreamFlix OTT Subscription API",
    description="REST API for users, OTT content, subscriptions, simulated payments, watchlists and watch history.",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    # Seed sample plans when the plan table is empty.
    db = SessionLocal()
    try:
        if db.query(SubscriptionPlan).count() == 0:
            db.add_all([
                SubscriptionPlan(name="Basic", duration_days=30, price=149, quality="480p"),
                SubscriptionPlan(name="Standard", duration_days=90, price=399, quality="1080p"),
                SubscriptionPlan(name="Premium", duration_days=365, price=1499, quality="4K"),
            ])
            db.commit()
        # Optional first admin: set ADMIN_NAME, ADMIN_EMAIL and ADMIN_PASSWORD in environment.
        admin_email = os.getenv("ADMIN_EMAIL")
        admin_password = os.getenv("ADMIN_PASSWORD")
        if admin_email and admin_password and not db.query(User).filter(User.email == admin_email).first():
            db.add(User(name=os.getenv("ADMIN_NAME", "StreamFlix Admin"), email=admin_email,
                        hashed_password=hash_password(admin_password), role="admin"))
            db.commit()
    finally:
        db.close()

@app.get("/", tags=["Health"])
def home():
    return {"message": "Welcome to StreamFlix OTT API", "docs": "/docs", "redoc": "/redoc"}

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "date": date.today().isoformat()}

for router in (auth.router, content.router, plans.router, subscriptions.router,
               watchlist.router, history.router, admin.router):
    app.include_router(router)
