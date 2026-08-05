from datetime import datetime, timedelta
from decimal import Decimal

from app import app
from models import db
from models.category import Category
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User


def get_or_create_category(name, description):
    category = Category.query.filter_by(name=name).first()

    if category is None:
        category = Category(
            name=name,
            description=description,
            is_active=True
        )

        db.session.add(category)
        db.session.flush()

    return category


def get_or_create_customer(full_name, email, password):
    customer = User.query.filter_by(email=email).first()

    if customer is None:
        customer = User(
            full_name=full_name,
            email=email,
            role="customer",
            is_active_account=True
        )

        customer.set_password(password)

        db.session.add(customer)
        db.session.flush()

    return customer


def get_or_create_product(
    name,
    slug,
    sku,
    description,
    price,
    stock,
    category,
    image_url,
    is_featured=False
):
    product = Product.query.filter_by(sku=sku).first()

    if product is None:
        product = Product(
            name=name,
            slug=slug,
            sku=sku,
            description=description,
            price=Decimal(price),
            stock=stock,
            image_url=image_url,
            is_active=True,
            is_featured=is_featured,
            category_id=category.id
        )

        db.session.add(product)
        db.session.flush()

    return product


def create_demo_order(
    order_number,
    customer,
    product,
    quantity,
    status,
    days_ago
):
    existing_order = Order.query.filter_by(
        order_number=order_number
    ).first()

    if existing_order is not None:
        return existing_order

    unit_price = Decimal(product.price)
    subtotal = unit_price * quantity

    if subtotal >= Decimal("750.00"):
        shipping_fee = Decimal("0.00")
    else:
        shipping_fee = Decimal("49.90")

    total_amount = subtotal + shipping_fee

    created_date = datetime.utcnow() - timedelta(
        days=days_ago
    )

    order = Order(
        order_number=order_number,
        user_id=customer.id,
        status=status,
        payment_status="demo_paid",
        subtotal=subtotal,
        shipping_fee=shipping_fee,
        total_amount=total_amount,
        customer_name=customer.full_name,
        customer_email=customer.email,
        customer_phone="0555 000 00 00",
        shipping_city="İzmir",
        shipping_district="Torbalı",
        shipping_address=(
            "Örnek Mahallesi, Demo Sokak, "
            "No: 10, Torbalı/İzmir"
        ),
        customer_note="Örnek sipariş kaydıdır.",
        created_at=created_date,
        updated_at=created_date
    )

    db.session.add(order)
    db.session.flush()

    order_item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        product_name=product.name,
        product_sku=product.sku,
        quantity=quantity,
        unit_price=unit_price,
        line_total=subtotal
    )

    db.session.add(order_item)

    return order


