from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from models import db
from models.user import User


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth"
)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":
        full_name = request.form.get(
            "full_name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        password_confirmation = request.form.get(
            "password_confirmation",
            ""
        )

        if not full_name or not email or not password:
            flash(
                "Lütfen zorunlu alanları eksiksiz doldurun.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        if "@" not in email or "." not in email.split("@")[-1]:
            flash(
                "Geçerli bir e-posta adresi yazın.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash(
                "Şifre en az 8 karakter olmalıdır.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        if password != password_confirmation:
            flash(
                "Yazılan şifreler birbiriyle eşleşmiyor.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            flash(
                "Bu e-posta adresi zaten kullanılıyor.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        user = User(
            full_name=full_name,
            email=email,
            role="customer"
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        login_user(user)

        flash(
            "Hesabınız başarıyla oluşturuldu.",
            "success"
        )

        return redirect(url_for("home"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":
        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        remember = request.form.get("remember") == "on"

        user = User.query.filter_by(
            email=email
        ).first()

        if (
            user
            and user.is_active
            and user.check_password(password)
        ):
            login_user(
                user,
                remember=remember
            )

            flash(
                "Başarıyla giriş yaptınız.",
                "success"
            )

            return redirect(url_for("home"))

        flash(
            "E-posta adresi veya şifre hatalı.",
            "danger"
        )

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()

    flash(
        "Oturumunuz güvenli şekilde kapatıldı.",
        "info"
    )

    return redirect(url_for("auth.login"))