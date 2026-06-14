"""
modules/mock_interview.py
Purpose: UI Module for Mock Interviews.
Allows students to select a job role, answers generated questions, grades responses
using local NLP similarity & keyword checking, and logs performance history.
"""

import streamlit as st
import json
import os
from nlp_engine import NLPEngine

def load_interview_questions():
    """
    Loads predefined interview questions from the JSON file.
    """
    file_path = os.path.join("data", "interview_questions.json")
    try:
        with open(file_path, "r") as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading interview questions: {e}")
        return {}

def render_mock_interview(db_manager, nlp_engine):
    st.markdown("<h1 style='text-align: center; color: #4F46E5;'>🎙️ AI Mock Interview</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6B7280;'>Practice standard interview questions, get instant evaluation, keyword gaps, and conceptual scoring.</p>", unsafe_allow_html=True)
    st.write("---")

    user_id = st.session_state["user_id"]
    default_role = st.session_state["target_role"]

    # Load questions
    all_questions = load_interview_questions()
    available_roles = list(all_questions.keys())

    if not available_roles:
        st.error("No interview questions found in the database.")
        return

    # Check if target role has questions, else fallback
    selected_role = default_role if default_role in available_roles else available_roles[0]

    # Initialize session state for mock interview
    if "interview_active" not in st.session_state:
        st.session_state["interview_active"] = False
        st.session_state["current_q_idx"] = 0
        st.session_state["questions"] = []
        st.session_state["responses"] = []
        st.session_state["scores"] = []
        st.session_state["feedbacks"] = []

    # UI before starting interview
    if not st.session_state["interview_active"]:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("### Start a Mock Interview Session")
            role_choice = st.selectbox(
                "Select a Role for the Interview:",
                available_roles,
                index=available_roles.index(selected_role)
            )
            st.write(f"The interview consists of 3 random or standard questions for the **{role_choice}** role.")
            st.write("Each response is evaluated on keyword coverage, length, and similarity to standard ideal answers.")
        
        with col2:
            st.markdown("#### Interview Rules")
            st.markdown("1. Be clear and specific.\n2. Write answers containing technical terms.\n3. Keep length between 30 and 120 words for best scoring.")

        if st.button("🚀 Start Interview", use_container_width=True):
            # Select first 3 questions of this role
            role_qs = all_questions[role_choice]
            # Take up to 3 questions
            st.session_state["questions"] = role_qs[:3]
            st.session_state["interview_active"] = True
            st.session_state["current_q_idx"] = 0
            st.session_state["responses"] = []
            st.session_state["scores"] = []
            st.session_state["feedbacks"] = []
            st.session_state["interview_role"] = role_choice
            st.experimental_rerun()
            
    # Active interview session UI
    else:
        questions = st.session_state["questions"]
        q_idx = st.session_state["current_q_idx"]
        role = st.session_state["interview_role"]
        
        st.subheader(f"Session: {role} (Question {q_idx + 1} of {len(questions)})")
        
        # Progress Bar
        progress_pct = (q_idx) / len(questions)
        st.progress(progress_pct)
        
        current_question = questions[q_idx]
        st.info(current_question["question"])
        
        # Answer Input
        user_answer = st.text_area(
            "Write your answer here:",
            key=f"answer_q_{q_idx}",
            height=150,
            placeholder="Type your answer, utilizing proper industry terms..."
        )
        
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("Submit Answer", use_container_width=True, type="primary"):
                if not user_answer.strip():
                    st.warning("Please type an answer before submitting.")
                else:
                    # Evaluate Answer
                    score, feedback = nlp_engine.evaluate_answer(
                        user_answer,
                        current_question["ideal_answer"],
                        current_question["keywords"]
                    )
                    
                    # Store results in session
                    st.session_state["responses"].append(user_answer)
                    st.session_state["scores"].append(score)
                    st.session_state["feedbacks"].append(feedback)
                    
                    # Go to next question
                    st.session_state["current_q_idx"] += 1
                    
                    if st.session_state["current_q_idx"] >= len(questions):
                        # Interview finished! Save to DB
                        final_score = int(sum(st.session_state["scores"]) / len(questions))
                        
                        # Pack feedback data to serialize
                        interview_log = {
                            "questions": [q["question"] for q in questions],
                            "user_answers": st.session_state["responses"],
                            "scores": st.session_state["scores"],
                            "feedbacks": st.session_state["feedbacks"]
                        }
                        
                        db_manager.save_interview_result(
                            user_id=user_id,
                            role=role,
                            score=final_score,
                            feedback=interview_log
                        )
                        
                        st.session_state["interview_active"] = False
                        st.session_state["interview_finished_data"] = {
                            "role": role,
                            "final_score": final_score,
                            "log": interview_log
                        }
                    st.experimental_rerun()
                    
        with col_btn2:
            if st.button("Quit Interview", use_container_width=True):
                st.session_state["interview_active"] = False
                st.experimental_rerun()

    # If interview just completed, display results
    if "interview_finished_data" in st.session_state and not st.session_state["interview_active"]:
        data = st.session_state["interview_finished_data"]
        st.balloons()
        st.markdown("### 🎉 Interview Completed!")
        
        col_score, col_status = st.columns(2)
        with col_score:
            st.metric(label="Overall Performance Score", value=f"{data['final_score']}/100")
        with col_status:
            performance = "Excellent" if data['final_score'] >= 80 else "Good (Room for improvement)" if data['final_score'] >= 50 else "Needs Practice"
            st.markdown(f"**Performance Rating:** `{performance}`")
            
        st.write("---")
        st.markdown("#### Detailed Question Breakdown")
        
        log = data["log"]
        for i in range(len(log["questions"])):
            with st.expander(f"Q{i+1}: {log['questions'][i]} - Score: **{log['scores'][i]}/100**"):
                st.write(f"**Your Answer:** {log['user_answers'][i]}")
                st.write(f"**Evaluation Feedback:** {log['feedbacks'][i]['details']}")
                st.markdown(f"**Length Check:** *{log['feedbacks'][i]['length_feedback']}*")
                
                # Show keywords match
                matched = log['feedbacks'][i]['matched_keywords']
                missed = log['feedbacks'][i]['missing_keywords']
                
                col_match, col_miss = st.columns(2)
                with col_match:
                    st.markdown(f"✅ **Matched Keywords:** {', '.join(matched) if matched else 'None'}")
                with col_miss:
                    st.markdown(f"❌ **Missed Keywords:** {', '.join(missed) if missed else 'None'}")
                    
        if st.button("Close Results & Return"):
            del st.session_state["interview_finished_data"]
            st.experimental_rerun()

    # --- Historical Interview Attempts ---
    st.write("---")
    st.markdown("### 🕒 Interview Attempt History")
    history = db_manager.get_interview_history(user_id)
    if history:
        for idx, attempt in enumerate(history):
            with st.expander(f"Attempt: {attempt['role']} | Score: **{attempt['score']}/100** | Date: {attempt['interview_date'][:10]}"):
                log = attempt["feedback"]
                for i in range(len(log["questions"])):
                    st.markdown(f"**Q{i+1}:** {log['questions'][i]}")
                    st.write(f"*Your Answer:* {log['user_answers'][i]}")
                    st.write(f"*Score:* **{log['scores'][i]}/100**")
                    st.write(f"*Details:* {log['feedbacks'][i]['details']}")
                    st.write("---")
    else:
        st.info("No interview history found. Take your first mock interview above!")
