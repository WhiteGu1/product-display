import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Body
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.product import Product, ProductImage, Category
from app.schemas.schemas import ProductOut, ProductListOut

router = APIRouter(prefix="/api/products", tags=["商品"])

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "images")
BASE_URL = f"http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}"

def image_url(filename: str) -> str:
    return f"{BASE_URL}/static/images/{filename}" if filename else ""

def build_product_out(p: Product, db: Session) -> dict:
    images = db.query(ProductImage).filter(ProductImage.product_id == p.id).order_by(ProductImage.sort_order).all()
    cat = db.query(Category).filter(Category.id == p.category_id).first() if p.category_id else None
    imgs_out = [{"id": i.id, "filename": i.filename, "sort_order": i.sort_order, "url": image_url(i.filename)} for i in images]
    return {
        "id": p.id, "name": p.name, "description": p.description,
        "price": p.price, "category_id": p.category_id,
        "cover_image": p.cover_image, "cover_url": image_url(p.cover_image),
        "is_visible": p.is_visible, "sort_order": p.sort_order,
        "created_at": p.created_at, "images": imgs_out,
        "category_name": cat.name if cat else None,
    }

# ---- 公开接口 ----
@router.get("", response_model=ProductListOut)
def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    category_id: Optional[int] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Product).filter(Product.is_visible == True)
    if category_id:
        q = q.filter(Product.category_id == category_id)
    if keyword:
        q = q.filter(Product.name.contains(keyword))
    total = q.count()
    items = q.order_by(Product.sort_order.desc(), Product.id.desc()).offset((page-1)*page_size).limit(page_size).all()
    return {"total": total, "items": [build_product_out(p, db) for p in items]}

@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == product_id, Product.is_visible == True).first()
    if not p:
        raise HTTPException(404, "商品不存在")
    return build_product_out(p, db)

# ---- 管理接口 ----
@router.get("/admin/all", response_model=ProductListOut)
def admin_list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    q = db.query(Product)
    if keyword:
        q = q.filter(Product.name.contains(keyword))
    total = q.count()
    items = q.order_by(Product.id.desc()).offset((page-1)*page_size).limit(page_size).all()
    return {"total": total, "items": [build_product_out(p, db) for p in items]}

@router.post("", response_model=ProductOut)
def create_product(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    price: Optional[str] = Form(None),
    category_id: Optional[int] = Form(None),
    is_visible: bool = Form(True),
    sort_order: int = Form(0),
    cover: Optional[UploadFile] = File(None),
    images: Optional[List[UploadFile]] = File(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    os.makedirs(STATIC_DIR, exist_ok=True)
    cover_filename = None
    if cover and cover.filename:
        ext = os.path.splitext(cover.filename)[1]
        cover_filename = f"{uuid.uuid4().hex}{ext}"
        with open(os.path.join(STATIC_DIR, cover_filename), "wb") as f:
            f.write(cover.file.read())
    p = Product(name=name, description=description, price=float(price) if price else None,
                category_id=category_id, is_visible=is_visible, sort_order=sort_order, cover_image=cover_filename)
    db.add(p)
    db.flush()
    if images:
        for idx, img in enumerate(images):
            if img and img.filename:
                ext = os.path.splitext(img.filename)[1]
                fn = f"{uuid.uuid4().hex}{ext}"
                with open(os.path.join(STATIC_DIR, fn), "wb") as f:
                    f.write(img.file.read())
                db.add(ProductImage(product_id=p.id, filename=fn, sort_order=idx))
    db.commit()
    db.refresh(p)
    return build_product_out(p, db)

@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    name: str = Form(...),
    description: Optional[str] = Form(None),
    price: Optional[str] = Form(None),
    category_id: Optional[int] = Form(None),
    is_visible: bool = Form(True),
    sort_order: int = Form(0),
    cover: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "商品不存在")
    p.name = name; p.description = description
    p.price = float(price) if price else None
    p.category_id = category_id; p.is_visible = is_visible; p.sort_order = sort_order
    if cover and cover.filename:
        os.makedirs(STATIC_DIR, exist_ok=True)
        ext = os.path.splitext(cover.filename)[1]
        fn = f"{uuid.uuid4().hex}{ext}"
        with open(os.path.join(STATIC_DIR, fn), "wb") as f:
            f.write(cover.file.read())
        p.cover_image = fn
    db.commit(); db.refresh(p)
    return build_product_out(p, db)

@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "商品不存在")
    db.delete(p); db.commit()
    return {"message": "已删除"}

# ---- 批量操作 ----
@router.post("/admin/batch-delete")
def batch_delete(ids: List[int] = Body(...), db: Session = Depends(get_db), _=Depends(get_current_user)):
    db.query(Product).filter(Product.id.in_(ids)).delete(synchronize_session=False)
    db.commit()
    return {"message": f"已删除 {len(ids)} 件商品"}

@router.post("/admin/batch-visibility")
def batch_visibility(
    ids: List[int] = Body(..., embed=True),
    is_visible: bool = Body(..., embed=True),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    db.query(Product).filter(Product.id.in_(ids)).update({"is_visible": is_visible}, synchronize_session=False)
    db.commit()
    action = "显示" if is_visible else "隐藏"
    return {"message": f"已{action} {len(ids)} 件商品"}

# ---- 图片管理 ----
@router.post("/{product_id}/images")
def add_product_image(
    product_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "商品不存在")
    os.makedirs(STATIC_DIR, exist_ok=True)
    ext = os.path.splitext(image.filename)[1]
    fn = f"{uuid.uuid4().hex}{ext}"
    with open(os.path.join(STATIC_DIR, fn), "wb") as f:
        f.write(image.file.read())
    count = db.query(ProductImage).filter(ProductImage.product_id == product_id).count()
    db.add(ProductImage(product_id=product_id, filename=fn, sort_order=count))
    db.commit()
    return {"filename": fn, "url": image_url(fn)}

@router.delete("/{product_id}/images/{image_id}")
def delete_product_image(product_id: int, image_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    img = db.query(ProductImage).filter(ProductImage.id == image_id, ProductImage.product_id == product_id).first()
    if not img:
        raise HTTPException(404, "图片不存在")
    filepath = os.path.join(STATIC_DIR, img.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.delete(img); db.commit()
    return {"message": "已删除"}

@router.put("/{product_id}/images/reorder")
def reorder_images(
    product_id: int,
    image_ids: List[int] = Body(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_user)
):
    """传入排序后的图片ID数组，更新 sort_order"""
    for idx, img_id in enumerate(image_ids):
        db.query(ProductImage).filter(
            ProductImage.id == img_id,
            ProductImage.product_id == product_id
        ).update({"sort_order": idx}, synchronize_session=False)
    db.commit()
    return {"message": "排序已保存"}
