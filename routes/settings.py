import secrets
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import Tenant, User
from auth import get_current_user

router = APIRouter(prefix="/api/settings", tags=["settings"])

DEFAULT_SMS_TEMPLATE = (
    "Hi {customer_name}! Thanks for choosing {business_name}. "
    "We'd love your feedback - could you leave us a quick Google review? "
    "It only takes 30 seconds: {review_link}"
)


class SettingsUpdate(BaseModel):
    business_name: str
    google_review_link: str
    sms_template: str = DEFAULT_SMS_TEMPLATE


@router.get("")
def get_settings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant:
        return {
            "business_name": "",
            "google_review_link": "",
            "sms_template": DEFAULT_SMS_TEMPLATE,
            "twilio_number": None,
            "plan": "trial",
            "sms_sent_this_month": 0,
            "sms_limit": 10,
            "api_key": None,
            "auto_send_sms": True,
        }
    return {
        "business_name": tenant.business_name,
        "google_review_link": tenant.google_review_link,
        "sms_template": tenant.sms_template,
        "twilio_number": tenant.twilio_number,
        "plan": tenant.plan,
        "sms_sent_this_month": tenant.sms_sent_this_month,
        "sms_limit": tenant.sms_limit,
        "api_key": tenant.api_key,
        "auto_send_sms": tenant.auto_send_sms,
    }


@router.put("")
def update_settings(data: SettingsUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant:
        return {"ok": False, "error": "Tenant not found"}
    tenant.business_name = data.business_name
    tenant.google_review_link = data.google_review_link
    tenant.sms_template = data.sms_template
    db.commit()
    return {"ok": True}


@router.post("/regenerate-api-key")
def regenerate_api_key(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant:
        return {"ok": False, "error": "Tenant not found"}
    tenant.api_key = f"ra_live_{secrets.token_hex(24)}"
    db.commit()
    return {"ok": True, "api_key": tenant.api_key}


@router.put("/auto-send")
def toggle_auto_send(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant:
        return {"ok": False, "error": "Tenant not found"}
    tenant.auto_send_sms = not tenant.auto_send_sms
    db.commit()
    return {"ok": True, "auto_send_sms": tenant.auto_send_sms}
