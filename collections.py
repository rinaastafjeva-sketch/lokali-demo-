from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Collection
from app.schemas import CollectionIn

router = APIRouter(prefix="/collections", tags=["collections"])


def collection_to_dict(c: Collection) -> dict:
    return {
        "id": c.id,
        "title": c.title,
        "description": c.description,
        "placesCount": len(c.places),
        "gradient": c.gradient,
    }


@router.get("")
def list_collections(db: Session = Depends(get_db)):
    collections = db.query(Collection).order_by(Collection.id).all()
    return [collection_to_dict(c) for c in collections]


@router.post("")
def create_collection(payload: CollectionIn, db: Session = Depends(get_db)):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Название подборки пусто")

    c = Collection(
        title=title,
        description=payload.description.strip(),
        gradient="linear-gradient(135deg,#c8b89a,#8a7a5a)",
        is_official=True,
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return collection_to_dict(c)