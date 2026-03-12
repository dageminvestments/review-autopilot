from datetime import datetime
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
        "We\'d love your feedback - could you leave us a quick Google review? "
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
