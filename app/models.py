from __future__ import annotations

from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import relationship

from . import db


class UserSettings(db.Model):
    __tablename__ = "user_settings"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    is_private = db.Column(db.Boolean, default=False, nullable=False)
    theme = db.Column(db.String(16), default="system", nullable=False)  # system|light|dark
    locale = db.Column(db.String(8), default="tr", nullable=False)
    email_notifications = db.Column(db.Boolean, default=True, nullable=False)
    cover_filename = db.Column(db.String(256))


class Follow(db.Model):
    __tablename__ = "follows"
    follower_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    followed_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True, nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    bio = db.Column(db.String(280))
    avatar_filename = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    posts = relationship("Post", back_populates="author", cascade="all,delete")
    comments = relationship("Comment", back_populates="author", cascade="all,delete")
    likes = relationship("Like", back_populates="user", cascade="all,delete")
    settings = relationship("UserSettings", backref="user", uselist=False, cascade="all,delete")

    following = relationship(
        "User",
        secondary="follows",
        primaryjoin=(Follow.follower_id == id),
        secondaryjoin=(Follow.followed_id == id),
        backref="followers",
    )

    # Password helpers are implemented in routes to avoid importing werkzeug here

    def is_following(self, user: "User") -> bool:
        return user in self.following

    def follow(self, user: "User") -> None:
        if not self.is_following(user) and self.id != user.id:
            self.following.append(user)

    def unfollow(self, user: "User") -> None:
        if self.is_following(user) and self.id != user.id:
            self.following.remove(user)


class Post(db.Model):
    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    image_filename = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    author = relationship("User", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all,delete")
    likes = relationship("Like", back_populates="post", cascade="all,delete")


class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False)

    author = relationship("User", back_populates="comments")
    post = relationship("Post", back_populates="comments")


class Like(db.Model):
    __tablename__ = "likes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="likes")
    post = relationship("Post", back_populates="likes")

    __table_args__ = (UniqueConstraint("user_id", "post_id", name="uq_user_post"),)


