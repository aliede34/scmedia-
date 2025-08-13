from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length


class RegisterForm(FlaskForm):
    username = StringField("Kullanıcı adı", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("E-posta", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Şifre", validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField(
        "Şifre (tekrar)", validators=[DataRequired(), EqualTo("password", message="Şifreler aynı olmalı")]
    )
    submit = SubmitField("Kayıt ol")


class LoginForm(FlaskForm):
    username = StringField("Kullanıcı adı veya E-posta", validators=[DataRequired()])
    password = PasswordField("Şifre", validators=[DataRequired()])
    submit = SubmitField("Giriş yap")


class ProfileForm(FlaskForm):
    username = StringField("Kullanıcı adı", validators=[DataRequired(), Length(min=3, max=64)])
    bio = TextAreaField("Bio", validators=[Length(max=280)])
    submit = SubmitField("Kaydet")


class EmailChangeForm(FlaskForm):
    email = StringField("Yeni e-posta", validators=[DataRequired(), Email(), Length(max=120)])
    submit = SubmitField("E-postayı Güncelle")


class PasswordChangeForm(FlaskForm):
    current_password = PasswordField("Mevcut şifre", validators=[DataRequired()])
    new_password = PasswordField("Yeni şifre", validators=[DataRequired(), Length(min=6)])
    new_password2 = PasswordField("Yeni şifre (tekrar)", validators=[DataRequired(), EqualTo("new_password")])
    submit = SubmitField("Şifreyi Güncelle")


class SettingsForm(FlaskForm):
    is_private = StringField("Gizlilik")  # handled as checkbox via JS
    theme = StringField("Tema")
    locale = StringField("Dil")
    email_notifications = StringField("E-posta bildirimleri")
    submit = SubmitField("Ayarları Kaydet")



