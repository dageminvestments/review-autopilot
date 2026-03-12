from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import User, Tenant
from auth import get_current_user
from services.twilio_provisioning import provision_phone_number, release_phone_number

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])

class ReprovisionRequest(BaseModel):
    area_code: str = ""

@router.get("/status")
def onboarding_status(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    return {
        "has_phone_number": bool(tenant.twilio_number),
        "has_google_link": bool(tenant.google_review_link),
        "phone_number": tenant.twilio_number,
        "plan": tenant.plan,
        "sms_sent_this_month": tenant.sms_sent_this_month,
        "sms_limit": tenant.sms_limit,
        "complete": bool(tenant.twilio_number and tenant.google_review_link),
    }

@router.post("/provision-number")
def provision_number(data: ReprovisionRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if tenant.twilio_number_sid:
        release_phone_number(tenant.twilio_number_sid)
        tenant.twilio_number = None
        tenant.twilio_number_sid = None
        db.commit()
    area_code = data.area_code.strip() if data.area_code else None
    result = provision_phone_number(area_code)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    tenant.twilio_number = result["phone_number"]
    tenant.twilio_number_sid = result["sid"]
    db.commit()
    return {"phone_number": tenant.twilio_number}
