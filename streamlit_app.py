import streamlit as st
from utils import auth, db, models
from utils.config import settings

st.set_page_config(page_title="Appointment Scheduler", page_icon="🗓", layout="wide")

# Ensure DB is initialized
db.init_db()

st.title("🗓 Appointment Scheduling SaaS")
st.write("Welcome! Use the sidebar to navigate.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("For Customers")
    st.write("- Browse businesses and book appointments")
    st.page_link("pages/3_Customer_Booking.py", label="Go to Booking")

with col2:
    st.subheader("For Businesses")
    st.write("- Manage services, availability, and appointments")
    st.page_link("pages/1_Login.py", label="Login / Sign up")

st.divider()
st.caption("Demo build. Not production-hardened. Add HTTPS, proper secrets handling, and WAF before going public.")
