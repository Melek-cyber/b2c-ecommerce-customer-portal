import click

from flask import Flask, render_template

from config import Config
from models import csrf, db, login_manager, migrate
from models.category import Category
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.cart import cart_bp
from routes.orders import orders_bp
from routes.shop import shop_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)

    @app.route("/")
    def home():
        categories = (
            Category.query
            .filter_by(is_active=True)
            .order_by(Category.name.asc())
            .limit(4)
            .all()
        )

        featured_products = (
            Product.query
            .filter(
                Product.is_active.is_(True),
                Product.is_featured.is_(True)
            )
            .order_by(Product.created_at.desc())
            .limit(8)
            .all()
        )

        if not featured_products:
            featured_products = (
                Product.query
                .filter_by(is_active=True)
                .order_by(Product.created_at.desc())
                .limit(8)
                .all()
            )

        return render_template(
            "home.html",
            categories=categories,
            featured_products=featured_products
        )

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        db.session.rollback()

        return render_template("500.html"), 500

    @app.cli.command("create-admin")
    @click.option(
        "--name",
        prompt="Ad soyad"
    )
    @click.option(
        "--email",
        prompt="E-posta"
    )
    @click.option(
        "--password",
        prompt="Şifre",
        hide_input=True,
        confirmation_prompt="Şifreyi tekrar yazın"
    )
    def create_admin(name, email, password):
        name = name.strip()
        email = email.strip().lower()

        if not name or not email:
            click.echo(
                "Ad soyad ve e-posta boş bırakılamaz."
            )
            return

        if User.query.filter_by(email=email).first():
            click.echo(
                "Bu e-posta adresi zaten kullanılıyor."
            )
            return

        if len(password) < 8:
            click.echo(
                "Şifre en az 8 karakter olmalıdır."
            )
            return

        user = User(
            full_name=name,
            email=email,
            role="admin",
            is_active_account=True
        )

        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()

        except Exception:
            db.session.rollback()

            click.echo(
                "Yönetici hesabı oluşturulurken hata oluştu."
            )
            return

        click.echo(
            "Yönetici hesabı başarıyla oluşturuldu."
        )

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)