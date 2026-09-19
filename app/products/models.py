import uuid

from sqlalchemy import Column, String, Text, Integer, DECIMAL, ForeignKey, Boolean, DateTime, func
from sqlalchemy.orm import relationship

from app.db.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    image = Column(String(255), nullable=True)
    products = relationship("Product", back_populates="category", cascade="all, delete-orphan")

    def __repr__(self):
        return "<Category %r>" % self.name

class Product(Base):
    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category_id = Column(String(36), ForeignKey("categories.id"), nullable=False)
    category = relationship("Category", back_populates="products")
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(DECIMAL(9, 2), nullable=False)
    discount_price = Column(DECIMAL(9, 2), nullable=True)
    in_stock = Column(Boolean, nullable=False, default=False)
    is_active = Column(Boolean, nullable=False, default=True)
    weight = Column(DECIMAL(5, 3), nullable=True)
    dimensions = Column(Text, nullable=True)
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="product", cascade="all, delete-orphan")
    order_products = relationship("OrderProduct", back_populates="product")
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Product {self.name}>"

class ProductImage(Base):
    __tablename__ = "product_images"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="images")
    image = Column(String(255), nullable=False)
    is_primary = Column(Boolean, nullable=False, default=True)
    sort_order = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Product {self.product.name} image>"