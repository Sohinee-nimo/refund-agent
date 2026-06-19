from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import enum

import os
_DB_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = f"sqlite:///{os.path.join(_DB_DIR, 'crm.db')}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class MembershipTier(str, enum.Enum):
    STANDARD = "standard"
    PREMIUM = "premium"


class OrderStatus(str, enum.Enum):
    DELIVERED = "delivered"
    SHIPPED = "shipped"
    PROCESSING = "processing"
    CANCELLED = "cancelled"


class RefundStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"
    ESCALATED = "escalated"


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    membership_tier = Column(String, default=MembershipTier.STANDARD)
    account_created = Column(String)  # ISO date string
    refund_count_last_12_months = Column(Integer, default=0)
    is_flagged = Column(Boolean, default=False)

    orders = relationship("Order", back_populates="customer")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    product_name = Column(String, nullable=False)
    product_category = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    order_date = Column(String)       # ISO date string
    delivery_date = Column(String)    # ISO date string
    status = Column(String, default=OrderStatus.DELIVERED)
    tracking_number = Column(String)
    is_delivered = Column(Boolean, default=True)

    customer = relationship("Customer", back_populates="orders")
    refund_requests = relationship("RefundRequest", back_populates="order")


class RefundRequest(Base):
    __tablename__ = "refund_requests"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    reason = Column(String, nullable=False)
    reason_category = Column(String, nullable=False)  # maps to policy valid/invalid reasons
    status = Column(String, default=RefundStatus.PENDING)
    item_condition = Column(String, default="original")  # original / damaged / missing_packaging
    has_proof = Column(Boolean, default=False)
    requested_at = Column(String)  # ISO datetime string
    resolved_at = Column(String, nullable=True)
    agent_notes = Column(String, nullable=True)
    refund_amount = Column(Float, nullable=True)

    order = relationship("Order", back_populates="refund_requests")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
