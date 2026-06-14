"""
app.py
Purpose: Main entry point for the AI Placement Preparation Assistant.
Manages page layouts, styles, routing, session authentication, and database connections.
"""

import streamlit as st
from database import DatabaseManager
from nlp_engine import NLPEngine
import auth

# --- Page Config ---
st.set_page_config(
    page_title="AI Placement Prep Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Initialize Managers ---
if "db_manager" not in st.session_state:
    st.session_state["db_manager"] = DatabaseManager()
if "nlp_engine" not in st.session_state:
    st.session_state["nlp_engine"] = NLPEngine()

db_manager = st.session_state["db_manager"]
nlp_engine = st.session_state["nlp_engine"]

# --- Custom Styling System ---
# Injects global custom CSS for a modern, sleek layout with custom buttons,
# font families (Inter/Outfit style), hover transitions, cards, and sidebar styling.
st.markdown(
    """
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Center aligning main headers */
    .main-title {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(90deg, #4F46E5 0%, #06B6D4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        text-align: center;
    }
    
    .subtitle {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    /* Metrics panel decoration */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        text-align: center;
        transition: transform 0.2s ease-in-out;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.07), 0 4px 6px -2px rgba(0, 0, 0, 0.04);
    }
    
    /* Sidebar user card */
    .sidebar-user-card {
        background-color: #EEF2F6;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #4F46E5;
        margin-bottom: 20px;
    }
    
    /* Smooth buttons */
    .stButton>button {
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: scale(1.02);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Authentication Flow ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    # Render Login / Sign Up Page
    st.markdown("<h1 class='main-title'>🎯 AI Placement Preparation Assistant</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Empower your career. Get placement-ready with interactive NLP Resume Analysis, Mock Interviews, Aptitude Practice, and Roadmaps.</p>", unsafe_allow_html=True)
    
    login_tab, signup_tab = st.tabs(["🔑 Login", "📝 Sign Up"])
    
    with login_tab:
        st.subheader("Login to your account")
        login_username = st.text_input("Username", key="login_username_input")
        login_password = st.text_input("Password", type="password", key="login_password_input")
        
        if st.button("Log In", use_container_width=True, type="primary"):
            if not login_username or not login_password:
                st.error("Please enter both username and password.")
            else:
                user = auth.authenticate_user(db_manager, login_username, login_password)
                if user:
                    st.success("Successfully logged in!")
                    st.experimental_rerun()
                else:
                    st.error("Invalid username or password.")
                    
        st.write("---")
        st.markdown("**Demo Credentials:**")
        st.code("Username: demo\nPassword: password123")
        
        # Auto-create demo account if it doesn't exist yet
        if not db_manager.get_user_by_username("demo"):
            auth.register_user(db_manager, "demo", "password123", "Demo Student", "Python Developer")
            
    with signup_tab:
        st.subheader("Register a new student account")
        reg_fullname = st.text_input("Full Name", key="reg_fullname")
        reg_username = st.text_input("Username (Unique)", key="reg_username")
        reg_password = st.text_input("Password", type="password", key="reg_password")
        reg_role = st.selectbox(
            "Select Target Job Profile:",
            ["Python Developer", "Data Analyst", "AI Engineer", "Frontend Developer", "Java Developer"],
            key="reg_role"
        )
        
        if st.button("Sign Up", use_container_width=True):
            if not reg_fullname or not reg_username or not reg_password:
                st.error("Please fill in all registration fields.")
            else:
                success = auth.register_user(db_manager, reg_username, reg_password, reg_fullname, reg_role)
                if success:
                    st.success("Registration successful! You can now log in under the Login tab.")
                else:
                    st.error("Username already exists. Please choose a different username.")

else:
    # --- Authenticated User View ---
    
    # Sidebar Navigation
    st.sidebar.markdown(
        f"""
        <div class="sidebar-user-card">
            <h4 style="margin:0px; color:#1E293B;">👋 Welcome, {st.session_state["full_name"]}!</h4>
            <span style="font-size: 0.85em; color: #4F46E5; font-weight: bold;">🎯 Target: {st.session_state["target_role"]}</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.sidebar.markdown("### Navigation")
    page = st.sidebar.radio(
        "Go to page:",
        [
            "Dashboard 🎯",
            "Resume Analyzer 📄",
            "Mock Interview 🎙️",
            "Aptitude Practice ✏️",
            "Skill Gap Analyzer ⚡"
        ]
    )
    
    # Logout button at bottom of sidebar
    st.sidebar.write("---")
    if st.sidebar.button("🚪 Log Out", use_container_width=True):
        auth.logout_user()
        
    # --- Page Router ---
    if page == "Dashboard 🎯":
        import modules.dashboard as dashboard
        dashboard.render_dashboard(db_manager)
        
    elif page == "Resume Analyzer 📄":
        import modules.resume_analyzer as resume_analyzer
        resume_analyzer.render_resume_analyzer(db_manager, nlp_engine)
        
    elif page == "Mock Interview 🎙️":
        import modules.mock_interview as mock_interview
        mock_interview.render_mock_interview(db_manager, nlp_engine)
        
    elif page == "Aptitude Practice ✏️":
        import modules.aptitude_practice as aptitude_practice
        aptitude_practice.render_aptitude_practice(db_manager)
        
    elif page == "Skill Gap Analyzer ⚡":
        import modules.skill_gap as skill_gap
        skill_gap.render_skill_gap(db_manager, nlp_engine)
