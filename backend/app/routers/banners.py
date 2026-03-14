import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.banner import Banner

router = APIRouter(prefix="/api/banners", tags=["广告图"])

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "images")
BASE_URL = f"http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}"

def banner_url(filename: str) -> str:
    return f"{BASE_URL}/static/images/{filename}" if filename else ""

def banner_out(b: Banner) -> dict:
    return {
        "id": b.id,
        "filename": b.filename,
        "url": banner_url(b.filename),
        "link_url": b.link_url,
        "sort_order": b.sort_order,
        "is_active": b.is_active,
        "created_at": b.created_at,
    }

# 公开接口 - 客户端获取启用的广告图
@router.get("")
def list_banners(db: Session = Depends(get_db)):
    banners = db.query(Banner).filter(Banner.is_active == True).order_by(Banner.sort_order, Banner.id).all()
    return [banner_out(b) for b in banners]

# 管理接口
@router.get("/admin/all")
def admin_list_banners(db: Session = Depends(get_db), _=Depends(get_current_user)):
    banners = db.query(Banner).order_by(Banner.sort_order, Banner.id).all()
    return [banner_out(b) for b in banners]

@router.post("")
def create_banner(
    image: UploadFile = File(...),
    link_url: Optional[str] = Form(None),
    sort_order: int = Form(0),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    os.makedirs(STATIC_DIR, exist_ok=True)
    ext = os.path.splitext(image.filename)[1]
    fn = f"banner_{uuid.uuid4().hex}{ext}"
    with open(os.path.join(STATIC_DIR, fn), "wb") as f:
        f.write(image.file.read())
    b = Banner(filename=fn, link_url=link_url, sort_order=sort_order)
    db.add(b)
    db.commit()
    db.refresh(b)
    return banner_out(b)

@router.put("/{banner_id}")
def update_banner(
    banner_id: int,
    link_url: Optional[str] = Form(None),
    sort_order: int = Form(0),
    is_active: bool = Form(True),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    b = db.query(Banner).filter(Banner.id == banner_id).first()
    if not b:
        raise HTTPException(404, "广告图不存在")
    b.link_url = link_url
    b.sort_order = sort_order
    b.is_active = is_active
    db.commit()
    db.refresh(b)
    return banner_out(b)

@router.delete("/{banner_id}")
def delete_banner(banner_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    b = db.query(Banner).filter(Banner.id == banner_id).first()
    if not b:
        raise HTTPException(404, "广告图不存在")
    filepath = os.path.join(STATIC_DIR, b.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.delete(b)
    db.commit()
    return {"message": "已删除"}
