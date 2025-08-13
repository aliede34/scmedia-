from __future__ import annotations

import os

from flask import Blueprint, flash, redirect, render_template, request, url_for, current_app
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from .. import db, login_manager
from ..models import User, UserSettings
from .forms import LoginForm, RegisterForm, ProfileForm, EmailChangeForm, PasswordChangeForm, SettingsForm


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@login_manager.user_loader
def load_user(user_id: str):
    return User.query.get(int(user_id))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.feed"))
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        email = form.email.data.strip().lower()
        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("Kullanıcı adı veya e-posta zaten kayıtlı", "warning")
            return render_template("auth/register.html", form=form)

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(form.password.data),
        )
        db.session.add(user)
        db.session.flush()
        # default settings
        settings = UserSettings(user_id=user.id)
        db.session.add(settings)
        db.session.commit()
        flash("Kayıt başarılı! Giriş yapabilirsiniz.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.feed"))
    form = LoginForm()
    if form.validate_on_submit():
        username_or_email = form.username.data.strip()
        user = (
            User.query.filter((User.username == username_or_email) | (User.email == username_or_email.lower()))
            .limit(1)
            .first()
        )
        if not user or not check_password_hash(user.password_hash, form.password.data):
            flash("Geçersiz bilgiler", "danger")
            return render_template("auth/login.html", form=form)
        login_user(user)
        flash("Hoş geldiniz!", "success")
        next_page = request.args.get("next")
        return redirect(next_page or url_for("main.feed"))
    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Çıkış yapıldı.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.username = form.username.data.strip()
        current_user.bio = form.bio.data.strip() if form.bio.data else None

        avatar = request.files.get("avatar")
        if avatar and _allowed_image(avatar.filename):
            filename = secure_filename(avatar.filename)
            path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            avatar.save(path)
            current_user.avatar_filename = filename

        db.session.commit()
        flash("Profil güncellendi", "success")
        return redirect(url_for("auth.profile"))
    email_form = EmailChangeForm()
    pwd_form = PasswordChangeForm()
    settings_form = SettingsForm()
    return render_template("auth/profile.html", form=form, email_form=email_form, pwd_form=pwd_form, settings_form=settings_form)


@auth_bp.post("/email")
@login_required
def change_email():
    form = EmailChangeForm()
    if form.validate_on_submit():
        new_email = form.email.data.strip().lower()
        if User.query.filter(User.email == new_email, User.id != current_user.id).first():
            flash("Bu e-posta kullanımda", "warning")
        else:
            current_user.email = new_email
            db.session.commit()
            flash("E-posta güncellendi", "success")
    return redirect(url_for("auth.profile"))


@auth_bp.post("/password")
@login_required
def change_password():
    form = PasswordChangeForm()
    if form.validate_on_submit():
        if not check_password_hash(current_user.password_hash, form.current_password.data):
            flash("Mevcut şifre yanlış", "danger")
        else:
            current_user.password_hash = generate_password_hash(form.new_password.data)
            db.session.commit()
            flash("Şifre güncellendi", "success")
    return redirect(url_for("auth.profile"))


@auth_bp.post("/settings")
@login_required
def update_settings():
    # Basic settings update from form fields/checkboxes
    settings = current_user.settings or UserSettings(user_id=current_user.id)
    settings.is_private = bool(request.form.get("is_private"))
    theme = request.form.get("theme") or "system"
    if theme not in ("system", "light", "dark"):
        theme = "system"
    settings.theme = theme
    settings.locale = (request.form.get("locale") or "tr")[:8]
    settings.email_notifications = bool(request.form.get("email_notifications"))
    db.session.add(settings)
    # Cover upload
    cover = request.files.get("cover")
    if cover and _allowed_image(cover.filename):
        filename = secure_filename(cover.filename)
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        cover.save(path)
        settings.cover_filename = filename
    db.session.commit()
    flash("Ayarlar güncellendi", "success")
    return redirect(url_for("auth.profile"))


@auth_bp.post("/delete")
@login_required
def delete_account():
    uid = current_user.id
    logout_user()
    # Delete user
    User.query.filter_by(id=uid).delete()
    db.session.commit()
    flash("Hesabınız silindi", "info")
    return redirect(url_for("main.index"))


def _allowed_image(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


