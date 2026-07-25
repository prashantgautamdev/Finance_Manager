"""
database.py
------------
Small standalone helper script to (re)initialize the SQLite database
outside of the normal app startup flow. Useful for CI pipelines, Docker
entrypoints, or a fresh local setup.

Usage:
    python database.py            # creates all tables if they don't exist
    python database.py --reset    # drops and recreates all tables (DESTRUCTIVE)
"""

import sys

from app import create_app
from extensions import db


def init_db(reset: bool = False):
    app = create_app()
    with app.app_context():
        if reset:
            confirm = input("This will DELETE all data. Type 'yes' to continue: ")
            if confirm.strip().lower() != "yes":
                print("Aborted.")
                return
            db.drop_all()
            print("Existing tables dropped.")

        db.create_all()
        print("Database tables created successfully at:", app.config["SQLALCHEMY_DATABASE_URI"])


if __name__ == "__main__":
    reset_flag = "--reset" in sys.argv
    init_db(reset=reset_flag)
