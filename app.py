"""
app.py
------
Application entry point for the Smart Personal Finance Manager AI.

Run locally with:
    python app.py

Or with the Flask CLI:
    flask --app app run --debug
"""

import os
from datetime import datetime

from flask import Flask, render_template

from config import config_map
from extensions import db, login_manager
from utils.helpers import currency_symbol, ensure_dir


def create_app(config_name=None):
    app = Flask(__name__, instance_relative_config=True)

    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_map.get(config_name, config_map["default"]))

    # Ensure required folders exist
    ensure_dir(os.path.join(app.instance_path))
    ensure_dir(app.config["UPLOAD_FOLDER"])
    ensure_dir(app.config["REPORTS_FOLDER"])

    # --- Init extensions ------------------------------------------------
    db.init_app(app)
    login_manager.init_app(app)

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # --- Register blueprints ---------------------------------------------
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.income import income_bp
    from routes.expense import expense_bp
    from routes.budget import budget_bp
    from routes.reports import reports_bp
    from routes.settings import settings_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(expense_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)

    # --- Template globals & filters -----------------------------------------
    @app.context_processor
    def inject_globals():
        from models import INCOME_CATEGORIES, EXPENSE_CATEGORIES
        from datetime import date as _date

        return {
            "app_name": app.config["APP_NAME"],
            "current_year": datetime.utcnow().year,
            "income_categories": INCOME_CATEGORIES,
            "expense_categories": EXPENSE_CATEGORIES,
            "today_iso": _date.today().isoformat(),
        }

    @app.template_filter("currency")
    def currency_filter(value, code="INR"):
        try:
            symbol = currency_symbol(code)
            return f"{symbol}{float(value):,.2f}"
        except (ValueError, TypeError):
            return value

    @app.template_filter("dateformat")
    def dateformat_filter(value, fmt="%d %b %Y"):
        if value is None:
            return ""
        return value.strftime(fmt)

    # --- Error handlers -------------------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # --- Create database tables ------------------------------------------------
    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_ENV", "development") == "development"
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=debug_mode, host="0.0.0.0", port=port)
