from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Float, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column
from utils.db import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="customer")  # 'business' or 'customer'
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    business_profile = relationship("BusinessProfile", back_populates="owner", uselist=False)

class BusinessProfile(Base):
    __tablename__ = "business_profiles"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), default="")
    timezone: Mapped[str] = mapped_column(String(100), default="UTC")

    owner = relationship("User", back_populates="business_profile")
    services = relationship("Service", back_populates="business", cascade="all, delete-orphan")
    availability = relationship("Availability", back_populates="business", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="business")

class Service(Base):
    __tablename__ = "services"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business_profiles.id"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    business = relationship("BusinessProfile", back_populates="services")

class Availability(Base):
    __tablename__ = "availability"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business_profiles.id"), index=True)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)  # 0=Mon ... 6=Sun
    start_time: Mapped[str] = mapped_column(String(5), nullable=False) # '09:00'
    end_time: Mapped[str] = mapped_column(String(5), nullable=False)   # '17:00'

    __table_args__ = (UniqueConstraint('business_id','day_of_week','start_time','end_time', name='uq_availability_block'),)

    business = relationship("BusinessProfile", back_populates="availability")

class Appointment(Base):
    __tablename__ = "appointments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business_profiles.id"), index=True)
    service_id: Mapped[int] = mapped_column(Integer, ForeignKey("services.id"), index=True)
    customer_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), index=True)
    start_utc: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_utc: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="booked")  # booked|confirmed|canceled
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    business = relationship("BusinessProfile", back_populates="appointments")
    service = relationship("Service")
    customer = relationship("User")

class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    price_monthly: Mapped[float] = mapped_column(Float, default=0.0)
    appointment_limit: Mapped[int] = mapped_column(Integer, default=20)  # 0 for unlimited

class Subscription(Base):
    __tablename__ = "subscriptions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business_profiles.id"), unique=True)
    plan_id: Mapped[int] = mapped_column(Integer, ForeignKey("subscription_plans.id"))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    plan = relationship("SubscriptionPlan")
    business = relationship("BusinessProfile")

