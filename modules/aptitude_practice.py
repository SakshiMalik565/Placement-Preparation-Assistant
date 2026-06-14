"""
modules/aptitude_practice.py
Purpose: UI Module for the Aptitude Practice feature.
Allows students to practice Quantitative, Logical, and Verbal MCQs.
Provides immediate solutions and explanations, and tracks category-wise scores.
"""

import streamlit as st
import json
import os

def load_aptitude_questions():
    """
    Loads predefined aptitude questions from the JSON file.
    """
    file_path = os.path.join("data", "aptitude_questions.json")
    try:
        with open(file_path, "r") as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading aptitude questions: {e}")
        return {}

def render_aptitude_practice(db_manager):
    st.markdown("<h1 style='text-align: center; color: #4F46E5;'>✏️ Aptitude Practice</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6B7280;'>Train your cognitive and quantitative reasoning. Practice category tests and analyze progress.</p>", unsafe_allow_html=True)
    st.write("---")

    user_id = st.session_state["user_id"]
    all_questions = load_aptitude_questions()
    categories = list(all_questions.keys())

    if not categories:
        st.error("No aptitude questions found in the database.")
        return

    # Session State variables for active test
    if "aptitude_active" not in st.session_state:
        st.session_state["aptitude_active"] = False
        st.session_state["apt_category"] = ""
        st.session_state["apt_questions"] = []
        st.session_state["apt_current_idx"] = 0
        st.session_state["apt_score"] = 0
        st.session_state["apt_answered"] = False  # Track if current question's answer is submitted
        st.session_state["apt_selected_option"] = None

    if not st.session_state["aptitude_active"]:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("### Choose a Topic")
            selected_cat = st.selectbox("Select Aptitude Category:", categories)
            num_qs = len(all_questions[selected_cat])
            st.write(f"This test contains **{num_qs} questions** from the topic of **{selected_cat}**.")
            st.write("You will receive step-by-step explanations immediately after answering each question.")
        
        with col2:
            st.markdown("#### Performance Summary")
            stats = db_manager.get_aptitude_category_stats(user_id)
            if stats:
                for cat, score_pct in stats.items():
                    st.write(f"**{cat}:** `{int(score_pct)}%` avg")
            else:
                st.info("No practice attempts recorded yet.")

        if st.button("🏁 Start Practice Test", use_container_width=True):
            st.session_state["aptitude_active"] = True
            st.session_state["apt_category"] = selected_cat
            st.session_state["apt_questions"] = all_questions[selected_cat]
            st.session_state["apt_current_idx"] = 0
            st.session_state["apt_score"] = 0
            st.session_state["apt_answered"] = False
            st.experimental_rerun()
            
    else:
        # Active Practice Test UI
        category = st.session_state["apt_category"]
        questions = st.session_state["apt_questions"]
        q_idx = st.session_state["apt_current_idx"]
        
        current_q = questions[q_idx]
        
        st.subheader(f"Topic: {category} | Question {q_idx + 1} of {len(questions)}")
        
        # Progress Bar
        st.progress((q_idx) / len(questions))
        
        st.info(current_q["question"])
        
        # Display options as a Radio Button Group
        # To avoid resets, we key it dynamically or control it using session state
        options = current_q["options"]
        
        # Radio button selection
        user_choice = st.radio(
            "Select the correct option:",
            options,
            index=None,
            key=f"apt_q_{q_idx}",
            disabled=st.session_state["apt_answered"]
        )

        col_act1, col_act2 = st.columns(2)
        
        with col_act1:
            if not st.session_state["apt_answered"]:
                if st.button("Check Answer", use_container_width=True, type="primary"):
                    if user_choice is None:
                        st.warning("Please select an option first!")
                    else:
                        st.session_state["apt_answered"] = True
                        selected_index = options.index(user_choice)
                        st.session_state["apt_selected_option"] = selected_index
                        if selected_index == current_q["correct_option"]:
                            st.session_state["apt_score"] += 1
                        st.experimental_rerun()
            else:
                # Answer is submitted - show correct/incorrect and next question
                selected_idx = st.session_state["apt_selected_option"]
                correct_idx = current_q["correct_option"]
                
                if selected_idx == correct_idx:
                    st.success("🎉 **Correct Answer!**")
                else:
                    st.error(f"❌ **Incorrect.** The correct answer is: **{options[correct_idx]}**")
                
                # Show Explanation Card
                st.markdown("#### 💡 Explanation")
                st.info(current_q["explanation"])
                
                # Next Question / Finish Button
                is_last_q = (q_idx + 1) >= len(questions)
                btn_label = "Finish Test" if is_last_q else "Next Question"
                
                if st.button(btn_label, use_container_width=True):
                    if is_last_q:
                        # Save score to database
                        db_manager.save_aptitude_result(
                            user_id=user_id,
                            category=category,
                            score=st.session_state["apt_score"],
                            total_questions=len(questions)
                        )
                        st.session_state["aptitude_active"] = False
                        st.session_state["aptitude_finished_data"] = {
                            "category": category,
                            "score": st.session_state["apt_score"],
                            "total": len(questions)
                        }
                    else:
                        st.session_state["apt_current_idx"] += 1
                        st.session_state["apt_answered"] = False
                        st.session_state["apt_selected_option"] = None
                    st.experimental_rerun()

        with col_act2:
            if st.button("Quit Test", use_container_width=True):
                st.session_state["aptitude_active"] = False
                st.experimental_rerun()

    # If test finished, display summary
    if "aptitude_finished_data" in st.session_state and not st.session_state["aptitude_active"]:
        data = st.session_state["aptitude_finished_data"]
        st.balloons()
        st.markdown("### 📊 Test Finished!")
        
        pct = int(data['score'] / data['total'] * 100)
        
        col_res1, col_res2 = st.columns(2)
        with col_res1:
            st.metric(label="Score", value=f"{data['score']}/{data['total']}", delta=f"{pct}%")
        with col_res2:
            rating = "Expert" if pct >= 80 else "Intermediate" if pct >= 50 else "Beginner"
            st.markdown(f"**Skill Level in {data['category']}:** `{rating}`")
            
        if st.button("Return to Menu"):
            del st.session_state["aptitude_finished_data"]
            st.experimental_rerun()

    # --- History log ---
    st.write("---")
    st.markdown("### 🕒 Practice History Log")
    history = db_manager.get_aptitude_history(user_id)
    if history:
        # Build Table
        history_data = []
        for h in history:
            pct = int(h["score"] / h["total_questions"] * 100)
            history_data.append({
                "Date": h["attempt_date"][:10],
                "Category": h["category"],
                "Correct": h["score"],
                "Total Qs": h["total_questions"],
                "Percentage (%)": f"{pct}%"
            })
        df = pd.DataFrame(history_data)
        st.table(df)
    else:
        st.info("No past attempts logged yet. Complete a practice test above!")
