from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os
from pathlib import Path

from backend.database import SessionLocal, engine
from backend.models import Base, User, Exhibition
from backend.auth import get_current_user, create_access_token
from backend.scraper import scrape_all

Base.metadata.create_all(bind=engine)

app = FastAPI(title="醫療照護展覽公告系統")

# Serve frontend
import os
# Try multiple possible locations
possible = [
    Path("frontend"),
    Path("./frontend"),
    Path(__file__).resolve().parent.parent / "frontend",
    Path("/opt/render/project/src/frontend"),
]
FRONTEND_DIR = next((p for p in possible if p.exists() and (p / "index.html").exists()), None)

if FRONTEND_DIR:
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
    print(f"Frontend found at: {FRONTEND_DIR}")
else:
    print("Frontend directory not found. Tried:", [str(p) for p in possible])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    if FRONTEND_DIR and (FRONTEND_DIR / "index.html").exists():
        return FileResponse(str(FRONTEND_DIR / "index.html"))
    return {"message": "Frontend not found", "tried": [str(p) for p in possible]}

from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/api/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not user.check_password(data.password):
        raise HTTPException(status_code=401, detail="帳號或密碼錯誤")
    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer", "is_admin": user.is_admin}

@app.get("/api/exhibitions")
def list_exhibitions(
    category: str = None,
    location: str = None,
    q: str = None,
    db: Session = Depends(get_db)
):
    query = db.query(Exhibition)
    if category:
        query = query.filter(Exhibition.category == category)
    if location:
        query = query.filter(Exhibition.location.contains(location))
    if q:
        query = query.filter(Exhibition.title.contains(q))
    return query.order_by(Exhibition.start_date.desc()).all()

class UrlRequest(BaseModel):
    url: str

@app.post("/api/import-url")
def import_from_url(data: UrlRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403)
    # Reuse scraper logic
    from backend.scraper import scrape_all
    results = scrape_all()  # For now scrape both sources; can be improved later
    added = 0
    for item in results:
        if not db.query(Exhibition).filter(Exhibition.title == item.get("title")).first():
            ex = Exhibition(**item)
            db.add(ex)
            added += 1
    db.commit()
    return {"added": added, "message": "已從官網抓取最新資料"}
def import_exhibitions(items: list, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403)
    added = 0
    for item in items:
        if not db.query(Exhibition).filter(Exhibition.title == item.get("title")).first():
            ex = Exhibition(
                title=item.get("title"),
                start_date=item.get("start_date"),
                end_date=item.get("end_date"),
                location=item.get("location"),
                category=item.get("category", "智慧醫療"),
                source=item.get("source", "手動"),
                url=item.get("url", "")
            )
            db.add(ex)
            added += 1
    db.commit()
    return {"added": added}

@app.post("/api/scrape")
def trigger_scrape(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理員權限")
    results = scrape_all()
    added = 0
    for data in results:
        if not db.query(Exhibition).filter(Exhibition.title == data["title"]).first():
            ex = Exhibition(**data)
            db.add(ex)
            added += 1
    db.commit()
    return {"added": added, "total": len(results)}

# Auto scrape on startup
def auto_update_exhibitions(db):
    try:
        results = scrape_all()
        added = 0
        for data in results:
            if not db.query(Exhibition).filter(Exhibition.title == data["title"]).first():
                ex = Exhibition(**data)
                db.add(ex)
                added += 1
        db.commit()
        print(f"[Auto] Added {added} exhibitions")
    except Exception as e:
        print("[Auto] Error:", e)

@app.on_event("startup")
def startup():
    db = SessionLocal()
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(username="admin", is_admin=True)
        admin.set_password("admin123")
        db.add(admin)
        db.commit()
    auto_update_exhibitions(db)
    db.close()
