# 💰 Smart Personal Finance Manager AI

A full-stack, production-ready personal finance management web application built with **Flask**, featuring AI-powered spending predictions, interactive analytics, PDF/Excel/CSV reporting, and a modern glassmorphism UI. Built as a portfolio-grade project demonstrating full-stack engineering, data analysis, and applied machine learning.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📖 Project Overview

Smart Personal Finance Manager AI helps users track income and expenses, set monthly budgets, visualize spending patterns, and receive **AI-generated predictions** about next month's expenses and savings using a scikit-learn Linear Regression model trained on the user's own transaction history.

The application is built with a clean, modular Flask architecture (application factory + blueprints), a normalized SQLite schema, and a responsive Bootstrap 5 front end styled with a custom glassmorphism design system.

---

## ✨ Features

### 🔐 Authentication
- Register / Login / Logout
- Passwords hashed with Werkzeug (PBKDF2)
- Session management via Flask-Login (with "remember me")

### 📊 Dashboard
- Total Income, Total Expense, Remaining Balance, Savings Rate
- Monthly spending & 6-month income vs. expense trend chart
- Recent transactions feed
- Category distribution doughnut chart
- Budget status with progress bar & alerts
- AI Prediction card (next month's expense/savings + confidence score)
- Financial Health Score (0–100, rule-based & explainable)
- Achievement badges
- Quick Add buttons for income/expense

### 💵 Income & 💸 Expense Management
- Full CRUD (Add / Edit / Delete)
- Categorized (Income: Salary, Freelance, Business, Investment, Other · Expense: Food, Travel, Education, Rent, Shopping, Bills, Medical, Entertainment, Fuel, Other)
- Recurring expense flag
- Bank statement **CSV import** (bonus feature)

### 🎯 Budget Module
- Create/update a monthly budget
- Real-time progress bar with healthy / warning / exceeded states
- Budget history table

### 📈 Charts (Chart.js)
- Category distribution (doughnut)
- Income vs. expense trend (line)
- Category-wise spending (bar, analytics page)

### 🤖 AI Prediction (Machine Learning)
- Linear Regression (scikit-learn) trained on the user's monthly expense history
- Predicts next month's expense & savings
- Confidence score derived from R² of the fit
- Overspend risk classification (Low / Medium / High)
- Graceful fallback (average heuristic) when history is too short for regression

### 📄 Reports
- **PDF** report (ReportLab) — summary + full transaction history
- **Excel** report (OpenPyXL) — styled worksheet
- **CSV** report — for spreadsheets/other tools

### 🔍 Search & Filters
- Search by description
- Filter by category, and by Daily / Weekly / Monthly / Yearly period

### 🌗 Dark Mode
- One-click toggle, preference persisted per-user in the database

### 👤 Profile & Settings
- Update name/email, change password, upload profile photo
- Currency, theme and language preferences (language is "ready" — English enabled, more scaffolded)

### 🔔 Notifications
- Budget exceeded / approaching limit
- Negative balance warning
- Monthly summary indicators on the dashboard

### 📊 Analytics
- Top expense category, highest spending month
- Average daily expense, average income, savings %

### 🏆 Bonus Features
- Achievement badges (Smart Saver, Budget Master, Consistency Champ, etc.)
- Financial Health Score
- Recurring expense tracking
- Bank CSV import
- JSON data backup & restore (download/upload your full dataset)

---

## 🛠 Tech Stack

| Layer          | Technology                                   |
|----------------|-----------------------------------------------|
| Backend        | Python 3.12, Flask, Flask-Login, Flask-SQLAlchemy |
| Frontend       | HTML5, CSS3 (custom glassmorphism), Bootstrap 5, JavaScript |
| Charts         | Chart.js                                       |
| Database       | SQLite                                         |
| ML / Data      | scikit-learn, pandas, NumPy                    |
| Reporting      | ReportLab (PDF), OpenPyXL (Excel), csv (CSV)   |
| Security       | Werkzeug password hashing, session management  |

---

## 📁 Folder Structure

```
Finance_Manager/
│
├── app.py                     # Application factory & entry point
├── config.py                  # Environment-based configuration
├── extensions.py               # Shared Flask extension instances (db, login_manager)
├── models.py                   # SQLAlchemy models (User, Income, Expense, Budget, Prediction)
├── database.py                 # Standalone DB init/reset helper script
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
│
├── routes/                     # Flask blueprints
│   ├── auth.py                 # Register / Login / Logout
│   ├── dashboard.py            # Main dashboard aggregation logic
│   ├── income.py                # Income CRUD + filters
│   ├── expense.py               # Expense CRUD + filters + CSV import
│   ├── budget.py                 # Budget creation & progress tracking
│   ├── reports.py                # Analytics + PDF/Excel/CSV export
│   └── settings.py               # Profile, password, preferences, backup/restore
│
├── ml/
│   └── predictor.py              # Linear Regression prediction engine
│
├── utils/
│   └── helpers.py                # Shared helper functions (badges, filters, etc.)
│
├── templates/
│   ├── base.html                 # Shared layout: sidebar, topbar, dark mode
│   ├── dashboard.html
│   ├── income.html
│   ├── expense.html
│   ├── budget.html
│   ├── analytics.html
│   ├── settings.html
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── partials/
│   │   ├── _flash.html
│   │   ├── _export_modal.html
│   │   └── _quick_add_modals.html
│   └── errors/
│       ├── 404.html
│       └── 500.html
│
├── static/
│   ├── css/style.css             # Glassmorphism design system + dark mode
│   ├── js/main.js                # Sidebar & theme toggle logic
│   ├── js/charts.js              # Chart.js rendering
│   ├── images/default-avatar.svg
│   └── uploads/                  # User-uploaded profile photos (gitignored)
│
├── instance/                     # SQLite database file lives here (gitignored)
├── reports/                      # (optional) generated report cache folder
└── database/                     # Reserved for future DB migration scripts
```

---

## ⚙️ Installation

### Requirements
- Python 3.10+ (developed & tested on Python 3.12)
- pip

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/finance-manager-ai.git
cd finance-manager-ai
```

### 2. Create & activate a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables (optional but recommended)
```bash
cp .env.example .env
# then edit .env and set a real SECRET_KEY
```

### 5. Run the application
```bash
python app.py
```

The app will be available at **http://localhost:5000**. The SQLite database and required folders are created automatically on first run.

Alternatively, using the Flask CLI:
```bash
flask --app app run --debug
```

---

## 🗄 Database Schema

| Table       | Purpose                                              |
|-------------|-------------------------------------------------------|
| `users`     | Account credentials, profile, and preferences          |
| `income`    | Income transactions (amount, category, date, description) |
| `expense`   | Expense transactions (amount, category, date, recurring flag) |
| `budget`    | One monthly budget row per (user, month, year)          |
| `prediction`| Optional audit log of generated ML predictions          |

The database is created automatically via `db.create_all()` on first run — no manual migration step is required for local development.

---

## 📸 Screenshots

> _Add your own screenshots here after running the app locally:_

| Login | Dashboard | Analytics |
|-------|-----------|-----------|
| `screenshots/login.png` | `screenshots/dashboard.png` | `screenshots/analytics.png` |

---

## 🚀 Deployment Guide

The project is fully GitHub-ready: relative static paths, environment-variable-driven configuration, and a `requirements.txt` / `Procfile`-compatible entry point (`app:app`).

### GitHub
```bash
git init
git add .
git commit -m "Initial commit: Smart Personal Finance Manager AI"
git branch -M main
git remote add origin https://github.com/<your-username>/finance-manager-ai.git
git push -u origin main
```

### Render
1. Push your code to GitHub.
2. On [render.com](https://render.com), create a **New Web Service** and connect your repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add an environment variable `SECRET_KEY` with a strong random value.
6. Deploy — Render will build and host the app automatically.

### Railway
1. Push your code to GitHub.
2. On [railway.app](https://railway.app), create a **New Project → Deploy from GitHub repo**.
3. Railway auto-detects Python; set the start command to `gunicorn app:app` if not auto-detected.
4. Add the `SECRET_KEY` environment variable under **Variables**.
5. Deploy.

### PythonAnywhere
1. Upload your project (via Git or the Files tab).
2. Create a virtualenv and `pip install -r requirements.txt` inside it.
3. Create a new **Web App** → Manual configuration → Python 3.10+.
4. Point the WSGI file to import `app` from `app.py` (the Flask instance is named `app`).
5. Set the working directory and static file mappings (`/static/` → `static/` folder).
6. Reload the web app.

> **Note:** SQLite is file-based and fine for demos/portfolios. For a multi-instance production deployment, swap `DATABASE_URL` to a managed Postgres/MySQL instance — the SQLAlchemy models require no code changes.

---

## 🧪 Testing

Basic manual test checklist (see also `tests/` if you add pytest coverage):

- [ ] Register a new account, log in, log out
- [ ] Add income & expense entries across multiple categories
- [ ] Set a monthly budget and confirm the progress bar/alerts update correctly
- [ ] Confirm dashboard KPIs, charts and AI prediction render without errors
- [ ] Export PDF, Excel, and CSV reports and confirm they open correctly
- [ ] Toggle dark mode and refresh — preference should persist
- [ ] Upload a profile photo and change password
- [ ] Download a JSON backup, then restore it into a fresh account

To add automated tests, install `pytest` and `pytest-flask`, then create a `tests/` folder using the app factory pattern (`create_app("testing")`) with an in-memory SQLite database.

---

## 🔮 Future Improvements

- Multi-currency conversion with live exchange rates
- Recurring expense auto-generation (not just flagging)
- Push/email notifications for budget alerts
- Multi-user household/shared budgets with role-based access
- Dockerfile + docker-compose for one-command local setup
- Full i18n support (translation files for Hindi/Spanish, already scaffolded in Settings)
- Replace on-the-fly regression with a persisted, versioned ML pipeline for larger datasets

---

## 📄 License

This project is licensed under the **MIT License** — free to use, modify, and distribute for personal or commercial purposes.

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, subject to the above copyright notice and this
permission notice being included in all copies or substantial portions of
the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

**Built with ❤️ using Flask, scikit-learn, and Chart.js — a portfolio project by [Your Name].**
