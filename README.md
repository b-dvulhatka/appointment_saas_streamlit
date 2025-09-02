# Appointment Scheduling SaaS (Streamlit + SQLAlchemy)

A minimal, production-friendly **Streamlit** multi-tenant appointment scheduling app.
Includes authentication, business profiles, services, availability, booking, and
basic email reminder infrastructure with a separate cron task.

## Features
- Email/password authentication (hashed with bcrypt)
- Roles: **business** and **customer**
- Business profile setup (timezone)
- Services & weekly availability
- Customer booking flow with available slots
- Appointments list & status control (booked/confirmed/canceled)
- Subscription plan placeholder (Stripe-ready)
- Email reminder cron script (stub)

## Stack
- Streamlit
- SQLAlchemy + SQLite (switchable to Postgres)
- Passlib (bcrypt hashing)
- python-dotenv for config
- (Optional) Stripe for payments

## Quickstart
```bash
# 1) Create and activate a venv (recommended)
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Configure environment/config
# Copy .env.example to .env and adjust values OR use .streamlit/secrets.toml
cp .env.example .env

# 4) Run app (multipage)
streamlit run streamlit_app.py
```

## Env/Secrets
You can set variables in `.env` or Streamlit secrets:
- `DATABASE_URL` (default: sqlite:///app.db)
- `SECRET_KEY` (for session cookies/signing; not cryptographic JWT here)
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM` (optional for email)
- `STRIPE_PUBLIC_KEY`, `STRIPE_SECRET_KEY` (optional)

## Cron Reminders (optional)
Run every hour/day via cron or scheduler:
```bash
python tasks/cron_runner.py
```

## Switching to Postgres
Set `DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname` and install `psycopg2-binary`.


## Visualizing
    The Emails testCustomer@test.com and testBusiness@test.com with password 123456 are created to don't have need for this creation, but you're welcome to do this.