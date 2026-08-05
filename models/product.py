from datetime import datetime
from decimal import Decimal

from models import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(160),
        nullable=False,
        index=True
    )

    slug = db.Column(
        db.String(180),
        unique=True,
        nullable=False,
        index=True
    )

    sku = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        index=True
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    stock = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    image_url = db.Column(
        db.String(500)
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    is_featured = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False,
        index=True
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    category = db.relationship(
        "Category",
        back_populates="products"
    )

    order_items = db.relationship(
        "OrderItem",
        back_populates="product"
    )

    @property
    def is_in_stock(self):
        return self.is_active and self.stock > 0

    @property
    def formatted_price(self):
        return f"{Decimal(self.price):,.2f} TL"

    def __repr__(self):
        return f"<Product {self.name}>"