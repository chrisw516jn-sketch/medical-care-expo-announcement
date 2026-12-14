from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel

from backend.database import SessionLocal, engine
from backend.models import Base, User, Exhibition
from backend.auth import get_current_user, create_access_token
from backend.scraper import scrape_all

Base.metadata.create_all(bind=engine)

app = FastAPI(title="醫療照護展覽公告系統")

# Embedded frontend
EMBEDDED_HTML = open(__file__).read().split('EMBEDDED_HTML_START')[1].split('EMBEDDED_HTML_END')[0] if False else '''<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>醫療照護展覽公告系統</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css">
<style>
body{background:#f8fafc}.topbar{background:#0f766e;color:#fff;height:64px;display:flex;align-items:center;padding:0 24px}
.sidebar{width:200px;background:#fff;height:calc(100vh - 64px);position:fixed;top:64px;border-right:1px solid #e2e8f0}
.sidebar a{display:flex;align-items:center;padding:14px 20px;color:#475569;text-decoration:none}
.sidebar a:hover,.sidebar a.active{background:#ccfbf1;color:#0f766e}
.main{margin-left:200px;padding:32px;margin-top:64px}
.expo-card{border:none;border-radius:16px;cursor:pointer;transition:transform .2s}
.expo-card:hover{transform:translateY(-4px);box-shadow:0 12px 24px rgba(0,0,0,.1)}
.modal-map{height:220px;border-radius:12px;overflow:hidden}
</style></head><body>
<div class="topbar"><h5 class="mb-0"><i class="bi bi-heart-pulse me-2"></i>醫療照護展覽公告系統</h5>
<div class="ms-auto"><button class="btn btn-outline-light btn-sm" onclick="logout()">登出</button></div></div>
<div class="sidebar">
<a href="#" class="active" onclick="showView('home')"><i class="bi bi-grid me-2"></i>首頁</a>
<a href="#" onclick="showView('list')"><i class="bi bi-collection me-2"></i>全部展覽</a>
<a href="#" onclick="showView('import')"><i class="bi bi-cloud-download me-2"></i>自動更新</a>
</div>
<div class="main">
<div id="view-home"><h4 class="mb-4">近期相關展覽</h4><div class="row g-4" id="home-cards"></div></div>
<div id="view-list" style="display:none"><h4 class="mb-4">全部展覽</h4>
<input id="q" class="form-control mb-3" placeholder="搜尋展覽名稱..." oninput="loadList()">
<div class="row g-4" id="list-cards"></div></div>
<div id="view-import" style="display:none"><h4>資料更新</h4>
<div class="card p-4" style="max-width:480px">
<p class="text-muted">系統會自動從官網抓取最新相關展覽。</p>
<button class="btn btn-success" onclick="doScrape()">立即重新抓取</button>
<div id="scrape-result" class="mt-3"></div></div></div>
<div id="view-login" style="display:none">
<div class="card mx-auto p-4 shadow-sm" style="max-width:400px;margin-top:100px;border-radius:16px">
<h4 class="mb-3 text-center">登入</h4>
<input id="username" class="form-control mb-2" placeholder="帳號">
<input id="password" type="password" class="form-control mb-3" placeholder="密碼">
<button class="btn btn-primary w-100" onclick="login()">登入</button>
<p class="text-muted small text-center mt-2">admin / admin123</p></div></div>
</div>
<div class="modal fade" id="detailModal" tabindex="-1"><div class="modal-dialog modal-lg">
<div class="modal-content" style="border-radius:16px">
<div class="modal-header"><h5 class="modal-title" id="modal-title"></h5>
<button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
<div class="modal-body"><div class="row">
<div class="col-md-6">
<p><strong>分類：</strong><span id="modal-category"></span></p>
<p><strong>日期：</strong><span id="modal-date"></span></p>
<p><strong>地點：</strong><span id="modal-location"></span></p>
<p><strong>地址：</strong><span id="modal-address"></span></p>
<p><strong>來源：</strong><span id="modal-source"></span></p>
<p id="modal-desc" class="text-muted"></p>
<a id="modal-url" href="#" target="_blank" class="btn btn-sm btn-outline-primary">官方網站</a>
</div>
<div class="col-md-6"><div class="modal-map" id="modal-map"></div></div>
</div><hr><h6>參展單位 / 相關資訊</h6>
<ul id="modal-exhibitors" class="list-group list-group-flush"></ul></div></div></div></div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
<script>
let token=localStorage.getItem("token"), allExhibitions=[];
function showView(v){document.querySelectorAll("[id^=view-]").forEach(el=>el.style.display="none");
document.getElementById("view-"+v).style.display="block";
document.querySelectorAll(".sidebar a").forEach(a=>a.classList.remove("active"));
if(event&&event.target)event.target.classList.add("active");
if(v==="home"||v==="list")loadExhibitions(v);}
async function login(){const res=await fetch("/api/login",{method:"POST",headers:{"Content-Type":"application/json"},
body:JSON.stringify({username:document.getElementById("username").value,password:document.getElementById("password").value})});
if(res.ok){const d=await res.json();localStorage.setItem("token",d.access_token);token=d.access_token;showView("home");}else alert("登入失敗");}
function renderCards(data,cid){const c=document.getElementById(cid);
if(!data.length){c.innerHTML='<div class="col-12 text-center text-muted py-5">目前沒有相關展覽</div>';return;}
c.innerHTML=data.map(e=>`<div class="col-md-6 col-lg-4"><div class="card expo-card h-100" onclick="showDetail(${e.id})"><div class="card-body">
<span class="badge mb-2" style="background:#0f766e">${e.category||"未分類"}</span>
<h5 class="card-title">${e.title}</h5>
<p class="text-muted small mb-1"><i class="bi bi-calendar-event"></i> ${e.start_date||""} ~ ${e.end_date||""}</p>
<p class="text-muted small mb-1"><i class="bi bi-geo-alt"></i> ${e.location||""}</p>
<p class="text-muted small mb-0"><i class="bi bi-link-45deg"></i> ${e.source||""}</p>
</div></div></div>`).join("");}
async function loadExhibitions(v){const res=await fetch("/api/exhibitions");allExhibitions=await res.json();
if(v==="home")renderCards(allExhibitions.slice(0,6),"home-cards");
else{const q=(document.getElementById("q")||{}).value?.toLowerCase()||"";renderCards(allExhibitions.filter(e=>e.title.toLowerCase().includes(q)),"list-cards");}}
async function loadList(){loadExhibitions("list");}
function showDetail(id){const e=allExhibitions.find(x=>x.id===id);if(!e)return;
document.getElementById("modal-title").textContent=e.title;
document.getElementById("modal-category").textContent=e.category||"";
document.getElementById("modal-date").textContent=(e.start_date||"")+" ~ "+(e.end_date||"");
document.getElementById("modal-location").textContent=e.location||"";
document.getElementById("modal-address").textContent=e.address||e.location||"";
document.getElementById("modal-source").textContent=e.source||"";
document.getElementById("modal-desc").textContent=e.description||"";
const u=document.getElementById("modal-url");if(e.url){u.href=e.url;u.style.display="inline-block";}else u.style.display="none";
const lat=e.lat||"25.0478",lng=e.lng||"121.5170";
document.getElementById("modal-map").innerHTML=`<iframe width="100%" height="220" frameborder="0" style="border:0;border-radius:12px" src="https://maps.google.com/maps?q=${lat},${lng}&z=15&output=embed"></iframe>`;
let exs=[];try{exs=JSON.parse(e.exhibitors||"[]");}catch(err){}
document.getElementById("modal-exhibitors").innerHTML=exs.length?exs.map(x=>`<li class="list-group-item">${x}</li>`).join(""):'<li class="list-group-item text-muted">詳細參展名單請至官網查詢</li>';
new bootstrap.Modal(document.getElementById("detailModal")).show();}
async function doScrape(){const res=await fetch("/api/scrape",{method:"POST",headers:{"Authorization":"Bearer "+token}});
const d=await res.json();document.getElementById("scrape-result").innerHTML=`<div class="alert alert-success">新增 ${d.added} 筆</div>`;loadExhibitions("home");}
function logout(){localStorage.removeItem("token");token=null;showView("login");}
if(token)showView("home");else showView("login");
</script></body></html>'''

@app.get("/", response_class=HTMLResponse)
def root():
    return HTMLResponse(content=EMBEDDED_HTML)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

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
def list_exhibitions(category: str = None, location: str = None, q: str = None, db: Session = Depends(get_db)):
    query = db.query(Exhibition)
    if category:
        query = query.filter(Exhibition.category == category)
    if location:
        query = query.filter(Exhibition.location.contains(location))
    if q:
        query = query.filter(Exhibition.title.contains(q))
    return query.order_by(Exhibition.start_date.desc()).all()

@app.post("/api/scrape")
def trigger_scrape(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403)
    results = scrape_all()
    added = 0
    for data in results:
        if not db.query(Exhibition).filter(Exhibition.title == data["title"]).first():
            db.add(Exhibition(**data))
            added += 1
    db.commit()
    return {"added": added, "total": len(results)}

def auto_update_exhibitions(db):
    try:
        results = scrape_all()
        added = 0
        for data in results:
            if not db.query(Exhibition).filter(Exhibition.title == data["title"]).first():
                db.add(Exhibition(**data))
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
