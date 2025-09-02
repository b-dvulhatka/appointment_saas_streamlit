import streamlit as st
from sqlalchemy import select
from utils import auth
from utils.db import get_session
from utils.models import BusinessProfile, Service, Availability, Appointment
from utils.scheduling import business_of_user, get_services, upsert_service, list_availability, upsert_availability
from utils.payments import subscription_banner

st.set_page_config(page_title="Business Dashboard", page_icon="🏢", layout="wide")
auth.require_login(role="business")

user = auth.current_user()
bp = business_of_user(user["id"])

st.title("🏢 Business Dashboard")
subscription_banner()

colA, colB = st.columns(2)
with colA:
    st.subheader("Business Profile")
    name = st.text_input("Name", value=bp.name or "")
    desc = st.text_area("Description", value=bp.description or "", height=100)
    tz = st.text_input("Timezone (IANA)", value=bp.timezone or "UTC", help="e.g., America/Sao_Paulo, Europe/Berlin, UTC")
    if st.button("Save Profile"):
        with get_session() as s:
            b = s.get(BusinessProfile, bp.id)
            b.name = name; b.description = desc; b.timezone = tz
            s.commit()
        st.success("Saved!")

with colB:
    st.subheader("Services")
    services = get_services(bp.id)
    st.table([{"id": s.id, "name": s.name, "duration_min": s.duration_minutes, "price": s.price} for s in services])
    st.markdown("**Add / Update Service**")
    svc_id = st.selectbox("Service to update (optional)", [None] + [s.id for s in services])
    svc_name = st.text_input("Service name")
    svc_dur = st.number_input("Duration (minutes)", min_value=5, max_value=480, step=5, value=30)
    svc_price = st.number_input("Price", min_value=0.0, step=1.0, value=0.0)
    if st.button("Save Service"):
        if upsert_service(bp.id, svc_name, svc_dur, svc_price, service_id=svc_id):
            st.success("Service saved.")
            st.rerun()
        else:
            st.error("Failed to save service.")

st.divider()
st.subheader("Weekly Availability")
avs = list_availability(bp.id)
st.table([{"id": a.id, "dow": a.day_of_week, "start": a.start_time, "end": a.end_time} for a in avs])
c1, c2, c3, c4 = st.columns(4)
with c1:
    a_id = st.selectbox("Edit availability (optional)", [None] + [a.id for a in avs])
with c2:
    dow = st.selectbox("Day of week (0=Mon...6=Sun)", list(range(7)), index=0)
with c3:
    stime = st.text_input("Start (HH:MM)", value="09:00")
with c4:
    etime = st.text_input("End (HH:MM)", value="17:00")
if st.button("Save Availability"):
    if upsert_availability(bp.id, int(dow), stime, etime, availability_id=a_id):
        st.success("Availability saved.")
        st.rerun()
    else:
        st.error("Failed to save availability.")
