import os
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import User, Tenant
from auth import get_current_user
from services.stripe_service import create_checkout_session, construct_webhook_event, PLANS

router = APIRouter(prefix="/api/billing", tags=["billing"])

class CheckoutRequest(BaseModel):
    plan: str

@router.get("/plans")
def get_plans():
    return [
        {"id": "starter", "name": "Starter", "price": 49, "sms_limit": 100, "description": "Perfect for small businesses"},
        {"id": "growth", "name": "Growth", "price": 99, "sms_limit": 500, "description": "For growing businesses"},
        {"id": "pro", "name": "Pro", "price": 199, "sms_limit": "Unlimited", "description": "For high-volume businesses"},
    ]

@router.post("/checkout")
def checkout(data: CheckoutRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.plan not in PLANS:
        raise HTTPException(status_code=400, detail="Invalid plan")
    base_url = os.getenv("APP_URL", "http://localhost:8000")
    try:
        url = create_checkout_session(
            tenant_id=current_user.tenant_id,
            email=current_user.email,
            plan=data.plan,
            success_url=f"{base_url}/dashboard?upgraded=1",
            cancel_url=f"{base_url}/dashboard",
        )
        return {"url": url}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    try:
        event = construct_webhook_event(payload, sig_header)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Webhook error: {str(e)}")
    if event.type == "checkout.session.completed":
        session = event.data.object
        tenant_id = int(session.metadata.get("tenant_id", 0))
        plan = session.metadata.get("plan", "")
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if tenant and plan in PLANS:
            tenant.plan = plan
            tenant.sms_limit = PLANS[plan]["sms_limit"]
            tenant.stripe_customer_id = session.customer
            tenant.stripe_subscription_id = session.subscription
            db.commit()
    elif event.type in ("customer.subscription.deleted", "customer.subscription.paused"):
        sub_id = event.data.object.id
        tenant = db.query(Tenant).filter(Tenant.stripe_subscription_id == sub_id).first()
        if tenant:
            tenant.plan = "trial"
            tenant.sms_limit = 10
            db.commit()
    return {"ok": True}
