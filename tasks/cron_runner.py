from datetime import datetime, timedelta
from sqlalchemy import select, and_
from utils.db import get_session
from utils.models import Appointment, BusinessProfile, User
from utils.emailer import send_email

def run():
    now = datetime.utcnow()
    soon = now + timedelta(hours=24)
    with get_session() as s:
        appts = s.scalars(select(Appointment).where(and_(Appointment.start_utc >= now, Appointment.start_utc <= soon, Appointment.status != "canceled"))).all()
        for a in appts:
            biz = s.get(BusinessProfile, a.business_id)
            cust = s.get(User, a.customer_id)
            if cust and biz:
                subj = f"Reminder: Your appointment with {biz.name}"
                body = f"Hello,\n\nThis is a reminder of your appointment on {a.start_utc} (UTC).\n\nThank you!"
                send_email(cust.email, subj, body)

if __name__ == "__main__":
    run()
