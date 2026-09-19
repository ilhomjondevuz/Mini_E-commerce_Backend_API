import uuid
import enum
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import Column, Integer, DECIMAL, String, DateTime, Boolean, func, ColumnElement
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship

from app.db.database import Base


class DiscountType(enum.Enum):
    percent = "percent"
    fixed = "fixed"

class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(20))
    discount_type = Column(SQLAlchemyEnum(DiscountType, name="discount_type"), nullable=False, default=DiscountType.fixed)
    discount_amount = Column(DECIMAL(9, 2), nullable=False, default=0)
    min_order_amount = Column(DECIMAL(9, 2), nullable=False, default=0)
    usage_limit = Column(Integer, nullable=False, default=0)
    expiration_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    orders = relationship("Order", back_populates="coupon", cascade="all, delete-orphan")
    created_at = Column(DateTime, nullable=False, default=func.now())

    def __repr__(self):
        return f"Coupon code: {self.code}"

    @property
    def is_valid(self) -> Column[bool] | ColumnElement[bool]:
        return self.is_active and self.expiration_date > datetime.now(
            ZoneInfo("Asia/Tashkent")
        )