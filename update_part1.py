import os

def w(path, content):
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(content)
    print(f'  Updated {path}')

print('Part 1: Updating backend files...')

if os.path.exists('review_autopilot.db'):
    os.remove('review_autopilot.db')
    print('  Deleted review_autopilot.db')

w('models.py', '''from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(Integer, primary_key=True, autoincrement=True)
    business_name = Column(String, nullable=False)
    google_review_link = Column(String, default="")
    sms_template = Column(Text, default=(
        "Hi {customer_name}! Thanks for choosing {business_name}. "
        "We\\'d love your feedback - could you leave us a quick Google review? "
        "It only takes 30 seconds: {review_link}"
    ))
    twilio_number = Column(String, nullable=True)
    twilio_number_sid = Column(String, nullable=True)
    api_key = Column(String, unique=True, nullable=True, index=True)
    auto_send_sms = Column(Boolean, default=True)
    stripe_customer_id = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)
    plan = Column(String, default="trial")
    sms_sent_this_month = Column(Integer, default=0)
    sms_limit = Column(Integer, default=10)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    users = relationship("User", back_populates="tenant")
    customers = relationship("Customer", back_populates="tenant")
    reviews = relationship("Review", back_populates="tenant")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    tenant = relationship("Tenant", back_populates="users")


class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    note = Column(String, default="")
    review_requested = Column(Boolean, default=False)
    review_requested_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    tenant = relationship("Tenant", back_populates="customers")


class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    reviewer_name = Column(String, default="Anonymous")
    rating = Column(Integer, nullable=False)
    review_text = Column(Text, default="")
    ai_response = Column(Text, default="")
    responded = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    tenant = relationship("Tenant", back_populates="reviews")
''')

w('main.py', """from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import engine, Base
import models
from routes import customers, reviews, settings
from routes import auth as auth_routes
from routes import onboarding, billing, webhook

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Review Autopilot SaaS")

app.include_router(auth_routes.router)
app.include_router(onboarding.router)
app.include_router(billing.router)
app.include_router(customers.router)
app.include_router(reviews.router)
app.include_router(settings.router)
app.include_router(webhook.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_landing():
    return FileResponse("static/landing.html")


@app.get("/login")
def serve_login():
    return FileResponse("static/login.html")


@app.get("/dashboard")
def serve_dashboard():
    return FileResponse("static/index.html")
""")

w('routes/auth.py', '''import secrets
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
''')

w('routes/webhook.py', '''from datetime import datetime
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
''')

w('routes/settings.py', '''import secrets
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
''')

css_path = 'static/style.css'
if os.path.exists(css_path):
    with open(css_path, 'r', encoding='utf-8') as f:
        css = f.read()
    if '.hidden { display: none !important; }' not in css:
        css = css.replace(
            '*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }',
            '*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }\n.hidden { display: none !important; }'
        )
        with open(css_path, 'w', encoding='utf-8') as f:
            f.write(css)
        print('  Patched static/style.css')

print()
print('Part 1 done! Now run: python update_part2.py')
