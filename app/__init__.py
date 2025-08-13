from __future__ import annotations

import os
from datetime import datetime, timezone

import re
from flask import Flask
from markupsafe import Markup, escape
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
from flask_babel import Babel
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_compress import Compress
from flask_caching import Cache
from flask_talisman import Talisman
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from flask_wtf import CSRFProtect


db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
socketio = SocketIO(async_mode="threading", cors_allowed_origins="*")
babel = Babel()
compress = Compress()
cache = Cache(config={"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 300})
limiter = Limiter(key_func=get_remote_address, default_limits=["200 per hour", "50 per minute"])
talisman = Talisman()


def _format_time_since(dt: datetime) -> str:
    if dt is None:
        return ""
    now = datetime.now(timezone.utc) if dt.tzinfo else datetime.utcnow()
    delta = now - (dt if dt.tzinfo is None else dt.replace(tzinfo=timezone.utc))
    seconds = int(delta.total_seconds())
    intervals = (
        (60 * 60 * 24 * 365, "y"),
        (60 * 60 * 24 * 30, "mo"),
        (60 * 60 * 24, "d"),
        (60 * 60, "h"),
        (60, "m"),
        (1, "s"),
    )
    for count, suffix in intervals:
        value = seconds // count
        if value:
            return f"{value}{suffix}"
    return "0s"


_MENTION_RE = re.compile(r"(?<!\w)@(\w+)")
_HASHTAG_RE = re.compile(r"(?<!\w)#(\w+)")


def _linkify(text: str) -> Markup:
    if not text:
        return Markup("")
    safe = escape(text)

    def repl_mention(match: re.Match) -> str:
        u = match.group(1)
        return f'<a class="text-blue-600" href="/user/{u}">@{u}</a>'

    def repl_hashtag(match: re.Match) -> str:
        t = match.group(1)
        q = f"%23{t}"
        return f'<a class="text-blue-600" href="/search?q={q}">#{t}</a>'

    linked = _MENTION_RE.sub(repl_mention, str(safe))
    linked = _HASHTAG_RE.sub(repl_hashtag, linked)
    return Markup(linked)


def create_app() -> Flask:
    app = Flask(
        __name__,
        instance_relative_config=False,
        static_folder="static",
        template_folder="templates",
    )
    app.config.from_object("config.Config")

    # Ensure upload directory exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    socketio.init_app(app)
    # locale selector is attached below
    # initialize Babel without selector first; we'll re-init with selector
    babel.init_app(app)
    compress.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)
    # Relax CSP in dev to avoid blocking inline scripts and external CDNs
    talisman.init_app(app, content_security_policy={})

    # Optional Sentry
    dsn = app.config.get("SENTRY_DSN") or os.environ.get("SENTRY_DSN")
    if dsn:
        sentry_sdk.init(dsn=dsn, integrations=[FlaskIntegration()])

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    # Jinja filters
    app.jinja_env.filters["time_since"] = _format_time_since
    app.jinja_env.filters["linkify"] = _linkify

    def _select_locale():
        from flask_login import current_user  # local import to avoid circular

        if hasattr(current_user, "is_authenticated") and current_user.is_authenticated and getattr(
            current_user, "settings", None
        ):
            return (current_user.settings.locale or "tr")[:8]
        return (app.config.get("BABEL_DEFAULT_LOCALE") or "tr")

    # Re-initialize Babel with locale selector for Flask-Babel v4 API
    babel.init_app(app, locale_selector=_select_locale)

    # Blueprints and database
    with app.app_context():
        from .models import User  # noqa: F401
        from .auth.routes import auth_bp
        from .main.routes import main_bp
        from .live.routes import live_bp  # noqa: F401
        from .live import socket_handlers  # noqa: F401
        from .payments.routes import payments_bp  # noqa: F401

        app.register_blueprint(auth_bp)
        app.register_blueprint(main_bp)
        app.register_blueprint(live_bp)
        app.register_blueprint(payments_bp)

        db.create_all()

    return app


