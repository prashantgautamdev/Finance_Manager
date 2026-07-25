"""
utils/helpers.py
-----------------
Small, reusable, pure-Python helper functions used across the route
blueprints. Kept dependency-free from Flask where possible so they are
easy to unit test.
"""

import os
from datetime import date, timedelta, datetime


def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def get_period_range(period: str):
    """
    Return (start_date, end_date) for a named period filter:
    'daily', 'weekly', 'monthly', 'yearly'. Defaults to all-time (None, None).
    """
    today = date.today()

    if period == "daily":
        return today, today
    if period == "weekly":
        start = today - timedelta(days=today.weekday())
        return start, today
    if period == "monthly":
        start = today.replace(day=1)
        return start, today
    if period == "yearly":
        start = today.replace(month=1, day=1)
        return start, today
    return None, None


def calculate_badges(total_income, total_expense, savings_rate, streak_months, budget_hits):
    """
    Return a list of achievement badges (dict: name, icon, description)
    the user has unlocked. Purely rule-based / gamification layer.
    """
    badges = []

    if total_income > 0:
        badges.append({"name": "First Steps", "icon": "bi-flag-fill", "description": "Logged your first income."})

    if savings_rate >= 20:
        badges.append({"name": "Smart Saver", "icon": "bi-piggy-bank-fill", "description": "Savings rate of 20%+."})

    if savings_rate >= 40:
        badges.append({"name": "Wealth Builder", "icon": "bi-gem", "description": "Savings rate of 40%+."})

    if budget_hits >= 1:
        badges.append({"name": "Budget Beginner", "icon": "bi-check-circle-fill", "description": "Stayed within budget for a month."})

    if budget_hits >= 3:
        badges.append({"name": "Budget Master", "icon": "bi-trophy-fill", "description": "Stayed within budget for 3+ months."})

    if streak_months >= 3:
        badges.append({"name": "Consistency Champ", "icon": "bi-calendar-check-fill", "description": "Tracked expenses for 3+ months in a row."})

    return badges


def month_name(month_number: int) -> str:
    return datetime(2000, month_number, 1).strftime("%B")


def currency_symbol(code: str) -> str:
    symbols = {
        "INR": "₹",
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "AUD": "A$",
        "CAD": "C$",
        "JPY": "¥",
    }
    return symbols.get(code, code + " ")


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)
