from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import Review, Tenant, User
from services.ai_service import generate_review_response
from auth import get_current_user

router = APIRouter(prefix="/api/reviews", tags=["reviews"])

class ReviewCreate(BaseModel):
    reviewer_name: str = "Anonymous"
    rating: int
    review_text: str = ""

@router.get("")
def list_reviews(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reviews = db.query(Review).filter(
        Review.tenant_id == current_user.tenant_id
    ).order_by(Review.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "reviewer_name": r.reviewer_name,
            "rating": r.rating,
            "review_text": r.review_text,
            "ai_response": r.ai_response,
            "responded": r.responded,
            "created_at": r.created_at.isoformat(),
        }
        for r in reviews
    ]

@router.post("")
def add_review(data: ReviewCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not 1 <= data.rating <= 5:
        raise HTTPException(status_code=400, detail="Rating must be 1-5")
    review = Review(
        tenant_id=current_user.tenant_id,
        reviewer_name=data.reviewer_name,
        rating=data.rating,
        review_text=data.review_text,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return {"id": review.id}

@router.post("/{review_id}/generate-response")
def generate_response(review_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.tenant_id == current_user.tenant_id,
    ).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    response_text = generate_review_response(
        business_name=tenant.business_name if tenant else "our business",
        reviewer_name=review.reviewer_name,
        rating=review.rating,
        review_text=review.review_text,
    )
    if not response_text:
        raise HTTPException(status_code=500, detail="Failed to generate response. Check ANTHROPIC_API_KEY.")
    review.ai_response = response_text
    db.commit()
    return {"response": response_text}

@router.post("/{review_id}/mark-responded")
def mark_responded(review_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.tenant_id == current_user.tenant_id,
    ).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    review.responded = True
    db.commit()
    return {"ok": True}

@router.delete("/{review_id}")
def delete_review(review_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.tenant_id == current_user.tenant_id,
    ).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    db.delete(review)
    db.commit()
    return {"ok": True}

@router.get("/stats")
def get_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reviews = db.query(Review).filter(Review.tenant_id == current_user.tenant_id).all()
    if not reviews:
        return {"total": 0, "average_rating": 0, "responded": 0, "pending": 0}
    total = len(reviews)
    avg = sum(r.rating for r in reviews) / total
    responded = sum(1 for r in reviews if r.responded)
    return {"total": total, "average_rating": round(avg, 1), "responded": responded, "pending": total - responded}
