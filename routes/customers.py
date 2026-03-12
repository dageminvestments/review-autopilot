from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import Customer, Tenant, User
from services.sms_service import send_review_request
from auth import get_current_user

router = APIRouter(prefix="/api/customers", tags=["customers"])

class CustomerCreate(BaseModel):
    name: str
    phone: str
    note: str = ""

@router.get("")
def list_customers(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    customers = db.query(Customer).filter(
        Customer.tenant_id == current_user.tenant_id
    ).order_by(Customer.created_at.desc()).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "phone": c.phone,
            "note": c.note,
            "review_requested": c.review_requested,
            "review_requested_at": c.review_requested_at.isoformat() if c.review_requested_at else None,
            "created_at": c.created_at.isoformat(),
        }
        for c in customers
    ]

@router.post("")
def add_customer(data: CustomerCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    customer = Customer(
        tenant_id=current_user.tenant_id,
        name=data.name,
        phone=data.phone,
        note=data.note,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return {"id": customer.id, "name": customer.name, "phone": customer.phone}

@router.delete("/{customer_id}")
def delete_customer(customer_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.tenant_id == current_user.tenant_id,
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(customer)
    db.commit()
    return {"ok": True}

@router.post("/{customer_id}/send-request")
def send_request(customer_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant.twilio_number:
        return {"success": False, "error": "No phone number provisioned yet."}
    if tenant.sms_sent_this_month >= tenant.sms_limit:
        raise HTTPException(status_code=429, detail=f"SMS limit reached ({tenant.sms_limit}/month). Upgrade to send more.")
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.tenant_id == current_user.tenant_id,
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    result = send_review_request(
        customer_name=customer.name,
        phone=customer.phone,
        business_name=tenant.business_name or "our business",
        review_link=tenant.google_review_link,
        sms_template=tenant.sms_template,
        from_phone=tenant.twilio_number,
    )
    if result["success"]:
        customer.review_requested = True
        customer.review_requested_at = datetime.utcnow()
        tenant.sms_sent_this_month += 1
        db.commit()
    return result
