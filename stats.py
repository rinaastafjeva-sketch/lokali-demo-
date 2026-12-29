from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Activity, Place, Review, User

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
def get_stats(db: Session = Depends(get_db)):
    users_count = db.query(func.count(User.id)).scalar() or 0
    places_count = db.query(func.count(Place.id)).scalar() or 0
    reviews_count = db.query(func.count(Review.id)).scalar() or 0
    views_sum = db.query(func.coalesce(func.sum(Place.views), 0)).scalar() or 0

    activities = (
        db.query(Activity)
        .order_by(Activity.created_at.desc(), Activity.id.desc())
        .limit(10)
        .all()
    )

    return {
        "users": users_count,
        "places": places_count,
        "views": views_sum,
        "reviews": reviews_count,
        "activity": [{"date": a.date_str, "text": a.text} for a in activities],
    }