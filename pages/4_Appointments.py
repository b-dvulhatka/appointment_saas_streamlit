import streamlit as st
from sqlalchemy import select
import pytz
from utils import auth
from utils.db import get_session
from utils.models import Appointment, BusinessProfile

st.set_page_config(page_title="Appointments", page_icon="📅", layout="wide")

user = auth.current_user()
if not user:
    st.info("Login to see your appointments.")
    st.page_link("pages/1_Login.py", label="Login / Sign up")
    st.stop()

st.title("📅 Your Appointments")

with get_session() as s:
    if user["role"] == "business":
        bp = s.scalars(select(BusinessProfile).where(BusinessProfile.owner_id == user["id"])).first()
        if not bp:
            st.error("No business profile found.")
            st.stop()
        appts = s.scalars(select(Appointment).where(Appointment.business_id == bp.id)).all()
        tz = pytz.timezone(bp.timezone or "UTC")
    else:
        appts = s.scalars(select(Appointment).where(Appointment.customer_id == user["id"])).all()
        tz = pytz.UTC

def fmt(a):
    return {
        "id": a.id,
        "business_id": a.business_id,
        "service_id": a.service_id,
        "customer_id": a.customer_id,
        "start_local": a.start_utc.astimezone(tz).strftime("%Y-%m-%d %H:%M"),
        "end_local": a.end_utc.astimezone(tz).strftime("%H:%M"),
        "status": a.status
    }

rows = [fmt(a) for a in appts]
st.dataframe(rows)

if user["role"] == "business":
    st.subheader("Manage")
    appt_id = st.selectbox("Appointment ID", [r["id"] for r in rows] if rows else [])
    new_status = st.selectbox("New status", ["booked","confirmed","canceled"])
    if st.button("Update status"):
        with get_session() as s:
            a = s.get(Appointment, int(appt_id))
            a.status = new_status
            s.commit()
        st.success("Updated.")
        st.rerun()
