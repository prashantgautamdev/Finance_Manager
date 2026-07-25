"""
routes/income.py
-----------------
CRUD routes for income transactions, plus search & period filtering.
"""

from datetime import datetime, date

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import Income, INCOME_CATEGORIES
from utils.helpers import get_period_range

income_bp = Blueprint("income", __name__)


@income_bp.route("/income")
@login_required
def list_income():
    query = Income.query.filter_by(user_id=current_user.id)

    # --- filters -------------------------------------------------------
    period = request.args.get("period", "")
    category = request.args.get("category", "")
    search = request.args.get("q", "").strip()

    start, end = get_period_range(period)
    if start and end:
        query = query.filter(Income.date >= start, Income.date <= end)
    if category:
        query = query.filter(Income.category == category)
    if search:
        like = f"%{search}%"
        query = query.filter(Income.description.ilike(like))

    incomes = query.order_by(Income.date.desc(), Income.id.desc()).all()
    total = sum(i.amount for i in incomes)

    return render_template(
        "income.html",
        incomes=incomes,
        total=total,
        categories=INCOME_CATEGORIES,
        selected_period=period,
        selected_category=category,
        search=search,
    )


@income_bp.route("/income/add", methods=["POST"])
@login_required
def add_income():
    try:
        amount = float(request.form.get("amount", 0))
        category = request.form.get("category", "Other")
        description = request.form.get("description", "").strip()
        tx_date = request.form.get("date") or date.today().isoformat()
        tx_date = datetime.strptime(tx_date, "%Y-%m-%d").date()

        if amount <= 0:
            flash("Amount must be greater than zero.", "danger")
            return redirect(url_for("income.list_income"))

        income = Income(
            user_id=current_user.id,
            amount=amount,
            category=category,
            description=description,
            date=tx_date,
        )
        db.session.add(income)
        db.session.commit()
        flash("Income added successfully.", "success")
    except (ValueError, TypeError):
        flash("Invalid input. Please check the amount and date.", "danger")

    return redirect(url_for("income.list_income"))


@income_bp.route("/income/edit/<int:income_id>", methods=["POST"])
@login_required
def edit_income(income_id):
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    try:
        income.amount = float(request.form.get("amount", income.amount))
        income.category = request.form.get("category", income.category)
        income.description = request.form.get("description", income.description)
        tx_date = request.form.get("date")
        if tx_date:
            income.date = datetime.strptime(tx_date, "%Y-%m-%d").date()

        db.session.commit()
        flash("Income updated successfully.", "success")
    except (ValueError, TypeError):
        flash("Invalid input while updating income.", "danger")

    return redirect(url_for("income.list_income"))


@income_bp.route("/income/delete/<int:income_id>", methods=["POST"])
@login_required
def delete_income(income_id):
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    db.session.delete(income)
    db.session.commit()
    flash("Income deleted.", "info")
    return redirect(url_for("income.list_income"))
