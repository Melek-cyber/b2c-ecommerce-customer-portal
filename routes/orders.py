import secrets
from datetime import datetime
from decimal import Decimal

from flask import Blueprint, flash, redirect, render_template, session, url_for
from flask import request
from flask_login import current_user, login_required

from models import db
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from routes.cart import get_cart_details


orders_bp = Blueprint(
    "orders",
    __name__,
    url_prefix="/orders"
)


@orders_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart_items, subtotal = get_cart_details()

    if not cart_items:
        flash(
            "Sipariş oluşturmak için sepetinizde ürün bulunmalıdır.",
            "warning"
        )
        return redirect(url_for("cart.index"))

    shipping_fee = calculate_shipping_fee(
        subtotal
    )

    total_amount = subtotal + shipping_fee

    if request.method == "POST":
        return create_order(
            cart_items,
            subtotal,
            shipping_fee,
            total_amount
        )

    return render_template(
        "shop/checkout.html",
        cart_items=cart_items,
        subtotal=subtotal,
        shipping_fee=shipping_fee,
        total_amount=total_amount
    )


@orders_bp.route("/")
@login_required
def customer_orders():
    orders = (
        Order.query
        .filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return render_template(
        "customer/orders.html",
        orders=orders
    )


@orders_bp.route("/<string:order_number>")
@login_required
def order_detail(order_number):
    order = Order.query.filter_by(
        order_number=order_number,
        user_id=current_user.id
    ).first_or_404()

    return render_template(
        "customer/order_detail.html",
        order=order
    )


def create_order(
    cart_items,
    subtotal,
    shipping_fee,
    total_amount
):
    customer_name = request.form.get(
        "customer_name",
        ""
    ).strip()

    customer_phone = request.form.get(
        "customer_phone",
        ""
    ).strip()

    shipping_city = request.form.get(
        "shipping_city",
        ""
    ).strip()

    shipping_district = request.form.get(
        "shipping_district",
        ""
    ).strip()

    shipping_address = request.form.get(
        "shipping_address",
        ""
    ).strip()

    customer_note = request.form.get(
        "customer_note",
        ""
    ).strip()

    demo_payment_confirmed = (
        request.form.get("demo_payment_confirmed") == "on"
    )

    required_values = [
        customer_name,
        customer_phone,
        shipping_city,
        shipping_district,
        shipping_address
    ]

    if not all(required_values):
        flash(
            "Teslimat bilgilerini eksiksiz doldurun.",
            "danger"
        )
        return redirect(url_for("orders.checkout"))

    if len(customer_phone) < 10:
        flash(
            "Geçerli bir telefon numarası yazın.",
            "danger"
        )
        return redirect(url_for("orders.checkout"))

    if not demo_payment_confirmed:
        flash(
            "Demo ödeme onayını işaretlemelisiniz.",
            "danger"
        )
        return redirect(url_for("orders.checkout"))

    for item in cart_items:
        product = db.session.get(
            Product,
            item["product"].id
        )

        if (
            product is None
            or not product.is_active
            or product.stock < item["quantity"]
        ):
            flash(
                f"{item['product'].name} için yeterli stok bulunmuyor.",
                "danger"
            )
            return redirect(url_for("cart.index"))

    order = Order(
        order_number=generate_order_number(),
        user_id=current_user.id,
        status="pending",
        payment_status="demo_paid",
        subtotal=subtotal,
        shipping_fee=shipping_fee,
        total_amount=total_amount,
        customer_name=customer_name,
        customer_email=current_user.email,
        customer_phone=customer_phone,
        shipping_city=shipping_city,
        shipping_district=shipping_district,
        shipping_address=shipping_address,
        customer_note=customer_note or None
    )

    try:
        db.session.add(order)
        db.session.flush()

        for item in cart_items:
            product = db.session.get(
                Product,
                item["product"].id
            )

            quantity = item["quantity"]

            line_total = (
                Decimal(product.price) * quantity
            )

            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_sku=product.sku,
                quantity=quantity,
                unit_price=product.price,
                line_total=line_total
            )

            product.stock -= quantity

            db.session.add(order_item)

        db.session.commit()

    except Exception:
        db.session.rollback()

        flash(
            "Sipariş oluşturulurken bir hata meydana geldi.",
            "danger"
        )
        return redirect(url_for("orders.checkout"))

    session.pop("cart", None)
    session.modified = True

    flash(
        f"{order.order_number} numaralı siparişiniz oluşturuldu.",
        "success"
    )

    return redirect(
        url_for(
            "orders.order_detail",
            order_number=order.order_number
        )
    )


def calculate_shipping_fee(subtotal):
    free_shipping_limit = Decimal("1500.00")

    if subtotal >= free_shipping_limit:
        return Decimal("0.00")

    return Decimal("79.90")


def generate_order_number():
    while True:
        date_part = datetime.now().strftime(
            "%Y%m%d"
        )

        random_part = secrets.token_hex(
            3
        ).upper()

        order_number = (
            f"NS-{date_part}-{random_part}"
        )

        existing_order = Order.query.filter_by(
            order_number=order_number
        ).first()

        if existing_order is None:
            return order_number