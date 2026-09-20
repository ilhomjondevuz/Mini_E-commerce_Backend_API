import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, CheckConstraint, func, ForeignKey, Integer, Boolean
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship, mapped_column, Mapped

from app.db.database import Base
from app.orders.models import Order
from app.payments.models import ShippingAddress
from app.reviews.models import Review


class UserRole(str, enum.Enum):
    ORDINARY = "ordinary"
    MANAGER = "manager"
    ADMIN = "admin"


class AuthType(str, enum.Enum):
    EMAIL = "email"
    PHONE = "phone"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "(auth_type = 'email' AND email IS NOT NULL) OR "
            "(auth_type = 'phone' AND phone IS NOT NULL)",
            name="check_auth_type_matches_contact",
        ),
    )
    reset_code: Mapped[str | None] = mapped_column(String(6), nullable=True)
    reset_code_expires: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(20), nullable=False, unique=True)
    fullname = Column(String(50), nullable=True)
    email = Column(String(50), nullable=True, unique=True)
    phone = Column(String(50), nullable=True, unique=True)
    bio = Column(String(500), nullable=True)
    avatar = Column(String(500), nullable=True)
    role = Column(SQLAlchemyEnum(UserRole, name="user_role"), nullable=False, default=UserRole.ORDINARY)
    auth_type = Column(SQLAlchemyEnum(AuthType, name="auth_type"), nullable=False)
    password = Column(String(255), nullable=False)
    address = relationship('Address', back_populates="user", cascade="all, delete-orphan")
    reviews = relationship(Review, back_populates="user", cascade="all, delete-orphan")
    orders = relationship(Order, back_populates="user", cascade="all, delete-orphan")
    shipping_addresses = relationship(ShippingAddress, back_populates="user", cascade="all, delete-orphan")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<User {self.username}> auth type: {self.auth_type}"

class AddressType(str, enum.Enum):
    home = "home"
    work = "work"

class Address(Base):
    __tablename__ = "addresses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    user = relationship(User, back_populates="address")
    title = Column(SQLAlchemyEnum(AddressType, name="address_type"), nullable=False, default=AddressType.home)
    region = Column(String(50), nullable=False, unique=True)
    city = Column(String(50), nullable=False, unique=True)
    district = Column(String(50), nullable=False, unique=True)
    street = Column(String(50), nullable=False, unique=True)
    house_number = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_default = Column(Boolean, nullable=False, default=False)

    def __repr__(self):
        return f"{self.user.username} - {self.title}: {self.city}, {self.district}, {self.street}, {self.house_number}"