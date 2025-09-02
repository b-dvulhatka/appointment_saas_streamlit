import streamlit as st
from passlib.hash import bcrypt
from sqlalchemy import select
from utils.db import get_session
from utils.models import User, BusinessProfile

def hash_password(pw: str) -> str:
    return bcrypt.hash(pw)

def verify_password(pw: str, hashed: str) -> bool:
    return bcrypt.verify(pw, hashed)

def current_user():
    return st.session_state.get("user")

def require_login(role: str | None = None):
    user = current_user()
    if not user:
        st.error("You must be logged in.")
        st.stop()
    if role and user.get("role") != role:
        st.error(f"Only {role} users can access this page.")
        st.stop()

def login(email: str, password: str) -> bool:
    with get_session() as s:
        user = s.scalar(select(User).where(User.email == email))
        if user and verify_password(password, user.password_hash):
            st.session_state["user"] = {"id": user.id, "email": user.email, "role": user.role}
            return True
    return False

def signup(email: str, password: str, role: str = "customer") -> bool:
    with get_session() as s:
        existing = s.scalar(select(User).where(User.email == email))
        if existing:
            st.error("Email already registered.")
            return False
        u = User(email=email, password_hash=hash_password(password), role=role)
        s.add(u)
        s.commit()
        # If business owner, also create blank BusinessProfile
        if role == "business":
            bp = BusinessProfile(owner_id=u.id, name=email.split("@")[0].title(), description="", timezone="UTC")
            s.add(bp)
            s.commit()
        st.success("Account created. You can login now.")
        return True

def logout():
    st.session_state.pop("user", None)
