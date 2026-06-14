"""
modules/dashboard.py
Purpose: UI Module for the Dashboard page.
Calculates and displays the Overall Placement Readiness Score, details metrics in cards,
renders progress charts using Matplotlib, manages the target job role selector,
and details recent activity log.
"""

import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

def render_dashboard(db_manager):
    st.markdown("<h1 style='text-align: center; color: #4F46E5;'>🎯 Placement Readiness Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6B7280;'>Track your readiness metrics, update your target job profile, and view analytics charts.</p>", unsafe_allow_html=True)
    st.write("---")

    user_id = st.session_state["user_id"]
    current_role = st.session_state["target_role"]

    # Target Job Selector (Allows student to change target role)
    st.markdown("### 🛠️ Target Job Profile Management")
    col_role1, col_role2 = st.columns([3, 1])
    with col_role1:
        new_role = st.selectbox(
            "Change your target job profile:",
            ["Python Developer", "Data Analyst", "AI Engineer", "Frontend Developer", "Java Developer"],
            index=["Python Developer", "Data Analyst", "AI Engineer", "Frontend Developer", "Java Developer"].index(current_role)
        )
    with col_role2:
        st.write(" ")  # Spacer for button alignment
        st.write(" ")
        if st.button("Save Profile", use_container_width=True):
            db_manager.update_user_target_role(user_id, new_role)
            st.session_state["target_role"] = new_role
            st.success("Target profile updated!")
            st.experimental_rerun()

    st.write("---")

    # --- Fetch metrics for Placement Readiness Score ---
    # 1. Resume Score (Latest)
    latest_resume = db_manager.get_latest_resume(user_id)
    resume_score = latest_resume["resume_score"] if latest_resume else 0

    # 2. Interview Score (Average)
    interviews = db_manager.get_interview_history(user_id)
    avg_interview = int(sum([x["score"] for x in interviews]) / len(interviews)) if interviews else 0

    # 3. Aptitude Score (Average)
    apt_stats = db_manager.get_aptitude_category_stats(user_id)
    avg_aptitude = int(sum(apt_stats.values()) / len(apt_stats)) if apt_stats else 0

    # 4. Skill Gap Score (Latest)
    latest_skill = db_manager.get_latest_skill_analysis(user_id, current_role)
    skill_score = latest_skill["readiness_score"] if latest_skill else 0

    # Calculate Overall Readiness (weighted average: Resume 30%, Interview 30%, Skill Gap 20%, Aptitude 20%)
    overall_readiness = int(
        (resume_score * 0.3) +
        (avg_interview * 0.3) +
        (skill_score * 0.2) +
        (avg_aptitude * 0.2)
    )

    # --- Display Overall Score Hero Metric ---
    st.markdown("### 📊 Overall Placement Readiness Score")
    col_hero1, col_hero2 = st.columns([2, 3])
    
    with col_hero1:
        # Beautiful CSS custom circle card
        color_theme = "#10B981" if overall_readiness >= 75 else "#F59E0B" if overall_readiness >= 50 else "#EF4444"
        st.markdown(
            f"""
            <div style="background-color: #F3F4F6; border-radius: 12px; padding: 25px; text-align: center; border-top: 8px solid {color_theme};">
                <span style="font-size: 1.2em; color: #4B5563; font-weight: bold; text-transform: uppercase;">Ready Rating</span>
                <h1 style="font-size: 3.5em; margin: 10px 0px; color: {color_theme};">{overall_readiness}%</h1>
                <p style="color: #6B7280; font-size: 0.9em; margin-bottom: 0px;">
                    Keep practicing interviews and complete roadmap items to reach 85%+ readiness!
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_hero2:
        # Summary description
        st.markdown("#### Category breakdown")
        st.write(f"- 📄 **Resume Fit:** `{resume_score}/100` (Weight: 30%)")
        st.write(f"- 🎙️ **Interview Performance:** `{avg_interview}/100` (Weight: 30%)")
        st.write(f"- ⚡ **Skill Match:** `{skill_score}/100` (Weight: 20%)")
        st.write(f"- ✏️ **Aptitude Mastery:** `{avg_aptitude}/100` (Weight: 20%)")

    st.write("---")

    # --- Metric Cards ---
    st.markdown("### 📈 Section-Wise Performance")
    col_c1, col_c2, col_c3, col_c4 = st.columns(4)
    with col_c1:
        st.metric(label="Resume Score", value=f"{resume_score}%" if latest_resume else "N/A")
    with col_c2:
        st.metric(label="Interview Avg", value=f"{avg_interview}%" if interviews else "N/A")
    with col_c3:
        st.metric(label="Aptitude Avg", value=f"{avg_aptitude}%" if apt_stats else "N/A")
    with col_c4:
        st.metric(label="Skill Gap Score", value=f"{skill_score}%" if latest_skill else "N/A")

    st.write("---")

    # --- Charts using Matplotlib ---
    st.markdown("### 📊 Performance Analytics")
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("#### Readiness Comparison")
        # Bar Chart
        categories = ['Resume Fit', 'Mock Interview', 'Skill Match', 'Aptitude Practice']
        scores = [resume_score, avg_interview, skill_score, avg_aptitude]
        
        fig, ax = plt.subplots(figsize=(6, 4))
        # Custom color palettes
        colors = ['#818CF8', '#34D399', '#FBBF24', '#F87171']
        bars = ax.bar(categories, scores, color=colors, edgecolor='none', width=0.6)
        
        # Style Chart
        ax.set_ylim(0, 105)
        ax.set_ylabel('Scores (%)', fontsize=10, color='#374151')
        ax.tick_params(colors='#374151', labelsize=9)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#E5E7EB')
        ax.spines['bottom'].set_color('#E5E7EB')
        ax.grid(axis='y', linestyle='--', alpha=0.5)
        
        # Add labels on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{int(height)}%',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=9, color='#374151', weight='bold')
                        
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    with col_chart2:
        st.markdown("#### Aptitude Category Strength")
        # Horizontal Bar Chart for Aptitude categories
        if apt_stats:
            cats = list(apt_stats.keys())
            cat_scores = list(apt_stats.values())
            
            fig, ax = plt.subplots(figsize=(6, 4))
            y_pos = np.arange(len(cats))
            
            bars = ax.barh(y_pos, cat_scores, color='#60A5FA', height=0.5)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(cats, fontsize=9, color='#374151')
            ax.set_xlim(0, 105)
            ax.set_xlabel('Proficiency (%)', fontsize=10, color='#374151')
            ax.tick_params(colors='#374151', labelsize=9)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['left'].set_color('#E5E7EB')
            ax.spines['bottom'].set_color('#E5E7EB')
            ax.grid(axis='x', linestyle='--', alpha=0.5)
            
            for bar in bars:
                width = bar.get_width()
                ax.annotate(f'{int(width)}%',
                            xy=(width, bar.get_y() + bar.get_height() / 2),
                            xytext=(3, 0),  # 3 points horizontal offset
                            textcoords="offset points",
                            ha='left', va='center', fontsize=9, color='#374151', weight='bold')
                            
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()
        else:
            st.info("💡 Complete practice tests under 'Aptitude Practice' to view category strengths here!")

    # --- Recent Activity Log ---
    st.write("---")
    st.markdown("### 🕒 Recent Activity Log")
    
    # Collect data from various tables
    activities = []
    
    if latest_resume:
        activities.append({
            "type": "Resume Analysis",
            "desc": f"Analyzed resume ({latest_resume['file_name']}) with score of {latest_resume['resume_score']}%",
            "date": latest_resume["created_at"]
        })
        
    for x in interviews[:3]:
        activities.append({
            "type": "Mock Interview",
            "desc": f"Completed mock interview for {x['role']} with score of {x['score']}%",
            "date": x["interview_date"]
        })
        
    apt_history = db_manager.get_aptitude_history(user_id)
    for x in apt_history[:3]:
        pct = int(x['score'] / x['total_questions'] * 100)
        activities.append({
            "type": "Aptitude Practice",
            "desc": f"Attempted {x['category']} test. Scored {x['score']}/{x['total_questions']} ({pct}%)",
            "date": x["attempt_date"]
        })
        
    # Sort activities by date descending
    activities.sort(key=lambda k: k["date"], reverse=True)
    
    if activities:
        for act in activities[:5]:
            date_formatted = datetime.fromisoformat(act["date"]).strftime("%d %b %Y, %I:%M %p")
            st.markdown(f"🗓️ **{date_formatted}** - *[{act['type']}]* {act['desc']}")
    else:
        st.write("No activity recorded. Start by uploading your resume or practicing interviews!")
