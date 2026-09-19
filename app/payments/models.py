import enum
import uuid

from sqlalchemy import Column, String, ForeignKey, DECIMAL, func, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLAlchemyEnum

from app.db.database import Base


class ShippingAddress(Base):
    __tablename__ = "shipping_addresses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_id = Column(String(36), ForeignKey("orders.id"))
    order = relationship("Order", back_populates="shipping_address")
    user_id = Column(String(36), ForeignKey("users.id"))
    user = relationship("User", back_populates="shipping_addresses")
    recipient_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), nullable=False)
    region = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    street = Column(String(255), nullable=False)
    house_number = Column(String(20), nullable=True)
    apartment_number = Column(String(20), nullable=True)
    postal_code = Column(String(20), nullable=True)
    note = Column(String(255), nullable=True)  # "kuryerga qo'shimcha izoh" (masalan: domofon kodi)

    def __repr__(self):
        return f"<ShippingAddress order={self.order_id}>"

class Provider(enum.Enum):
    stripe = "stripe"
    payme = "payme"
    click = "click"

class PaymentStatus(enum.Enum):
    pending = "pending"
    success = "success"
    failed = "failed"
    refused = "refused"

class Payment(Base):
    __tablename__ = "payments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_id = Column(String(36), ForeignKey("orders.id"))
    order = relationship("Order", back_populates="payment")
    amount = Column(DECIMAL(10, 2), nullable=False)
    provider = Column(SQLAlchemyEnum(Provider), nullable=False)
    status = Column(SQLAlchemyEnum(PaymentStatus), nullable=False, default=PaymentStatus.pending)
    created_at = Column(DateTime, nullable=False, default=func.now())
    paid_at = Column(DateTime, nullable=True, default=func.now())

    def __repr__(self):
        return f"<Payment order={self.order_id}>"