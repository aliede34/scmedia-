from __future__ import annotations

import os
import secrets

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from .. import db
from ..models import Comment, Like, Post, User
from .forms import CommentForm, PostForm, SearchForm


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.feed"))
    return render_template("index.html")


@main_bp.route("/feed", methods=["GET", "POST"])
@login_required
def feed():
    form = PostForm()
    search_form = SearchForm(request.args)
    if form.validate_on_submit():
        image = request.files.get("image")
        filename = None
        if image and _allowed_image(image.filename):
            root, ext = os.path.splitext(image.filename)
            filename = secure_filename(f"{root}_{secrets.token_hex(4)}{ext}")
            path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            image.save(path)

        post = Post(content=form.content.data, image_filename=filename, author=current_user)
        db.session.add(post)
        db.session.commit()
        flash("Gönderi paylaşıldı", "success")
        return redirect(url_for("main.feed"))

    # Show user's posts and followed users' posts with pagination
    followed_ids = [u.id for u in current_user.following] + [current_user.id]
    page = request.args.get("page", 1, type=int)
    pagination = (
        Post.query.filter(Post.user_id.in_(followed_ids))
        .order_by(Post.created_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )
    posts = pagination.items
    comment_form = CommentForm()
    return render_template("feed.html", form=form, posts=posts, comment_form=comment_form, pagination=pagination, search_form=search_form)


@main_bp.get("/search")
def search():
    form = SearchForm(request.args)
    q = (form.q.data or "").strip()
    posts = []
    users = []
    if q:
        if q.startswith("#"):
            tag = q[1:]
            posts = (
                Post.query.filter(Post.content.ilike(f"%#{tag}%"))
                .order_by(Post.created_at.desc())
                .limit(50)
                .all()
            )
        elif q.startswith("@"):
            name = q[1:]
            users = User.query.filter(User.username.ilike(f"%{name}%")).limit(50).all()
        else:
            posts = (
                Post.query.filter(Post.content.ilike(f"%{q}%"))
                .order_by(Post.created_at.desc())
                .limit(50)
                .all()
            )
            users = User.query.filter(User.username.ilike(f"%{q}%")).limit(50).all()
    return render_template("search.html", form=form, posts=posts, users=users, q=q)


@main_bp.route("/user/<username>")
def profile_view(username: str):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get("page", 1, type=int)
    pagination = (
        Post.query.filter_by(user_id=user.id)
        .order_by(Post.created_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )
    posts = pagination.items
    return render_template("profile.html", profile_user=user, posts=posts, pagination=pagination)


@main_bp.post("/post/<int:post_id>/comment")
@login_required
def add_comment(post_id: int):
    form = CommentForm()
    if not form.validate_on_submit():
        abort(400)
    post = Post.query.get_or_404(post_id)
    comment = Comment(content=form.content.data, author=current_user, post=post)
    db.session.add(comment)
    db.session.commit()
    return redirect(request.referrer or url_for("main.feed"))


@main_bp.post("/comment/<int:comment_id>/delete")
@login_required
def delete_comment(comment_id: int):
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != current_user.id:
        abort(403)
    db.session.delete(comment)
    db.session.commit()
    return redirect(request.referrer or url_for("main.feed"))


@main_bp.post("/post/<int:post_id>/like")
@login_required
def like_post(post_id: int):
    post = Post.query.get_or_404(post_id)
    if any(l.user_id == current_user.id for l in post.likes):
        # Unlike
        Like.query.filter_by(user_id=current_user.id, post_id=post.id).delete()
        db.session.commit()
        return redirect(request.referrer or url_for("main.feed"))
    like = Like(user=current_user, post=post)
    db.session.add(like)
    db.session.commit()
    return redirect(request.referrer or url_for("main.feed"))


@main_bp.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id: int):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        abort(403)
    form = PostForm(obj=post)
    if form.validate_on_submit():
        post.content = form.content.data
        db.session.commit()
        flash("Gönderi güncellendi", "success")
        return redirect(url_for("main.feed"))
    return render_template("edit_post.html", form=form, post=post)


@main_bp.post("/post/<int:post_id>/delete")
@login_required
def delete_post(post_id: int):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        abort(403)
    if post.image_filename:
        try:
            os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], post.image_filename))
        except OSError:
            pass
    db.session.delete(post)
    db.session.commit()
    flash("Gönderi silindi", "info")
    return redirect(request.referrer or url_for("main.feed"))


@main_bp.post("/user/<username>/follow")
@login_required
def follow_user(username: str):
    target = User.query.filter_by(username=username).first_or_404()
    if target.id != current_user.id:
        current_user.follow(target)
        db.session.commit()
    return redirect(request.referrer or url_for("main.profile_view", username=username))


@main_bp.post("/user/<username>/unfollow")
@login_required
def unfollow_user(username: str):
    target = User.query.filter_by(username=username).first_or_404()
    if target.id != current_user.id:
        current_user.unfollow(target)
        db.session.commit()
    return redirect(request.referrer or url_for("main.profile_view", username=username))


@main_bp.route("/uploads/<path:filename>")
def uploaded_file(filename: str):
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)


def _allowed_image(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


