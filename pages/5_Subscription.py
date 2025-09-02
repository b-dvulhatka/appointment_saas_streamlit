import streamlit as st
from utils import auth
from utils.payments import subscription_banner

st.set_page_config(page_title="Subscription", page_icon="💳")

st.title("💳 Subscription")
auth.require_login(role="business")
subscription_banner()
st.write("Implement Stripe Checkout and webhooks here to activate paid plans.")
