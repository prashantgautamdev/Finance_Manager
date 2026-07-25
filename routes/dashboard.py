"""
routes/dashboard.py
--------------------
The main dashboard: KPI cards, recent transactions, category
distribution, budget status, AI prediction card and notifications.
"""

from datetime import date, timedelta
from calendar import monthrange

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import extract

from extensions import db
from models import Income, Expense, Budget, Prediction
from ml.predictor import predict_next_month, financial_health_score
from utils.helpers import calculate_badges, month_name

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    today = date.today()
    user_id = current_user.id

    # ---- Totals (all time) --------------------------------------------
    total_income = db.session.query(db.func.coalesce(db.func.sum(Income.amount), 0)).filter_by(user_id=user_id).scalar()
    total_expense = db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0)).filter_by(user_id=user_id).scalar()
    balance = total_income - total_expense
    savings_rate = round((balance / total_income) * 100, 1) if total_income > 0 else 0.0

    # ---- This month ------------------------------------------------------
    month_income = (
        db.session.query(db.func.coalesce(db.func.sum(Income.amount), 0))
        .filter(Income.user_id == user_id, extract("month", Income.date) == today.month, extract("year", Income.date) == today.year)
        .scalar()
    )
    month_expense = (
        db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0))
        .filter(Expense.user_id == user_id, extract("month", Expense.date) == today.month, extract("year", Expense.date) == today.year)
        .scalar()
    )

    # ---- Recent transactions (merged) -------------------------------------
    recent_income = Income.query.filter_by(user_id=user_id).order_by(Income.date.desc()).limit(5).all()
    recent_expense = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).limit(5).all()
    recent = sorted(
        [{"type": "Income", "obj": i} for i in recent_income] + [{"type": "Expense", "obj": e} for e in recent_expense],
        key=lambda r: r["obj"].date,
        reverse=True,
    )[:8]

    # ---- Category distribution (this month expenses) ----------------------
    category_rows = (
        db.session.query(Expense.category, db.func.sum(Expense.amount))
        .filter(Expense.user_id == user_id, extract("month", Expense.date) == today.month, extract("year", Expense.date) == today.year)
        .group_by(Expense.category)
        .all()
    )
    category_labels = [row[0] for row in category_rows]
    category_values = [round(row[1], 2) for row in category_rows]

    # ---- Budget status for current month ----------------------------------
    budget = Budget.query.filter_by(user_id=user_id, month=today.month, year=today.year).first()
    budget_percentage = 0
    budget_status = "none"
    if budget and budget.amount > 0:
        budget_percentage = min(round((month_expense / budget.amount) * 100, 1), 999)
        budget_status = "exceeded" if budget_percentage >= 100 else "warning" if budget_percentage >= 80 else "healthy"

    # ---- Monthly trend (last 6 months) for line chart ---------------------
    trend_labels, trend_income, trend_expense = _last_n_months_trend(user_id, 6)

    # ---- AI Prediction -----------------------------------------------------
    expense_records = [(e.date, e.amount) for e in Expense.query.filter_by(user_id=user_id).all()]
    income_records = [(i.date, i.amount) for i in Income.query.filter_by(user_id=user_id).all()]
    prediction = predict_next_month(expense_records, income_records)

    # ---- Financial health score & badges -----------------------------------
    budget_hits = _count_budget_hits(user_id)
    streak_months = _tracking_streak_months(user_id)
    health_score = financial_health_score(total_income, total_expense, savings_rate, budget_hits * 25)
    badges = calculate_badges(total_income, total_expense, savings_rate, streak_months, budget_hits)

    # ---- Notifications -------------------------------------------------------
    notifications = []
    if budget_status == "exceeded":
        notifications.append({"type": "danger", "message": "You have exceeded your budget for this month!"})
    elif budget_status == "warning":
        notifications.append({"type": "warning", "message": "You have used 80%+ of your monthly budget."})
    if balance < 0:
        notifications.append({"type": "danger", "message": "Your overall balance is negative. Review your expenses."})
    if month_income > 0 and month_expense >= month_income:
        notifications.append({"type": "warning", "message": "Your expenses this month have caught up with your income."})

    return render_template(
        "dashboard.html",
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        balance=round(balance, 2),
        savings_rate=savings_rate,
        month_income=round(month_income, 2),
        month_expense=round(month_expense, 2),
        recent=recent,
        category_labels=category_labels,
        category_values=category_values,
        budget=budget,
        budget_percentage=budget_percentage,
        budget_status=budget_status,
        trend_labels=trend_labels,
        trend_income=trend_income,
        trend_expense=trend_expense,
        prediction=prediction,
        health_score=health_score,
        badges=badges,
        notifications=notifications,
        current_month_name=month_name(today.month),
    )


def _last_n_months_trend(user_id, n):
    """Return (labels, income_totals, expense_totals) for the last n months."""
    today = date.today()
    months = []
    y, m = today.year, today.month
    for _ in range(n):
        months.append((y, m))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    months.reverse()

    labels, incomes, expenses = [], [], []
    for (yy, mm) in months:
        labels.append(f"{month_name(mm)[:3]} {yy}")
        inc = (
            db.session.query(db.func.coalesce(db.func.sum(Income.amount), 0))
            .filter(Income.user_id == user_id, extract("month", Income.date) == mm, extract("year", Income.date) == yy)
            .scalar()
        )
        exp = (
            db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0))
            .filter(Expense.user_id == user_id, extract("month", Expense.date) == mm, extract("year", Expense.date) == yy)
            .scalar()
        )
        incomes.append(round(inc, 2))
        expenses.append(round(exp, 2))

    return labels, incomes, expenses


def _count_budget_hits(user_id):
    """Count how many past budgets the user stayed within (spent <= budget)."""
    budgets = Budget.query.filter_by(user_id=user_id).all()
    hits = 0
    for b in budgets:
        spent = (
            db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0))
            .filter(Expense.user_id == user_id, extract("month", Expense.date) == b.month, extract("year", Expense.date) == b.year)
            .scalar()
        )
        if spent <= b.amount:
            hits += 1
    return hits


def _tracking_streak_months(user_id):
    """Count consecutive recent months (ending this month) with at least one expense logged."""
    today = date.today()
    y, m = today.year, today.month
    streak = 0
    for _ in range(24):
        count = (
            db.session.query(db.func.count(Expense.id))
            .filter(Expense.user_id == user_id, extract("month", Expense.date) == m, extract("year", Expense.date) == y)
            .scalar()
        )
        if count and count > 0:
            streak += 1
            m -= 1
            if m == 0:
                m = 12
                y -= 1
        else:
            break
    return streak
