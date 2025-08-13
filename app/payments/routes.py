from __future__ import annotations

import os

from flask import Blueprint, current_app, jsonify, redirect, render_template, request, url_for
from flask_login import login_required, current_user

payments_bp = Blueprint("payments", __name__, url_prefix="/payments")


@payments_bp.get("/")
@login_required
def payments_home():
    return render_template("payments/index.html")


@payments_bp.post("/checkout")
@login_required
def checkout():
    import stripe

    secret = current_app.config.get("STRIPE_SECRET_KEY") or os.environ.get("STRIPE_SECRET_KEY")
    if not secret:
        return jsonify({"error": "Stripe not configured"}), 400
    stripe.api_key = secret

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "product_data": {"name": "Premium abonelik"},
                    "unit_amount": 499,
                },
                "quantity": 1,
            }
        ],
        mode="payment",
        success_url=url_for("payments.success", _external=True),
        cancel_url=url_for("payments.payments_home", _external=True),
        metadata={"user": current_user.username},
    )
    return redirect(session.url)


@payments_bp.get("/success")
@login_required
def success():
    return render_template("payments/success.html")


