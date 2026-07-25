"""
routes/settings.py
--------------------
User profile management: name/email updates, password change, profile
photo upload, theme/currency/language preferences, and data backup /
restore (JSON export of all user data).
"""

import json
import os
from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import io

from extensions import db
from models import User, Income, Expense, Budget
from utils.helpers import allowed_file, ensure_dir

settings_bp = Blueprint("settings", __name__)


@settings_bp.route("/settings", methods=["GET"])
@login_required
def view_settings():
    from config import Config

    return render_template("settings.html", currencies=Config.CURRENCIES)


@settings_bp.route("/settings/profile", methods=["POST"])
@login_required
def update_profile():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if len(name) < 2:
        flash("Name must be at least 2 characters.", "danger")
        return redirect(url_for("settings.view_settings"))

    existing = User.query.filter(User.email == email, User.id != current_user.id).first()
    if existing:
        flash("That email is already used by another account.", "danger")
        return redirect(url_for("settings.view_settings"))

    current_user.name = name
    current_user.email = email
    db.session.commit()
    flash("Profile updated successfully.", "success")
    return redirect(url_for("settings.view_settings"))


@settings_bp.route("/settings/photo", methods=["POST"])
@login_required
def update_photo():
    file = request.files.get("photo")
    if not file or file.filename == "":
        flash("No photo selected.", "warning")
        return redirect(url_for("settings.view_settings"))

    if not allowed_file(file.filename, current_app.config["ALLOWED_IMAGE_EXTENSIONS"]):
        flash("Unsupported image format. Use PNG, JPG, GIF or WEBP.", "danger")
        return redirect(url_for("settings.view_settings"))

    ensure_dir(current_app.config["UPLOAD_FOLDER"])
    filename = secure_filename(f"user_{current_user.id}_{int(datetime.utcnow().timestamp())}_{file.filename}")
    filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    current_user.photo = filename
    db.session.commit()
    flash("Profile photo updated.", "success")
    return redirect(url_for("settings.view_settings"))


@settings_bp.route("/settings/password", methods=["POST"])
@login_required
def change_password():
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not current_user.check_password(current_password):
        flash("Current password is incorrect.", "danger")
        return redirect(url_for("settings.view_settings"))

    if len(new_password) < 6:
        flash("New password must be at least 6 characters.", "danger")
        return redirect(url_for("settings.view_settings"))

    if new_password != confirm_password:
        flash("New passwords do not match.", "danger")
        return redirect(url_for("settings.view_settings"))

    current_user.set_password(new_password)
    db.session.commit()
    flash("Password changed successfully.", "success")
    return redirect(url_for("settings.view_settings"))


@settings_bp.route("/settings/preferences", methods=["POST"])
@login_required
def update_preferences():
    currency = request.form.get("currency", current_user.currency)
    theme = request.form.get("theme", current_user.theme)
    language = request.form.get("language", current_user.language)

    current_user.currency = currency
    current_user.theme = theme
    current_user.language = language
    db.session.commit()
    flash("Preferences updated.", "success")
    return redirect(url_for("settings.view_settings"))


@settings_bp.route("/settings/theme-toggle", methods=["POST"])
@login_required
def toggle_theme():
    current_user.theme = "dark" if current_user.theme == "light" else "light"
    db.session.commit()
    return {"theme": current_user.theme}


@settings_bp.route("/settings/backup")
@login_required
def backup_data():
    """Export all of the user's data as a downloadable JSON backup file."""
    data = {
        "user": {
            "name": current_user.name,
            "email": current_user.email,
            "currency": current_user.currency,
            "theme": current_user.theme,
            "language": current_user.language,
        },
        "income": [
            {"amount": i.amount, "category": i.category, "description": i.description, "date": i.date.isoformat()}
            for i in Income.query.filter_by(user_id=current_user.id).all()
        ],
        "expense": [
            {
                "amount": e.amount,
                "category": e.category,
                "description": e.description,
                "date": e.date.isoformat(),
                "recurring": e.recurring,
            }
            for e in Expense.query.filter_by(user_id=current_user.id).all()
        ],
        "budget": [
            {"month": b.month, "year": b.year, "amount": b.amount} for b in Budget.query.filter_by(user_id=current_user.id).all()
        ],
        "exported_at": datetime.utcnow().isoformat(),
    }

    buffer = io.BytesIO(json.dumps(data, indent=2).encode("utf-8"))
    buffer.seek(0)
    filename = f"finance_backup_{datetime.utcnow().date().isoformat()}.json"
    return send_file(buffer, mimetype="application/json", as_attachment=True, download_name=filename)


@settings_bp.route("/settings/restore", methods=["POST"])
@login_required
def restore_data():
    """Restore income/expense/budget data from a previously exported JSON backup."""
    file = request.files.get("backup_file")
    if not file or file.filename == "":
        flash("Please choose a backup JSON file.", "warning")
        return redirect(url_for("settings.view_settings"))

    try:
        data = json.load(file.stream)

        for item in data.get("income", []):
            db.session.add(
                Income(
                    user_id=current_user.id,
                    amount=item["amount"],
                    category=item["category"],
                    description=item.get("description", ""),
                    date=datetime.fromisoformat(item["date"]).date(),
                )
            )

        for item in data.get("expense", []):
            db.session.add(
                Expense(
                    user_id=current_user.id,
                    amount=item["amount"],
                    category=item["category"],
                    description=item.get("description", ""),
                    date=datetime.fromisoformat(item["date"]).date(),
                    recurring=item.get("recurring", False),
                )
            )

        for item in data.get("budget", []):
            existing = Budget.query.filter_by(user_id=current_user.id, month=item["month"], year=item["year"]).first()
            if not existing:
                db.session.add(Budget(user_id=current_user.id, month=item["month"], year=item["year"], amount=item["amount"]))

        db.session.commit()
        flash("Backup restored successfully.", "success")
    except (json.JSONDecodeError, KeyError, ValueError):
        flash("Invalid or corrupted backup file.", "danger")

    return redirect(url_for("settings.view_settings"))
