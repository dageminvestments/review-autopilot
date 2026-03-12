import secrets
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import User, Tenant
from auth import hash_password, verify_password, create_token, get_current_user
from services.twilio_provisioning import provision_phone_number

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: str
    password: str
    business_name: str
    google_review_link: str
    area_code: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email.lower()).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if len(data.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    if not data.business_name.strip():
        raise HTTPException(status_code=400, detail="Business name is required")
    tenant = Tenant(
        business_name=data.business_name.strip(),
        google_review_link=data.google_review_link.strip(),
        plan="trial",
        sms_limit=10,
        api_key=f"ra_live_{secrets.token_hex(24)}",
    )
    db.add(tenant)
    db.flush()
    user = User(
        email=data.email.lower(),
        password_hash=hash_password(data.password),
        tenant_id=tenant.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.refresh(tenant)
    area_code = data.area_code.strip() if data.area_code else None
    result = provision_phone_number(area_code)
    if result["success"]:
        tenant.twilio_number = result["phone_number"]
        tenant.twilio_number_sid = result["sid"]
        db.commit()
    token = create_token(user.id, tenant.id)
    return {
        "token": token,
        "business_name": tenant.business_name,
        "plan": tenant.plan,
        "twilio_number": tenant.twilio_number,
        "provisioned": result["success"],
        "provision_error": None if result["success"] else result.get("error"),
    }


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(user.id, user.tenant_id)
    return {
        "token": token,
        "business_name": user.tenant.business_name,
        "plan": user.tenant.plan,
        "twilio_number": user.tenant.twilio_number,
    }


@router.get("/me")
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = current_user.tenant
    return {
        "email": current_user.email,
        "business_name": tenant.business_name,
        "plan": tenant.plan,
        "twilio_number": tenant.twilio_number,
        "sms_sent_this_month": tenant.sms_sent_this_month,
        "sms_limit": tenant.sms_limit,
    }
