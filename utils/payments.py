import streamlit as st
from utils.config import settings

def subscription_banner():
    st.info("Subscriptions are placeholder in this MVP. Integrate Stripe to enable paid plans.")
    if settings.STRIPE_PUBLIC_KEY and settings.STRIPE_SECRET_KEY:
        st.success("Stripe keys detected. You can wire up Checkout Sessions here.")
    else:
        st.caption("Provide STRIPE_PUBLIC_KEY/STRIPE_SECRET_KEY in env to enable.")

