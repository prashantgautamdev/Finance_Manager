"""
routes/budget.py
-----------------
Monthly budget creation and progress tracking.
"""

from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import extract

from extensions import db
from models import Budget, Expense
from utils.helpers import month_name

budget_bp = Blueprint("budget", __name__)


@budget_bp.route("/budget")
@login_required
def view_budget():
    today = date.today()
    year = int(request.args.get("year", today.year))
    month = int(request.args.get("month", today.month))

    budget = Budget.query.filter_by(user_id=current_user.id, month=month, year=year).first()

    spent = (
        db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .scalar()
    )

    percentage = 0
    status = "none"
    remaining = 0
    if budget and budget.amount > 0:
        percentage = min(round((spent / budget.amount) * 100, 1), 999)
        remaining = round(budget.amount - spent, 2)
        if percentage >= 100:
            status = "exceeded"
        elif percentage >= 80:
            status = "warning"
        else:
            status = "healthy"

    # history of all budgets for this user (for a simple table)
    history = (
        Budget.query.filter_by(user_id=current_user.id)
        .order_by(Budget.year.desc(), Budget.month.desc())
        .limit(12)
        .all()
    )

    return render_template(
        "budget.html",
        budget=budget,
        spent=round(spent, 2),
        percentage=percentage,
        status=status,
        remaining=remaining,
        month=month,
        year=year,
        month_name=month_name(month),
        history=history,
    )


@budget_bp.route("/budget/set", methods=["POST"])
@login_required
def set_budget():
    try:
        month = int(request.form.get("month"))
        year = int(request.form.get("year"))
        amount = float(request.form.get("amount"))

        if amount <= 0:
            flash("Budget amount must be greater than zero.", "danger")
            return redirect(url_for("budget.view_budget", month=month, year=year))

        budget = Budget.query.filter_by(user_id=current_user.id, month=month, year=year).first()
        if budget:
            budget.amount = amount
            flash("Budget updated successfully.", "success")
        else:
            budget = Budget(user_id=current_user.id, month=month, year=year, amount=amount)
            db.session.add(budget)
            flash("Budget created successfully.", "success")

        db.session.commit()
    except (ValueError, TypeError):
        flash("Invalid budget input.", "danger")

    return redirect(url_for("budget.view_budget", month=month, year=year))
