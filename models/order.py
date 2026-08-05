from datetime import datetime
from decimal import Decimal

from models import db


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)

    order_number = db.Column(
        db.String(30),
        unique=True,
        nullable=False,
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="pending",
        index=True
    )

    payment_status = db.Column(
        db.String(30),
        nullable=False,
        default="demo_paid"
    )

    subtotal = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    shipping_fee = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    total_amount = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    customer_name = db.Column(
        db.String(120),
        nullable=False
    )

    customer_email = db.Column(
        db.String(120),
        nullable=False
    )

    customer_phone = db.Column(
        db.String(20),
        nullable=False
    )

    shipping_city = db.Column(
        db.String(80),
        nullable=False
    )

    shipping_district = db.Column(
        db.String(80),
        nullable=False
    )

    shipping_address = db.Column(
        db.Text,
        nullable=False
    )

    customer_note = db.Column(
        db.Text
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

    user = db.relationship(
        "User",
        backref=db.backref("orders", lazy=True)
    )

    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy=True
    )

    @property
    def formatted_total(self):
        return f"{Decimal(self.total_amount):,.2f} TL"

    def __repr__(self):
        return f"<Order {self.order_number}>"