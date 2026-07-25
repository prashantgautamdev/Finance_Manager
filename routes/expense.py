"""
routes/expense.py
------------------
CRUD routes for expense transactions, plus search, category & period
filtering, and recurring-expense support.
"""

import csv
import io
from datetime import datetime, date

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import Expense, EXPENSE_CATEGORIES
from utils.helpers import get_period_range

expense_bp = Blueprint("expense", __name__)


@expense_bp.route("/expense")
@login_required
def list_expense():
    query = Expense.query.filter_by(user_id=current_user.id)

    period = request.args.get("period", "")
    category = request.args.get("category", "")
    search = request.args.get("q", "").strip()

    start, end = get_period_range(period)
    if start and end:
        query = query.filter(Expense.date >= start, Expense.date <= end)
    if category:
        query = query.filter(Expense.category == category)
    if search:
        like = f"%{search}%"
        query = query.filter(Expense.description.ilike(like))

    expenses = query.order_by(Expense.date.desc(), Expense.id.desc()).all()
    total = sum(e.amount for e in expenses)

    return render_template(
        "expense.html",
        expenses=expenses,
        total=total,
        categories=EXPENSE_CATEGORIES,
        selected_period=period,
        selected_category=category,
        search=search,
    )


@expense_bp.route("/expense/add", methods=["POST"])
@login_required
def add_expense():
    try:
        amount = float(request.form.get("amount", 0))
        category = request.form.get("category", "Other")
        description = request.form.get("description", "").strip()
        recurring = bool(request.form.get("recurring"))
        tx_date = request.form.get("date") or date.today().isoformat()
        tx_date = datetime.strptime(tx_date, "%Y-%m-%d").date()

        if amount <= 0:
            flash("Amount must be greater than zero.", "danger")
            return redirect(url_for("expense.list_expense"))

        expense = Expense(
            user_id=current_user.id,
            amount=amount,
            category=category,
            description=description,
            date=tx_date,
            recurring=recurring,
        )
        db.session.add(expense)
        db.session.commit()
        flash("Expense added successfully.", "success")
    except (ValueError, TypeError):
        flash("Invalid input. Please check the amount and date.", "danger")

    return redirect(url_for("expense.list_expense"))


@expense_bp.route("/expense/edit/<int:expense_id>", methods=["POST"])
@login_required
def edit_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    try:
        expense.amount = float(request.form.get("amount", expense.amount))
        expense.category = request.form.get("category", expense.category)
        expense.description = request.form.get("description", expense.description)
        expense.recurring = bool(request.form.get("recurring"))
        tx_date = request.form.get("date")
        if tx_date:
            expense.date = datetime.strptime(tx_date, "%Y-%m-%d").date()

        db.session.commit()
        flash("Expense updated successfully.", "success")
    except (ValueError, TypeError):
        flash("Invalid input while updating expense.", "danger")

    return redirect(url_for("expense.list_expense"))


@expense_bp.route("/expense/delete/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash("Expense deleted.", "info")
    return redirect(url_for("expense.list_expense"))


@expense_bp.route("/expense/import", methods=["POST"])
@login_required
def import_csv():
    """
    Bank CSV import (bonus feature). Expects a CSV with headers:
    date, category, description, amount   (case-insensitive, order-free)
    """
    file = request.files.get("bank_csv")
    if not file or file.filename == "":
        flash("Please choose a CSV file to import.", "warning")
        return redirect(url_for("expense.list_expense"))

    try:
        stream = io.StringIO(file.stream.read().decode("utf-8-sig"))
        reader = csv.DictReader(stream)
        reader.fieldnames = [f.strip().lower() for f in reader.fieldnames]

        imported = 0
        skipped = 0
        for row in reader:
            try:
                amount = abs(float(row.get("amount", 0)))
                tx_date = datetime.strptime(row.get("date", "").strip(), "%Y-%m-%d").date()
                category = (row.get("category") or "Other").strip().title()
                if category not in EXPENSE_CATEGORIES:
                    category = "Other"
                description = (row.get("description") or "Imported transaction").strip()

                db.session.add(
                    Expense(
                        user_id=current_user.id,
                        amount=amount,
                        category=category,
                        description=description,
                        date=tx_date,
                    )
                )
                imported += 1
            except (ValueError, TypeError):
                skipped += 1
                continue

        db.session.commit()
        flash(f"Imported {imported} transactions ({skipped} skipped due to formatting issues).", "success")
    except Exception:
        flash("Could not read the CSV file. Ensure it has date, category, description, amount columns.", "danger")

    return redirect(url_for("expense.list_expense"))
