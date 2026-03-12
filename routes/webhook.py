from datetime import datetime
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
from database import SessionLocal
from models import Tenant, Customer
from services.sms_service import send_review_request

router = APIRouter(prefix="/api/webhook", tags=["webhook"])


class WebhookCustomer(BaseModel):
    name: str
    phone: str
    note: str = ""
    send_sms: Optional[bool] = None


def _get_tenant_by_api_key(api_key: str):
    db = SessionLocal()
    try:
        tenant = db.query(Tenant).filter(Tenant.api_key == api_key, Tenant.active == True).first()
        return tenant, db
    except Exception:
        db.close()
        raise


@router.post("/customer")
def webhook_add_customer(
    data: WebhookCustomer,
    x_api_key: str = Header(..., alias="X-API-Key"),
):
    tenant, db = _get_tenant_by_api_key(x_api_key)
    if not tenant:
        db.close()
        raise HTTPException(status_code=401, detail="Invalid API key")
    try:
        if not data.name.strip() or not data.phone.strip():
            raise HTTPException(status_code=400, detail="Name and phone are required")
        customer = Customer(
            tenant_id=tenant.id,
            name=data.name.strip(),
            phone=data.phone.strip(),
            note=data.note.strip() if data.note else "",
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)
        should_send = data.send_sms if data.send_sms is not None else tenant.auto_send_sms
        sms_result = None
        if should_send:
            if not tenant.twilio_number:
                sms_result = {"success": False, "error": "No phone number provisioned"}
            elif tenant.sms_sent_this_month >= tenant.sms_limit:
                sms_result = {"success": False, "error": "SMS limit reached"}
            elif not tenant.google_review_link:
                sms_result = {"success": False, "error": "Google review link not set"}
            else:
                sms_result = send_review_request(
                    customer_name=customer.name,
                    phone=customer.phone,
                    business_name=tenant.business_name or "our business",
                    review_link=tenant.google_review_link,
                    sms_template=tenant.sms_template,
                    from_phone=tenant.twilio_number,
                )
                if sms_result["success"]:
                    customer.review_requested = True
                    customer.review_requested_at = datetime.utcnow()
                    tenant.sms_sent_this_month += 1
                    db.commit()
        return {
            "success": True,
            "customer_id": customer.id,
            "sms_sent": sms_result["success"] if sms_result else False,
            "sms_error": sms_result.get("error") if sms_result and not sms_result["success"] else None,
        }
    finally:
        db.close()


@router.get("/test")
def webhook_test(x_api_key: str = Header(..., alias="X-API-Key")):
    tenant, db = _get_tenant_by_api_key(x_api_key)
    if not tenant:
        db.close()
        raise HTTPException(status_code=401, detail="Invalid API key")
    try:
        return {
            "success": True,
            "business_name": tenant.business_name,
            "plan": tenant.plan,
            "sms_sent_this_month": tenant.sms_sent_this_month,
            "sms_limit": tenant.sms_limit,
            "has_phone_number": bool(tenant.twilio_number),
            "auto_send_sms": tenant.auto_send_sms,
        }
    finally:
        db.close()
