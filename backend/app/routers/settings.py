from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.setting import SiteSetting

router = APIRouter(prefix="/api/settings", tags=["站点设置"])

SETTING_KEYS = ["tiktok_url", "facebook_url", "instagram_url"]

@router.get("")
def get_settings(db: Session = Depends(get_db)):
    rows = db.query(SiteSetting).filter(SiteSetting.key.in_(SETTING_KEYS)).all()
    return {r.key: r.value for r in rows}

@router.put("")
def save_settings(data: Dict[str, str], db: Session = Depends(get_db), _=Depends(get_current_user)):
    for key in SETTING_KEYS:
        if key in data:
            row = db.query(SiteSetting).filter(SiteSetting.key == key).first()
            if row:
                row.value = data[key] or None
            else:
                db.add(SiteSetting(key=key, value=data[key] or None))
    db.commit()
    return {"message": "保存成功"}
