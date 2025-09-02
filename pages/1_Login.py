import streamlit as st
from utils import auth

st.set_page_config(page_title="Login", page_icon="🔐")

st.title("🔐 Login / Sign up")

tab1, tab2 = st.tabs(["Login", "Sign up"])

with tab1:
    email = st.text_input("Email", key="login_email")
    pw = st.text_input("Password", type="password", key="login_pw")
    if st.button("Login"):
        if auth.login(email, pw):
            st.success("Logged in!")
            st.switch_page("pages/2_Business_Dashboard.py")
        else:
            st.error("Invalid credentials.")

with tab2:
    email2 = st.text_input("Email", key="signup_email")
    pw2 = st.text_input("Password", type="password", key="signup_pw")
    role = st.selectbox("Role", ["customer", "business"], index=1)
    if st.button("Create account"):
        if auth.signup(email2, pw2, role=role):
            st.success("Account created. Please login.")

if auth.current_user():
    st.divider()
    st.write("Current session:", auth.current_user())
    if st.button("Logout"):
        auth.logout()
        st.rerun()
