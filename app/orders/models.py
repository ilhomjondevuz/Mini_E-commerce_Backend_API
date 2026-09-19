import enum
import uuid

from sqlalchemy import Column, String, func, ForeignKey, Integer, DateTime
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship

from app.db.database import Base
from app.coupons.models import Coupon
from app.payments.models import ShippingAddress, Payment
from app.products.models import Product


class OrderProduct(Base):
    __tablename__ = "order_products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"))
    product = relationship(Product, back_populates="order_products")
    quantity = Column(Integer, default=1)
    order_id = Column(String(36), ForeignKey("orders.id"))
    order = relationship('Order', back_populates="order_products")
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"{self.product.name} - {self.quantity}"

class Statuses(enum.Enum):
    pending = "pending"
    paid = "paid"
    shipped = "shipped"
    declined = "declined"
    cancelled = "cancelled"

class PaymentStatuses(enum.Enum):
    unpaid = "unpaid"
    paid = "paid"
    refunded = "refunded"

class Order(Base):
    __tablename__ = "orders"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"))
    user = relationship('User', back_populates="orders")
    status = Column(SQLAlchemyEnum(Statuses), default=Statuses.pending, nullable=False)
    payment_status = Column(SQLAlchemyEnum(PaymentStatuses), default=PaymentStatuses.unpaid, nullable=False)
    shipping_address = relationship(ShippingAddress, back_populates="order")
    phone_number = Column(String(36), nullable=False)
    order_products = relationship(OrderProduct, back_populates="order")
    coupon_id = Column(String(36), ForeignKey("coupons.id"))
    coupon = relationship(Coupon, back_populates="orders")
    payment = relationship(Payment, back_populates="order")
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"Order: {self.user.username} - {self.status}"