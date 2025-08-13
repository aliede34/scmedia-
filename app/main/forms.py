from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length


class PostForm(FlaskForm):
    content = TextAreaField("Ne düşünüyorsun?", validators=[DataRequired(), Length(max=2000)])
    submit = SubmitField("Paylaş")


class CommentForm(FlaskForm):
    content = StringField("Yorum yaz...", validators=[DataRequired(), Length(max=500)])
    submit = SubmitField("Gönder")


class SearchForm(FlaskForm):
    q = StringField("Ara", validators=[Length(max=64)])
    submit = SubmitField("Ara")


