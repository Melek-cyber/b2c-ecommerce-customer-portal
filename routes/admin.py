import re
import unicodedata
from decimal import Decimal, InvalidOperation
from datetime import datetime
from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func, or_

from models import db
from models.category import Category
from models.order import Order
from models.product import Product
from models.user import User


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


def admin_required(view_function):
    @wraps(view_function)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not current_user.is_admin:
            flash(
                "Bu sayfaya erişim yetkiniz bulunmuyor.",
                "danger"
            )
            return redirect(url_for("home"))

        return view_function(*args, **kwargs)

    return wrapped_view


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@admin_bp.route("/")
@admin_required
def dashboard():
    valid_orders = Order.query.filter(
        Order.status != "cancelled"
    ).all()

    total_revenue = sum(
        (
            Decimal(order.total_amount)
            for order in valid_orders
        ),
        Decimal("0.00")
    )

    statistics = {
        "product_count": Product.query.count(),
        "active_product_count": Product.query.filter_by(
            is_active=True
        ).count(),
        "customer_count": User.query.filter_by(
            role="customer"
        ).count(),
        "order_count": Order.query.count(),
        "total_revenue": total_revenue
    }

    low_stock_products = (
        Product.query
        .filter(
            Product.is_active.is_(True),
            Product.stock <= 5
        )
        .order_by(Product.stock.asc())
        .limit(5)
        .all()
    )

    recent_orders = (
        Order.query
        .order_by(Order.created_at.desc())
        .limit(5)
        .all()
    )

    month_keys, month_labels = get_last_six_months()

    sales_by_month = {
        month_key: Decimal("0.00")
        for month_key in month_keys
    }

    for order in valid_orders:
        month_key = order.created_at.strftime(
            "%Y-%m"
        )

        if month_key in sales_by_month:
            sales_by_month[month_key] += Decimal(
                order.total_amount
            )

    sales_values = [
        float(sales_by_month[month_key])
        for month_key in month_keys
    ]

    order_status_results = (
        db.session.query(
            Order.status,
            func.count(Order.id)
        )
        .group_by(Order.status)
        .all()
    )

    status_names = {
        "pending": "Yeni Sipariş",
        "processing": "Hazırlanıyor",
        "shipped": "Kargoya Verildi",
        "delivered": "Teslim Edildi",
        "cancelled": "İptal Edildi"
    }

    status_counts = {
        status: count
        for status, count in order_status_results
    }

    status_order = [
        "pending",
        "processing",
        "shipped",
        "delivered",
        "cancelled"
    ]

    status_labels = [
        status_names[status]
        for status in status_order
        if status_counts.get(status, 0) > 0
    ]

    status_values = [
        status_counts[status]
        for status in status_order
        if status_counts.get(status, 0) > 0
    ]

    return render_template(
        "admin/dashboard.html",
        statistics=statistics,
        low_stock_products=low_stock_products,
        recent_orders=recent_orders,
        sales_labels=month_labels,
        sales_values=sales_values,
        status_labels=status_labels,
        status_values=status_values
    )

def get_last_six_months():
    turkish_months = [
        "Ocak",
        "Şubat",
        "Mart",
        "Nisan",
        "Mayıs",
        "Haziran",
        "Temmuz",
        "Ağustos",
        "Eylül",
        "Ekim",
        "Kasım",
        "Aralık"
    ]

    current_date = datetime.now()

    month_keys = []
    month_labels = []

    for month_difference in range(5, -1, -1):
        year = current_date.year
        month = current_date.month - month_difference

        while month <= 0:
            month += 12
            year -= 1

        month_keys.append(
            f"{year}-{month:02d}"
        )

        month_labels.append(
            f"{turkish_months[month - 1]} {year}"
        )

    return month_keys, month_labels


# --------------------------------------------------
# KATEGORİ YÖNETİMİ
# --------------------------------------------------

@admin_bp.route(
    "/categories",
    methods=["GET", "POST"]
)
@admin_required
def categories():
    if request.method == "POST":
        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        if not name:
            flash(
                "Kategori adı boş bırakılamaz.",
                "danger"
            )
            return redirect(url_for("admin.categories"))

        existing_category = Category.query.filter(
            func.lower(Category.name) == name.lower()
        ).first()

        if existing_category:
            flash(
                "Bu kategori zaten kayıtlı.",
                "danger"
            )
            return redirect(url_for("admin.categories"))

        category = Category(
            name=name,
            description=description or None
        )

        try:
            db.session.add(category)
            db.session.commit()

        except Exception:
            db.session.rollback()

            flash(
                "Kategori oluşturulurken bir hata meydana geldi.",
                "danger"
            )
            return redirect(url_for("admin.categories"))

        flash(
            "Kategori başarıyla oluşturuldu.",
            "success"
        )

        return redirect(url_for("admin.categories"))

    category_list = (
        Category.query
        .order_by(Category.name.asc())
        .all()
    )

    return render_template(
        "admin/categories.html",
        categories=category_list
    )


