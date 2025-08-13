from __future__ import annotations

from flask import Blueprint, render_template
from flask_login import login_required, current_user


live_bp = Blueprint("live", __name__, url_prefix="/live")


@live_bp.get("/")
@login_required
def live_home():
    return render_template("live/index.html")


@live_bp.get("/broadcast")
@login_required
def broadcast():
    return render_template("live/broadcast.html", user=current_user)


@live_bp.get("/watch")
@login_required
def watch():
    return render_template("live/watch.html")