def seed_demo_data():
    print("Örnek veriler hazırlanıyor...")

    # KATEGORİLER
    electronics = get_or_create_category(
        "Elektronik",
        "Teknolojik ürünler ve günlük kullanım cihazları."
    )

    accessories = get_or_create_category(
        "Aksesuar",
        "Günlük kullanıma uygun teknolojik aksesuarlar."
    )

    home_office = get_or_create_category(
        "Ev ve Ofis",
        "Çalışma alanını düzenleyen kullanışlı ürünler."
    )

    personal_care = get_or_create_category(
        "Kişisel Bakım",
        "Günlük kişisel bakım için teknolojik ürünler."
    )

    db.session.flush()

    # ÜRÜNLER
    products = []

    products.append(
        get_or_create_product(
            name="NovaSound Kablosuz Kulaklık",
            slug="novasound-kablosuz-kulaklik",
            sku="NOVA-KLK-001",
            description=(
                "Güçlü ses kalitesi, konforlu tasarım ve "
                "uzun pil ömrü sunan kablosuz kulaklık."
            ),
            price="1299.90",
            stock=12,
            category=electronics,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-headphone/900/700"
            ),
            is_featured=True
        )
    )

    products.append(
        get_or_create_product(
            name="NovaWatch Akıllı Saat",
            slug="novawatch-akilli-saat",
            sku="NOVA-SAT-002",
            description=(
                "Bildirim takibi, aktivite ölçümü ve modern "
                "ekran özellikleri bulunan akıllı saat."
            ),
            price="2499.90",
            stock=7,
            category=electronics,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-watch/900/700"
            ),
            is_featured=True
        )
    )

    products.append(
        get_or_create_product(
            name="NovaCharge Taşınabilir Şarj",
            slug="novacharge-tasinabilir-sarj",
            sku="NOVA-PWR-003",
            description=(
                "10000 mAh kapasitesiyle mobil cihazları "
                "gün boyunca şarj edebilen powerbank."
            ),
            price="749.90",
            stock=4,
            category=accessories,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-powerbank/900/700"
            ),
            is_featured=True
        )
    )

    products.append(
        get_or_create_product(
            name="Ergonomik Kablosuz Mouse",
            slug="ergonomik-kablosuz-mouse",
            sku="NOVA-MSE-004",
            description=(
                "Sessiz tuşlara ve ergonomik gövdeye sahip "
                "kablosuz bilgisayar faresi."
            ),
            price="499.90",
            stock=15,
            category=accessories,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-mouse/900/700"
            )
        )
    )

    products.append(
        get_or_create_product(
            name="Mekanik Oyuncu Klavyesi",
            slug="mekanik-oyuncu-klavyesi",
            sku="NOVA-KLV-005",
            description=(
                "Aydınlatmalı tuşları ve dayanıklı mekanik "
                "yapısıyla oyun ve çalışma için uygun klavye."
            ),
            price="1699.90",
            stock=0,
            category=electronics,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-keyboard/900/700"
            )
        )
    )

    products.append(
        get_or_create_product(
            name="LED Masa Lambası",
            slug="led-masa-lambasi",
            sku="NOVA-LMP-006",
            description=(
                "Ayarlanabilir parlaklık seviyeleri ve modern "
                "tasarımıyla çalışma masası lambası."
            ),
            price="599.90",
            stock=9,
            category=home_office,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-lamp/900/700"
            ),
            is_featured=True
        )
    )

    products.append(
        get_or_create_product(
            name="Ayarlanabilir Laptop Standı",
            slug="ayarlanabilir-laptop-standi",
            sku="NOVA-STD-007",
            description=(
                "Bilgisayar kullanımında daha rahat bir görüş "
                "açısı sağlayan metal laptop standı."
            ),
            price="849.90",
            stock=3,
            category=home_office,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-stand/900/700"
            )
        )
    )

    products.append(
        get_or_create_product(
            name="Şarjlı Saç ve Sakal Kesme Makinesi",
            slug="sarjli-sac-sakal-kesme-makinesi",
            sku="NOVA-BKM-008",
            description=(
                "Farklı uzunluk seçenekleri ve şarjlı kullanım "
                "özelliği bulunan bakım makinesi."
            ),
            price="1099.90",
            stock=6,
            category=personal_care,
            image_url=(
                "https://picsum.photos/seed/"
                "novashop-care/900/700"
            ),
            is_featured=True
        )
    )

    db.session.flush()

    # MÜŞTERİLER
    customer_one = get_or_create_customer(
        full_name="Deniz Yılmaz",
        email="deniz@example.com",
        password="Demo12345"
    )

    customer_two = get_or_create_customer(
        full_name="Elif Kaya",
        email="elif@example.com",
        password="Demo12345"
    )

    customer_three = get_or_create_customer(
        full_name="Emre Demir",
        email="emre@example.com",
        password="Demo12345"
    )

    db.session.flush()

    # SİPARİŞLER
    create_demo_order(
        order_number="DEMO-2026-001",
        customer=customer_one,
        product=products[0],
        quantity=1,
        status="delivered",
        days_ago=150
    )

    create_demo_order(
        order_number="DEMO-2026-002",
        customer=customer_two,
        product=products[1],
        quantity=1,
        status="delivered",
        days_ago=100
    )

    create_demo_order(
        order_number="DEMO-2026-003",
        customer=customer_three,
        product=products[5],
        quantity=2,
        status="shipped",
        days_ago=45
    )

    create_demo_order(
        order_number="DEMO-2026-004",
        customer=customer_one,
        product=products[6],
        quantity=1,
        status="processing",
        days_ago=15
    )

    create_demo_order(
        order_number="DEMO-2026-005",
        customer=customer_two,
        product=products[7],
        quantity=1,
        status="pending",
        days_ago=2
    )

    try:
        db.session.commit()

    except Exception as error:
        db.session.rollback()

        print("Örnek veriler eklenirken hata oluştu:")
        print(error)

        return

    print("----------------------------------------")
    print("Örnek veriler başarıyla oluşturuldu.")
    print("4 kategori hazırlandı.")
    print("8 örnek ürün hazırlandı.")
    print("3 örnek müşteri hazırlandı.")
    print("5 örnek sipariş hazırlandı.")
    print("----------------------------------------")
    print("Örnek müşteri şifresi: Demo12345")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_demo_data()