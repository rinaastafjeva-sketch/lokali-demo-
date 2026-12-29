from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user_optional
from app.database import get_db
from app.models import Activity, Place, Review, User
from app.schemas import ModerateIn, ReviewIn

router = APIRouter(prefix="/places", tags=["places"])


def place_to_dict(p: Place) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "category": p.category,
        "categoryLabel": p.category_label,
        "description": p.description,
        "address": p.address,
        "lat": p.lat,
        "lng": p.lng,
        "gradient": p.gradient,
        "rating": p.rating,
        "reviewsCount": p.reviews_count,
        "status": p.status,
    }


def review_to_dict(r: Review) -> dict:
    return {
        "id": r.id,
        "placeId": r.place_id,
        "author": r.author_name,
        "text": r.text,
        "status": r.status,
    }


@router.get("")
def list_places(db: Session = Depends(get_db)):
    places = db.query(Place).order_by(Place.id).all()
    return [place_to_dict(p) for p in places]


@router.get("/{place_id}")
def get_place(place_id: int, db: Session = Depends(get_db)):
    place = db.get(Place, place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Заведение не найдено")

    place.views = (place.views or 0) + 1
    db.commit()
    db.refresh(place)

    return place_to_dict(place)


@router.get("/{place_id}/reviews")
def get_place_reviews(place_id: int, db: Session = Depends(get_db)):
    place = db.get(Place, place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Заведение не найдено")

    reviews = (
        db.query(Review)
        .filter(Review.place_id == place_id, Review.status != "hidden")
        .order_by(Review.id)
        .all()
    )
    return [review_to_dict(r) for r in reviews]


@router.post("/{place_id}/reviews")
def add_review(
    place_id: int,
    payload: ReviewIn,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user_optional),
):
    place = db.get(Place, place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Заведение не найдено")

    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Текст отзыва пуст")

    author_name = user.name if user else "Гость"
    review = Review(
        place_id=place_id,
        author_id=user.id if user else None,
        author_name=author_name,
        text=text,
        status="approved",
    )
    db.add(review)
    place.reviews_count = (place.reviews_count or 0) + 1

    db.add(Activity(
        date_str=datetime.utcnow().strftime("%d.%m"),
        text=f"Новый отзыв на «{place.name}»",
    ))

    db.commit()
    db.refresh(review)
    return review_to_dict(review)


@router.post("/{place_id}/moderate")
def moderate_place(
    place_id: int,
    payload: ModerateIn,
    db: Session = Depends(get_db),
):
    place = db.get(Place, place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Заведение не найдено")

    status = payload.status
    if status not in ("approved", "rejected", "pending"):
        raise HTTPException(status_code=400, detail="Недопустимый статус")

    place.status = status
    label = {"approved": "одобрено", "rejected": "отклонено", "pending": "на модерации"}[status]
    db.add(Activity(
        date_str=datetime.utcnow().strftime("%d.%m"),
        text=f"Заведение «{place.name}» {label}",
    ))
    db.commit()
    db.refresh(place)
    return place_to_dict(place)