"""
routes/reports.py
-------------------
Analytics page plus PDF / Excel / CSV report generation using ReportLab,
OpenPyXL and Python's built-in csv module.
"""

import csv
import io
from datetime import date

from flask import Blueprint, render_template, send_file, request
from flask_login import login_required, current_user
from sqlalchemy import extract

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

from extensions import db
from models import Income, Expense
from utils.helpers import currency_symbol

reports_bp = Blueprint("reports", __name__)


def _get_all_transactions(user_id):
    incomes = Income.query.filter_by(user_id=user_id).order_by(Income.date.desc()).all()
    expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()

    rows = []
    for i in incomes:
        rows.append({"date": i.date, "type": "Income", "category": i.category, "description": i.description or "", "amount": i.amount})
    for e in expenses:
        rows.append({"date": e.date, "type": "Expense", "category": e.category, "description": e.description or "", "amount": e.amount})

    rows.sort(key=lambda r: r["date"], reverse=True)
    return rows


@reports_bp.route("/analytics")
@login_required
def analytics():
    user_id = current_user.id

    total_income = db.session.query(db.func.coalesce(db.func.sum(Income.amount), 0)).filter_by(user_id=user_id).scalar()
    total_expense = db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0)).filter_by(user_id=user_id).scalar()
    savings_pct = round(((total_income - total_expense) / total_income) * 100, 1) if total_income > 0 else 0.0

    top_category_row = (
        db.session.query(Expense.category, db.func.sum(Expense.amount))
        .filter_by(user_id=user_id)
        .group_by(Expense.category)
        .order_by(db.func.sum(Expense.amount).desc())
        .first()
    )
    top_category = top_category_row[0] if top_category_row else "N/A"

    monthly_totals = (
        db.session.query(extract("year", Expense.date), extract("month", Expense.date), db.func.sum(Expense.amount))
        .filter_by(user_id=user_id)
        .group_by(extract("year", Expense.date), extract("month", Expense.date))
        .all()
    )
    highest_month_row = max(monthly_totals, key=lambda r: r[2]) if monthly_totals else None
    highest_month = f"{int(highest_month_row[1])}/{int(highest_month_row[0])}" if highest_month_row else "N/A"

    expense_count = db.session.query(db.func.count(Expense.id)).filter_by(user_id=user_id).scalar()
    days_tracked = max((date.today() - min((e.date for e in Expense.query.filter_by(user_id=user_id).all()), default=date.today())).days, 1)
    avg_daily_expense = round(total_expense / days_tracked, 2) if expense_count else 0.0

    income_count = db.session.query(db.func.count(Income.id)).filter_by(user_id=user_id).scalar()
    avg_income = round(total_income / income_count, 2) if income_count else 0.0

    category_rows = (
        db.session.query(Expense.category, db.func.sum(Expense.amount))
        .filter_by(user_id=user_id)
        .group_by(Expense.category)
        .order_by(db.func.sum(Expense.amount).desc())
        .all()
    )

    return render_template(
        "analytics.html",
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        savings_pct=savings_pct,
        top_category=top_category,
        highest_month=highest_month,
        avg_daily_expense=avg_daily_expense,
        avg_income=avg_income,
        category_rows=category_rows,
    )


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
@reports_bp.route("/reports/csv")
@login_required
def export_csv():
    rows = _get_all_transactions(current_user.id)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Date", "Type", "Category", "Description", "Amount"])
    for r in rows:
        writer.writerow([r["date"].isoformat(), r["type"], r["category"], r["description"], r["amount"]])

    byte_buffer = io.BytesIO(buffer.getvalue().encode("utf-8"))
    byte_buffer.seek(0)
    filename = f"finance_report_{date.today().isoformat()}.csv"
    return send_file(byte_buffer, mimetype="text/csv", as_attachment=True, download_name=filename)


# ---------------------------------------------------------------------------
# Excel export
# ---------------------------------------------------------------------------
@reports_bp.route("/reports/excel")
@login_required
def export_excel():
    rows = _get_all_transactions(current_user.id)

    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"

    headers = ["Date", "Type", "Category", "Description", "Amount"]
    header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row_idx, r in enumerate(rows, start=2):
        ws.cell(row=row_idx, column=1, value=r["date"].isoformat())
        ws.cell(row=row_idx, column=2, value=r["type"])
        ws.cell(row=row_idx, column=3, value=r["category"])
        ws.cell(row=row_idx, column=4, value=r["description"])
        ws.cell(row=row_idx, column=5, value=r["amount"])

    for col_letter, width in zip("ABCDE", [14, 12, 16, 36, 14]):
        ws.column_dimensions[col_letter].width = width

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    filename = f"finance_report_{date.today().isoformat()}.xlsx"
    return send_file(
        buffer,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename,
    )


# ---------------------------------------------------------------------------
# PDF export
# ---------------------------------------------------------------------------
@reports_bp.route("/reports/pdf")
@login_required
def export_pdf():
    user = current_user
    rows = _get_all_transactions(user.id)
    symbol = currency_symbol(user.currency)

    total_income = sum(r["amount"] for r in rows if r["type"] == "Income")
    total_expense = sum(r["amount"] for r in rows if r["type"] == "Expense")
    balance = total_income - total_expense

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#4F46E5"))
    normal = styles["Normal"]

    elements = [
        Paragraph("Smart Personal Finance Manager AI", title_style),
        Paragraph(f"Financial Report for {user.name}", styles["Heading2"]),
        Paragraph(f"Generated on {date.today().strftime('%d %B %Y')}", normal),
        Spacer(1, 0.5 * cm),
    ]

    summary_data = [
        ["Total Income", f"{symbol}{total_income:,.2f}"],
        ["Total Expense", f"{symbol}{total_expense:,.2f}"],
        ["Net Balance", f"{symbol}{balance:,.2f}"],
    ]
    summary_table = Table(summary_data, colWidths=[8 * cm, 8 * cm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF2FF")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 0.8 * cm))
    elements.append(Paragraph("Transaction History", styles["Heading2"]))
    elements.append(Spacer(1, 0.3 * cm))

    table_data = [["Date", "Type", "Category", "Description", "Amount"]]
    for r in rows[:200]:  # cap for very large histories
        table_data.append(
            [r["date"].isoformat(), r["type"], r["category"], (r["description"] or "")[:40], f"{symbol}{r['amount']:,.2f}"]
        )

    tx_table = Table(table_data, colWidths=[2.6 * cm, 2.4 * cm, 3 * cm, 6 * cm, 3 * cm], repeatRows=1)
    tx_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    elements.append(tx_table)

    doc.build(elements)
    buffer.seek(0)
    filename = f"finance_report_{date.today().isoformat()}.pdf"
    return send_file(buffer, mimetype="application/pdf", as_attachment=True, download_name=filename)