@admin_bp.route(
    "/categories/<int:category_id>/toggle",
    methods=["POST"]
)
@admin_required
def toggle_category(category_id):
    category = db.get_or_404(
        Category,
        category_id
    )

    category.is_active = not category.is_active
    db.session.commit()

    flash(
        "Kategori durumu güncellendi.",
        "success"
    )

    return redirect(url_for("admin.categories"))


@admin_bp.route(
    "/categories/<int:category_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_category(category_id):
    category = db.get_or_404(
        Category,
        category_id
    )

    if category.products:
        flash(
            "Bu kategoriye ait ürünler bulunduğu için kategori silinemez.",
            "danger"
        )
        return redirect(url_for("admin.categories"))

    try:
        db.session.delete(category)
        db.session.commit()

    except Exception:
        db.session.rollback()

        flash(
            "Kategori silinirken bir hata meydana geldi.",
            "danger"
        )
        return redirect(url_for("admin.categories"))

    flash(
        "Kategori başarıyla silindi.",
        "success"
    )

    return redirect(url_for("admin.categories"))


# --------------------------------------------------
# ÜRÜN YÖNETİMİ
# --------------------------------------------------

@admin_bp.route("/products")
@admin_required
def products():
    search = request.args.get(
        "search",
        ""
    ).strip()

    category_id = request.args.get(
        "category",
        type=int
    )

    query = Product.query

    if search:
        query = query.filter(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.sku.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )

    if category_id:
        query = query.filter(
            Product.category_id == category_id
        )

    product_list = query.order_by(
        Product.created_at.desc()
    ).all()

    category_list = Category.query.order_by(
        Category.name.asc()
    ).all()

    return render_template(
        "admin/products.html",
        products=product_list,
        categories=category_list,
        search=search,
        selected_category=category_id
    )


@admin_bp.route(
    "/products/add",
    methods=["GET", "POST"]
)
@admin_required
def add_product():
    categories = (
        Category.query
        .filter_by(is_active=True)
        .order_by(Category.name.asc())
        .all()
    )

    if not categories:
        flash(
            "Ürün eklemeden önce aktif bir kategori oluşturmalısınız.",
            "warning"
        )
        return redirect(url_for("admin.categories"))

    if request.method == "POST":
        return save_product()

    return render_template(
        "admin/product_form.html",
        product=None,
        categories=categories,
        page_title="Yeni Ürün Ekle"
    )


@admin_bp.route(
    "/products/<int:product_id>/edit",
    methods=["GET", "POST"]
)
@admin_required
def edit_product(product_id):
    product = db.get_or_404(
        Product,
        product_id
    )

    categories = Category.query.order_by(
        Category.name.asc()
    ).all()

    if request.method == "POST":
        return save_product(product)

    return render_template(
        "admin/product_form.html",
        product=product,
        categories=categories,
        page_title="Ürünü Düzenle"
    )


@admin_bp.route(
    "/products/<int:product_id>/toggle",
    methods=["POST"]
)
@admin_required
def toggle_product(product_id):
    product = db.get_or_404(
        Product,
        product_id
    )

    product.is_active = not product.is_active
    db.session.commit()

    flash(
        "Ürün durumu başarıyla güncellendi.",
        "success"
    )

    return redirect(url_for("admin.products"))


@admin_bp.route(
    "/products/<int:product_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_product(product_id):
    product = db.get_or_404(
        Product,
        product_id
    )

    if product.order_items:
        flash(
            "Sipariş geçmişi bulunan ürün silinemez. "
            "Bunun yerine ürünü pasifleştirebilirsiniz.",
            "danger"
        )
        return redirect(url_for("admin.products"))

    try:
        db.session.delete(product)
        db.session.commit()

    except Exception:
        db.session.rollback()

        flash(
            "Ürün silinirken bir hata meydana geldi.",
            "danger"
        )
        return redirect(url_for("admin.products"))

    flash(
        "Ürün başarıyla silindi.",
        "success"
    )

    return redirect(url_for("admin.products"))


def save_product(product=None):
    name = request.form.get(
        "name",
        ""
    ).strip()

    sku = request.form.get(
        "sku",
        ""
    ).strip().upper()

    description = request.form.get(
        "description",
        ""
    ).strip()

    image_url = request.form.get(
        "image_url",
        ""
    ).strip()

    category_id = request.form.get(
        "category_id",
        type=int
    )

    is_featured = (
        request.form.get("is_featured") == "on"
    )

    if not name or not sku or not description or not category_id:
        flash(
            "Lütfen zorunlu alanları eksiksiz doldurun.",
            "danger"
        )
        return redirect(request.url)

    category = db.session.get(
        Category,
        category_id
    )

    if category is None:
        flash(
            "Seçilen kategori bulunamadı.",
            "danger"
        )
        return redirect(request.url)

    existing_sku = Product.query.filter_by(
        sku=sku
    ).first()

    if existing_sku and (
        product is None or existing_sku.id != product.id
    ):
        flash(
            "Bu SKU kodu başka bir üründe kullanılıyor.",
            "danger"
        )
        return redirect(request.url)

    try:
        price = Decimal(
            request.form.get("price", "0")
        )

        stock = int(
            request.form.get("stock", "0")
        )

    except (InvalidOperation, TypeError, ValueError):
        flash(
            "Fiyat ve stok alanlarına geçerli değerler yazın.",
            "danger"
        )
        return redirect(request.url)

    if price <= 0:
        flash(
            "Ürün fiyatı sıfırdan büyük olmalıdır.",
            "danger"
        )
        return redirect(request.url)

    if stock < 0:
        flash(
            "Stok miktarı negatif olamaz.",
            "danger"
        )
        return redirect(request.url)

    is_new_product = product is None

    if is_new_product:
        product = Product()

    product.name = name
    product.slug = create_unique_slug(
        name,
        product.id
    )
    product.sku = sku
    product.description = description
    product.price = price
    product.stock = stock
    product.image_url = image_url or None
    product.category_id = category.id
    product.is_featured = is_featured

    if is_new_product:
        db.session.add(product)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()

        flash(
            "Ürün kaydedilirken bir veritabanı hatası oluştu.",
            "danger"
        )
        return redirect(request.url)

    flash(
        "Ürün bilgileri başarıyla kaydedildi.",
        "success"
    )

    return redirect(url_for("admin.products"))


def create_unique_slug(name, product_id=None):
    translation_table = str.maketrans(
        {
            "ç": "c",
            "ğ": "g",
            "ı": "i",
            "ö": "o",
            "ş": "s",
            "ü": "u"
        }
    )

    normalized_name = (
        unicodedata.normalize(
            "NFKD",
            name.lower().translate(translation_table)
        )
        .encode("ascii", "ignore")
        .decode("ascii")
    )

    base_slug = re.sub(
        r"[^a-z0-9]+",
        "-",
        normalized_name
    ).strip("-")

    if not base_slug:
        base_slug = "urun"

    slug = base_slug
    number = 2

    while True:
        query = Product.query.filter_by(
            slug=slug
        )

        if product_id is not None:
            query = query.filter(
                Product.id != product_id
            )

        if query.first() is None:
            return slug

        slug = f"{base_slug}-{number}"
        number += 1


# --------------------------------------------------
# SİPARİŞ YÖNETİMİ
# --------------------------------------------------

@admin_bp.route("/orders")
@admin_required
def orders():
    search = request.args.get(
        "search",
        ""
    ).strip()

    status_filter = request.args.get(
        "status",
        ""
    ).strip()

    query = Order.query

    if search:
        query = query.filter(
            or_(
                Order.order_number.ilike(f"%{search}%"),
                Order.customer_name.ilike(f"%{search}%"),
                Order.customer_email.ilike(f"%{search}%")
            )
        )

    if status_filter:
        query = query.filter(
            Order.status == status_filter
        )

    order_list = query.order_by(
        Order.created_at.desc()
    ).all()

    return render_template(
        "admin/orders.html",
        orders=order_list,
        search=search,
        status_filter=status_filter
    )


@admin_bp.route("/orders/<int:order_id>")
@admin_required
def order_detail(order_id):
    order = db.get_or_404(
        Order,
        order_id
    )

    allowed_transitions = {
        "pending": [
            ("processing", "Hazırlanıyor"),
            ("cancelled", "İptal Edildi")
        ],
        "processing": [
            ("shipped", "Kargoya Verildi"),
            ("cancelled", "İptal Edildi")
        ],
        "shipped": [
            ("delivered", "Teslim Edildi")
        ],
        "delivered": [],
        "cancelled": []
    }

    available_statuses = allowed_transitions.get(
        order.status,
        []
    )

    return render_template(
        "admin/order_detail.html",
        order=order,
        available_statuses=available_statuses
    )


@admin_bp.route(
    "/orders/<int:order_id>/status",
    methods=["POST"]
)
@admin_required
def update_order_status(order_id):
    order = db.get_or_404(
        Order,
        order_id
    )

    new_status = request.form.get(
        "status",
        ""
    ).strip()

    allowed_transitions = {
        "pending": ["processing", "cancelled"],
        "processing": ["shipped", "cancelled"],
        "shipped": ["delivered"],
        "delivered": [],
        "cancelled": []
    }

    allowed_statuses = allowed_transitions.get(
        order.status,
        []
    )

    if new_status not in allowed_statuses:
        flash(
            "Bu sipariş için seçilen durum değişikliği yapılamaz.",
            "danger"
        )

        return redirect(
            url_for(
                "admin.order_detail",
                order_id=order.id
            )
        )

    previous_status = order.status

    try:
        if (
            new_status == "cancelled"
            and previous_status != "cancelled"
        ):
            for item in order.items:
                if item.product is not None:
                    item.product.stock += item.quantity

        order.status = new_status
        db.session.commit()

    except Exception:
        db.session.rollback()

        flash(
            "Sipariş durumu güncellenirken bir hata oluştu.",
            "danger"
        )

        return redirect(
            url_for(
                "admin.order_detail",
                order_id=order.id
            )
        )

    flash(
        "Sipariş durumu başarıyla güncellendi.",
        "success"
    )

    return redirect(
        url_for(
            "admin.order_detail",
            order_id=order.id
        )
    )