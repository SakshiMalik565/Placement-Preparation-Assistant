"""
auth.py
Purpose: Authentication helper module.
Provides secure password hashing using the standard hashlib library.
This avoids external library dependencies like bcrypt, ensuring the project
runs flawlessly on any target machine (no native compilers needed).
"""

import hashlib
import streamlit as st

def hash_password(password):
    """
    Hashes a password using SHA-256 with a static salt to secure it.
    """
    salt = "placement_prep_salt_98765"
    salted_pwd = password + salt
    return hashlib.sha256(salted_pwd.encode('utf-8')).hexdigest()

def verify_password(password, hashed_password):
    """
    Checks if a plain password matches the stored hash.
    """
    return hash_password(password) == hashed_password

def authenticate_user(db_manager, username, password):
    """
    Verifies user credentials against the SQLite database.
    If valid, sets session state variables and returns the user dict.
    """
    user = db_manager.get_user_by_username(username)
    if user and verify_password(password, user["password_hash"]):
        st.session_state["logged_in"] = True
        st.session_state["user_id"] = user["id"]
        st.session_state["username"] = user["username"]
        st.session_state["full_name"] = user["full_name"]
        st.session_state["target_role"] = user["target_role"]
        return user
    return None

def register_user(db_manager, username, password, full_name, target_role):
    """
    Registers a new user in the database.
    """
    pwd_hash = hash_password(password)
    return db_manager.create_user(username, pwd_hash, full_name, target_role)

def logout_user():
    """
    Clears the session state to log out the user.
    """
    st.session_state["logged_in"] = False
    st.session_state["user_id"] = None
    st.session_state["username"] = None
    st.session_state["full_name"] = None
    st.session_state["target_role"] = None
    st.experimental_rerun()
