from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os

from app.core.database import engine, Base
from app.routers import auth, products, categories, banners, settings, stats, featured

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sistema de Exhibición de Productos API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = os.path.join(os.path.dirname(__file__), "app", "static")
os.makedirs(os.path.join(static_dir, "images"), exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(categories.router)
app.include_router(banners.router)
app.include_router(settings.router)
app.include_router(stats.router)
app.include_router(featured.router)

@app.get("/")
def root():
    return {"message": "API del Sistema de Exhibición de Productos en funcionamiento", "docs": "/docs"}
