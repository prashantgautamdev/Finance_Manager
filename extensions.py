"""
extensions.py
-------------
Instantiates Flask extensions in a separate module to avoid circular
imports between app.py, models.py and the route blueprints.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"
