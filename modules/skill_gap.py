"""
modules/skill_gap.py
Purpose: UI Module for the Skill Gap Analyzer.
Performs analysis of user's skills against target role requirements.
Supports manual skill selection as a fallback if no resume has been uploaded yet,
and renders a customized, step-by-step roadmap indicating completed and missing modules.
"""

import streamlit as st
from nlp_engine import NLPEngine
from modules.resume_analyzer import generate_roadmap_steps

def render_skill_gap(db_manager, nlp_engine):
    st.markdown("<h1 style='text-align: center; color: #4F46E5;'>⚡ Skill Gap Analyzer</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6B7280;'>Identify missing technical competencies for your target role and explore your personalized learning path.</p>", unsafe_allow_html=True)
    st.write("---")

    user_id = st.session_state["user_id"]
    target_role = st.session_state["target_role"]
    
    st.info(f"🎯 **Target Job Role:** {target_role} (You can change this in the Dashboard)")

    # Fetch latest skill analysis from resume upload
    latest_analysis = db_manager.get_latest_skill_analysis(user_id, target_role)
    
    # Predefined skill list for manual analysis fallback
    all_role_skills = nlp_engine.role_skills.get(target_role, [])

    # If no resume analysis found, allow manual entry
    if not latest_analysis:
        st.warning("⚠️ No resume reports found for this role. You can upload a resume in the Resume Analyzer module, OR select your current skills below to run a manual gap analysis.")
        
        st.markdown("### Manual Skill Input")
        user_skills_input = st.multiselect(
            "Select skills you currently possess:",
            options=[skill.title() for skill in all_role_skills],
            default=[]
        )
        
        if st.button("Analyze Skill Gap", use_container_width=True):
            user_skills = [s.lower() for s in user_skills_input]
            matching_skills = [s for s in all_role_skills if s in user_skills]
            missing_skills = [s for s in all_role_skills if s not in user_skills]
            
            # Calculate score
            total_skills = len(all_role_skills)
            readiness = int(len(matching_skills) / total_skills * 100) if total_skills > 0 else 0
            
            # Generate roadmap
            roadmap = generate_roadmap_steps(target_role, missing_skills)
            
            # Save analysis
            db_manager.save_skill_analysis(
                user_id=user_id,
                role=target_role,
                readiness_score=readiness,
                matching_skills=matching_skills,
                missing_skills=missing_skills,
                learning_roadmap=roadmap
            )
            st.success("Skill gap analysis updated manually!")
            st.experimental_rerun()
            
    else:
        # We have a saved analysis (from resume or manual run)
        matching_skills = latest_analysis["matching_skills"]
        missing_skills = latest_analysis["missing_skills"]
        readiness_score = latest_analysis["readiness_score"]
        roadmap = latest_analysis["learning_roadmap"]
        
        # Display Readiness score
        st.markdown("### 📊 Skill Alignment Score")
        st.progress(readiness_score / 100)
        st.write(f"Your skills match **{readiness_score}%** of the requirements for a **{target_role}** role.")
        
        st.write("---")
        
        # Skills side-by-side
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("#### ✅ Skills You Have")
            if matching_skills:
                for skill in matching_skills:
                    st.markdown(f"- <span style='color:green; font-weight:bold;'>{skill.title()}</span>", unsafe_allow_html=True)
            else:
                st.write("*No matches found yet.*")
                
        with col_m2:
            st.markdown("#### ❌ Skills You Need")
            if missing_skills:
                for skill in missing_skills:
                    st.markdown(f"- <span style='color:red; font-weight:bold;'>{skill.title()}</span>", unsafe_allow_html=True)
            else:
                st.write("*Incredible! You have matched all required skills!*")
                
        st.write("---")
        
        # RENDER ROADMAP
        st.markdown("### 🗺️ Your Personalized Learning Roadmap")
        st.markdown("Follow this step-by-step roadmap to acquire missing technologies and enhance your interview readiness:")
        
        for idx, step in enumerate(roadmap):
            status = step["status"]
            # Color coding borders / titles based on status
            color = "#10B981" if "Completed" in status else "#EF4444"
            
            with st.container():
                st.markdown(
                    f"""
                    <div style="border-left: 5px solid {color}; padding: 15px; margin: 10px 0px; background-color: #F9FAFB; border-radius: 4px;">
                        <h4 style="margin: 0px 0px 5px 0px; color: #1F2937;">{step['phase']}</h4>
                        <span style="font-size: 0.85em; background-color: {color}33; color: {color}; padding: 3px 8px; border-radius: 12px; font-weight: bold;">{status}</span>
                        <p style="margin-top: 10px; color: #4B5563; white-space: pre-line;">{step['description']}</p>
                    </div>
                    """, 
                    unsafe_allow_html=True
                )
        
        # Reset analysis option
        st.write("---")
        if st.button("🔄 Reset / Recalculate Gap Analysis"):
            # Delete record
            # We can override it by displaying the manual selector
            # Just clear the latest db record for this role to let them rerun manual/resume analysis
            # We'll just let them re-select manually by running manual input directly
            # For simplicity, we can just allow them to toggle manual entry:
            st.session_state["manual_skill_edit"] = True
            
        if st.session_state.get("manual_skill_edit", False):
            st.markdown("#### Modify Skills Manually")
            user_skills_input = st.multiselect(
                "Modify current skills:",
                options=[skill.title() for skill in all_role_skills],
                default=[s.title() for s in matching_skills]
            )
            
            if st.button("Update Gap Analysis", use_container_width=True):
                user_skills = [s.lower() for s in user_skills_input]
                new_matching = [s for s in all_role_skills if s in user_skills]
                new_missing = [s for s in all_role_skills if s not in user_skills]
                new_readiness = int(len(new_matching) / len(all_role_skills) * 100) if all_role_skills else 0
                new_roadmap = generate_roadmap_steps(target_role, new_missing)
                
                db_manager.save_skill_analysis(
                    user_id=user_id,
                    role=target_role,
                    readiness_score=new_readiness,
                    matching_skills=new_matching,
                    missing_skills=new_missing,
                    learning_roadmap=new_roadmap
                )
                st.session_state["manual_skill_edit"] = False
                st.success("Analysis updated!")
                st.experimental_rerun()
