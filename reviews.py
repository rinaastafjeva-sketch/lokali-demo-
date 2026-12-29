from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Activity, Review
from app.schemas import ModerateIn

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("/{review_id}/moderate")
def moderate_review(
    review_id: int,
    payload: ModerateIn,
    db: Session = Depends(get_db),
):
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")

    new_status = payload.status
    if new_status not in ("approved", "hidden", "pending"):
        raise HTTPException(status_code=400, detail="Недопустимый статус")

    old_status = review.status
    review.status = new_status

    place = review.place
    if place:
        if old_status == "approved" and new_status != "approved":
            place.reviews_count = max(0, (place.reviews_count or 0) - 1)
        elif old_status != "approved" and new_status == "approved":
            place.reviews_count = (place.reviews_count or 0) + 1

    action = "скрыт" if new_status == "hidden" else "одобрен"
    db.add(Activity(
        date_str=datetime.utcnow().strftime("%d.%m"),
        text=f"Отзыв от {review.author_name} {action}",
    ))

    db.commit()
    db.refresh(review)

    return {
        "id": review.id,
        "placeId": review.place_id,
        "author": review.author_name,
        "text": review.text,
        "status": review.status,
    }