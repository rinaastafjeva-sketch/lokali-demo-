from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models  # noqa: F401
from app.seed import seed_database
from app.routers import auth, collections, places, reviews, stats

Base.metadata.create_all(bind=engine)
seed_database()

app = FastAPI(
    title="Локали API",
    description="Бэкенд платформы «Локали» — каталог малых локальных заведений.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(places.router, prefix="/api")
app.include_router(collections.router, prefix="/api")
app.include_router(reviews.router, prefix="/api")
app.include_router(stats.router, prefix="/api")


@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok"}