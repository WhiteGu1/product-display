from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.featured import FeaturedProduct
from app.models.product import Product, Category, ProductImage
from app.core.config import settings

router = APIRouter(prefix="/api/featured", tags=["精选商品"])

BASE_URL = f"http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}"

def image_url(filename):
    return f"{BASE_URL}/static/images/{filename}" if filename else ""

def build_product_out(p, db):
    images = db.query(ProductImage).filter(ProductImage.product_id == p.id).order_by(ProductImage.sort_order).all()
    cat = db.query(Category).filter(Category.id == p.category_id).first() if p.category_id else None
    return {
        "id": p.id, "name": p.name, "description": p.description,
        "price": p.price, "category_id": p.category_id,
        "cover_image": p.cover_image, "cover_url": image_url(p.cover_image),
        "is_visible": p.is_visible, "sort_order": p.sort_order,
        "created_at": p.created_at,
        "images": [{"id": i.id, "filename": i.filename, "sort_order": i.sort_order, "url": image_url(i.filename)} for i in images],
        "category_name": cat.name if cat else None,
    }

# 公开接口
@router.get("")
def get_featured(db: Session = Depends(get_db)):
    rows = db.query(FeaturedProduct).order_by(FeaturedProduct.sort_order).all()
    result = []
    for row in rows:
        p = db.query(Product).filter(Product.id == row.product_id, Product.is_visible == True).first()
        if p:
            result.append(build_product_out(p, db))
    return result

# 管理接口
@router.get("/admin")
def get_featured_admin(db: Session = Depends(get_db), _=Depends(get_current_user)):
    rows = db.query(FeaturedProduct).order_by(FeaturedProduct.sort_order).all()
    result = []
    for row in rows:
        p = db.query(Product).filter(Product.id == row.product_id).first()
        if p:
            out = build_product_out(p, db)
            out["featured_id"] = row.id
            out["featured_sort"] = row.sort_order
            result.append(out)
    return result

@router.post("")
def add_featured(product_id: int = Body(..., embed=True), db: Session = Depends(get_db), _=Depends(get_current_user)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Producto no encontrado")
    exists = db.query(FeaturedProduct).filter(FeaturedProduct.product_id == product_id).first()
    if exists:
        raise HTTPException(400, "El producto ya está en destacados")
    count = db.query(FeaturedProduct).count()
    db.add(FeaturedProduct(product_id=product_id, sort_order=count))
    db.commit()
    return {"message": "Agregado a destacados"}

@router.delete("/{featured_id}")
def remove_featured(featured_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    row = db.query(FeaturedProduct).filter(FeaturedProduct.id == featured_id).first()
    if not row:
        raise HTTPException(404, "No encontrado")
    db.delete(row)
    db.commit()
    return {"message": "Eliminado de destacados"}

@router.put("/reorder")
def reorder_featured(featured_ids: List[int] = Body(...), db: Session = Depends(get_db), _=Depends(get_current_user)):
    for idx, fid in enumerate(featured_ids):
        db.query(FeaturedProduct).filter(FeaturedProduct.id == fid).update({"sort_order": idx}, synchronize_session=False)
    db.commit()
    return {"message": "Orden guardado"}
