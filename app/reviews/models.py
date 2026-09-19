import uuid
import enum

from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime, func
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship

from app.db.database import Base


class Rating(enum.Enum):
    one = 1
    two = 2
    three = 3
    four = 4
    five = 5

class Review(Base):
    __tablename__ = "reviews"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"))
    product = relationship("Product", back_populates="reviews")
    user_id = Column(String(36), ForeignKey("users.id"))
    user = relationship("User", back_populates="reviews")
    comment = Column(Text, nullable=False)
    rating = Column(SQLAlchemyEnum(Rating), default=Rating.one)
    created_at = Column(DateTime, nullable=False, default=lambda: func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"{self.user.username} - {self.product.name}, rating: {self.rating}"