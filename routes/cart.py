from decimal import Decimal

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models.product import Product


cart_bp = Blueprint(
    "cart",
    __name__,
    url_prefix="/cart"
)


@cart_bp.app_context_processor
def inject_cart_count():
    cart = session.get("cart", {})

    cart_count = sum(
        int(quantity)
        for quantity in cart.values()
    )

    return {
        "cart_count": cart_count
    }


@cart_bp.route("/")
def index():
    cart_items, subtotal = get_cart_details()

    return render_template(
        "shop/cart.html",
        cart_items=cart_items,
        subtotal=subtotal
    )


@cart_bp.route(
    "/add/<int:product_id>",
    methods=["POST"]
)
def add(product_id):
    product = Product.query.filter_by(
        id=product_id,
        is_active=True
    ).first_or_404()

    try:
        quantity = int(
            request.form.get("quantity", "1")
        )
    except ValueError:
        quantity = 1

    quantity = max(quantity, 1)

    if product.stock < 1:
        flash(
            "Bu ürün şu anda stokta bulunmuyor.",
            "danger"
        )
        return redirect(
            url_for(
                "shop.product_detail",
                slug=product.slug
            )
        )

    cart = session.get("cart", {})

    product_key = str(product.id)

    current_quantity = int(
        cart.get(product_key, 0)
    )

    new_quantity = current_quantity + quantity

    if new_quantity > product.stock:
        new_quantity = product.stock

        flash(
            "Sepet miktarı mevcut stokla sınırlandırıldı.",
            "warning"
        )
    else:
        flash(
            "Ürün sepete eklendi.",
            "success"
        )

    cart[product_key] = new_quantity

    session["cart"] = cart
    session.modified = True

    return redirect(url_for("cart.index"))


@cart_bp.route(
    "/update/<int:product_id>",
    methods=["POST"]
)
def update(product_id):
    product = Product.query.filter_by(
        id=product_id,
        is_active=True
    ).first_or_404()

    try:
        quantity = int(
            request.form.get("quantity", "1")
        )
    except ValueError:
        quantity = 1

    cart = session.get("cart", {})
    product_key = str(product.id)

    if quantity <= 0:
        cart.pop(product_key, None)

        flash(
            "Ürün sepetten kaldırıldı.",
            "info"
        )
    else:
        cart[product_key] = min(
            quantity,
            product.stock
        )

        flash(
            "Sepet miktarı güncellendi.",
            "success"
        )

    session["cart"] = cart
    session.modified = True

    return redirect(url_for("cart.index"))


@cart_bp.route(
    "/remove/<int:product_id>",
    methods=["POST"]
)
def remove(product_id):
    cart = session.get("cart", {})

    cart.pop(
        str(product_id),
        None
    )

    session["cart"] = cart
    session.modified = True

    flash(
        "Ürün sepetten kaldırıldı.",
        "info"
    )

    return redirect(url_for("cart.index"))


@cart_bp.route(
    "/clear",
    methods=["POST"]
)
def clear():
    session.pop("cart", None)

    flash(
        "Sepet temizlendi.",
        "info"
    )

    return redirect(url_for("cart.index"))


def get_cart_details():
    cart = session.get("cart", {})

    if not cart:
        return [], Decimal("0.00")

    product_ids = []

    for product_id in cart:
        try:
            product_ids.append(
                int(product_id)
            )
        except ValueError:
            continue

    products = Product.query.filter(
        Product.id.in_(product_ids),
        Product.is_active.is_(True)
    ).all()

    products_by_id = {
        product.id: product
        for product in products
    }

    cart_items = []
    subtotal = Decimal("0.00")
    cleaned_cart = {}

    for product_id_text, quantity_value in cart.items():
        try:
            product_id = int(product_id_text)
            quantity = int(quantity_value)
        except (TypeError, ValueError):
            continue

        product = products_by_id.get(product_id)

        if product is None or quantity <= 0:
            continue

        quantity = min(
            quantity,
            product.stock
        )

        if quantity <= 0:
            continue

        line_total = (
            Decimal(product.price) * quantity
        )

        cleaned_cart[str(product.id)] = quantity

        cart_items.append(
            {
                "product": product,
                "quantity": quantity,
                "line_total": line_total
            }
        )

        subtotal += line_total

    if cleaned_cart != cart:
        session["cart"] = cleaned_cart
        session.modified = True

    return cart_items, subtotal