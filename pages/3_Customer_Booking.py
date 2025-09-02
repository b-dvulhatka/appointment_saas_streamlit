import streamlit as st
from datetime import datetime, timedelta
import pytz
from utils import auth
from utils.scheduling import get_businesses, get_services, get_available_slots, book_appointment
from utils.db import get_session
from utils.models import BusinessProfile

st.set_page_config(page_title="Customer Booking", page_icon="🛎", layout="wide")

st.title("🛎 Book an Appointment")
biz_list = get_businesses()
if not biz_list:
    st.warning("No businesses found yet. A business must sign up first.")
    st.stop()

biz = st.selectbox("Choose a business", biz_list, format_func=lambda b: f"{b.name} ({b.timezone})")
services = get_services(biz.id)
if not services:
    st.info("This business has no services yet.")
    st.stop()

svc = st.selectbox("Service", services, format_func=lambda s: f"{s.name} ({s.duration_minutes} min)")
days = st.slider("Search availability (days ahead)", 1, 30, 7)
start_date = datetime.utcnow()

slots = get_available_slots(biz.id, svc.id, start_date=start_date, days=days)

if slots:
    st.success(f"Found {len(slots)} slots in the next {days} day(s).")
    tz = pytz.timezone(biz.timezone or "UTC")
    nice_slots = [(s.astimezone(tz).strftime('%Y-%m-%d %H:%M'), e.astimezone(tz).strftime('%H:%M'), s) for s, e in slots]
    chosen = st.selectbox("Pick a time", nice_slots, format_func=lambda x: f"{x[0]} - {x[1]} ({biz.timezone})")
    if auth.current_user():
        if st.button("Book"):
            ok = book_appointment(biz.id, svc.id, auth.current_user()["id"], start_utc=chosen[2])
            if ok:
                st.success("Appointment booked!")
            else:
                st.error("Slot no longer available.")
    else:
        st.info("You must be logged in to book.")
        st.page_link("pages/1_Login.py", label="Login / Sign up")
else:
    st.warning("No slots available. Try adjusting days/services.")
