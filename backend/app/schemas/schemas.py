from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# ---- Category ----
class CategoryBase(BaseModel):
    name: str
    sort_order: int = 0

class CategoryCreate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    id: int
    class Config:
        from_attributes = True

# ---- Product Image ----
class ProductImageOut(BaseModel):
    id: int
    filename: str
    sort_order: int
    url: str = ""
    class Config:
        from_attributes = True

# ---- Product ----
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: Optional[Decimal] = None
    category_id: Optional[int] = None
    is_visible: bool = True
    sort_order: int = 0

class ProductCreate(ProductBase):
    pass

class ProductUpdate(ProductBase):
    pass

class ProductOut(ProductBase):
    id: int
    cover_image: Optional[str] = None
    cover_url: str = ""
    images: List[ProductImageOut] = []
    category_name: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class ProductListOut(BaseModel):
    total: int
    items: List[ProductOut]

# ---- Auth ----
class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
