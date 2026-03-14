from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.product import Product, Category
from app.models.banner import Banner

router = APIRouter(prefix="/api/stats", tags=["统计"])

@router.get("")
def get_stats(db: Session = Depends(get_db), _=Depends(get_current_user)):
    total_products = db.query(func.count(Product.id)).scalar()
    visible_products = db.query(func.count(Product.id)).filter(Product.is_visible == True).scalar()
    hidden_products = total_products - visible_products
    total_categories = db.query(func.count(Category.id)).scalar()
    total_banners = db.query(func.count(Banner.id)).filter(Banner.is_active == True).scalar()

    week_ago = datetime.now() - timedelta(days=7)
    new_this_week = db.query(func.count(Product.id)).filter(Product.created_at >= week_ago).scalar()

    # 各分类商品数
    cat_stats = (
        db.query(Category.name, func.count(Product.id).label("count"))
        .outerjoin(Product, Product.category_id == Category.id)
        .group_by(Category.id, Category.name)
        .order_by(func.count(Product.id).desc())
        .all()
    )

    return {
        "total_products": total_products,
        "visible_products": visible_products,
        "hidden_products": hidden_products,
        "total_categories": total_categories,
        "total_banners": total_banners,
        "new_this_week": new_this_week,
        "category_stats": [{"name": c.name, "count": c.count} for c in cat_stats],
    }
