from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request
from sqlalchemy import or_

from models.category import Category
from models.product import Product


shop_bp = Blueprint(
    "shop",
    __name__,
    url_prefix="/products"
)


@shop_bp.route("/")
def index():
    search = request.args.get(
        "search",
        ""
    ).strip()

    category_id = request.args.get(
        "category",
        type=int
    )

    sort = request.args.get(
        "sort",
        "newest"
    )

    in_stock_only = (
        request.args.get("in_stock") == "1"
    )

    min_price = parse_decimal(
        request.args.get("min_price")
    )

    max_price = parse_decimal(
        request.args.get("max_price")
    )

    query = Product.query.filter(
        Product.is_active.is_(True),
        Product.category.has(is_active=True)
    )

    if search:
        query = query.filter(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%"),
                Product.sku.ilike(f"%{search}%")
            )
        )

    if category_id:
        query = query.filter(
            Product.category_id == category_id
        )

    if min_price is not None:
        query = query.filter(
            Product.price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Product.price <= max_price
        )

    if in_stock_only:
        query = query.filter(
            Product.stock > 0
        )

    if sort == "price_asc":
        query = query.order_by(
            Product.price.asc()
        )

    elif sort == "price_desc":
        query = query.order_by(
            Product.price.desc()
        )

    elif sort == "name_asc":
        query = query.order_by(
            Product.name.asc()
        )

    else:
        query = query.order_by(
            Product.created_at.desc()
        )

    products = query.all()

    categories = Category.query.filter_by(
        is_active=True
    ).order_by(Category.name.asc()).all()

    return render_template(
        "shop/index.html",
        products=products,
        categories=categories,
        search=search,
        selected_category=category_id,
        selected_sort=sort,
        min_price=request.args.get("min_price", ""),
        max_price=request.args.get("max_price", ""),
        in_stock_only=in_stock_only
    )


@shop_bp.route("/<string:slug>")
def product_detail(slug):
    product = Product.query.filter_by(
        slug=slug,
        is_active=True
    ).first_or_404()

    related_products = (
        Product.query
        .filter(
            Product.category_id == product.category_id,
            Product.id != product.id,
            Product.is_active.is_(True)
        )
        .limit(4)
        .all()
    )

    return render_template(
        "shop/product_detail.html",
        product=product,
        related_products=related_products
    )


def parse_decimal(value):
    if value is None or not value.strip():
        return None

    try:
        parsed_value = Decimal(
            value.replace(",", ".")
        )

        if parsed_value < 0:
            return None

        return parsed_value

    except (InvalidOperation, AttributeError):
        return None