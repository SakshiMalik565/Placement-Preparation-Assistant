"""
modules/resume_analyzer.py
Purpose: UI Module for the Resume Analyzer feature.
Handles resume file uploads, calls the NLP engine to parse and score the resume,
displays detailed evaluations, and stores findings in the database.
"""

import streamlit as st
from nlp_engine import NLPEngine
import pandas as pd

def render_resume_analyzer(db_manager, nlp_engine):
    st.markdown("<h1 style='text-align: center; color: #4F46E5;'>📄 Resume Analyzer</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6B7280;'>Upload your PDF resume to evaluate it against your target job role and receive actionable suggestions.</p>", unsafe_allow_html=True)
    st.write("---")

    user_id = st.session_state["user_id"]
    target_role = st.session_state["target_role"]

    # Show target role info
    st.info(f"🎯 **Target Job Role:** {target_role} (You can change this in the Dashboard)")

    # Upload file
    uploaded_file = st.file_uploader("Upload your resume (PDF format only)", type=["pdf"])

    if uploaded_file is not None:
        file_name = uploaded_file.name
        
        # Display file info
        st.success(f"File uploaded: **{file_name}**")
        
        # Run analysis button
        if st.button("🚀 Analyze Resume", use_container_width=True):
            with st.spinner("Parsing resume text and executing NLP analysis..."):
                # Extract text
                raw_text = nlp_engine.extract_text_from_pdf(uploaded_file)
                
                if raw_text.startswith("Error"):
                    st.error(raw_text)
                    return
                
                # Evaluate Resume
                overall_score, matching_skills, missing_skills, similarity_score, suggestions = nlp_engine.evaluate_resume(
                    raw_text, target_role
                )
                
                # Save to database
                db_manager.save_resume(
                    user_id=user_id,
                    file_name=file_name,
                    extracted_text=raw_text,
                    resume_score=overall_score,
                    skills_found=matching_skills,
                    missing_skills=missing_skills
                )
                
                # Generate a learning roadmap for skill analysis
                learning_roadmap = generate_roadmap_steps(target_role, missing_skills)
                db_manager.save_skill_analysis(
                    user_id=user_id,
                    role=target_role,
                    readiness_score=overall_score,
                    matching_skills=matching_skills,
                    missing_skills=missing_skills,
                    learning_roadmap=learning_roadmap
                )
                
                st.session_state["resume_analyzed"] = True
                
            # --- Display Results ---
            st.balloons()
            st.markdown("### 📊 Analysis Summary")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(label="Resume Fit Score", value=f"{overall_score}/100")
            with col2:
                st.metric(label="Role Similarity", value=f"{int(similarity_score * 100)}%")
            with col3:
                st.metric(label="Skills Found", value=f"{len(matching_skills)}")
                
            st.write("---")
            
            # Skills Breakdown
            col_left, col_right = st.columns(2)
            with col_left:
                st.markdown("#### ✅ Matched Skills")
                if matching_skills:
                    for skill in matching_skills:
                        st.markdown(f"- <span style='color:green; font-weight:bold;'>{skill.title()}</span>", unsafe_allow_html=True)
                else:
                    st.write("No matching skills found. Try adding industry-specific keywords.")
                    
            with col_right:
                st.markdown("#### ❌ Missing Skills")
                if missing_skills:
                    for skill in missing_skills:
                        st.markdown(f"- <span style='color:red; font-weight:bold;'>{skill.title()}</span>", unsafe_allow_html=True)
                else:
                    st.write("Excellent! You match all the primary skills for this role.")
                    
            st.write("---")
            
            # Suggestions Card
            st.markdown("#### 💡 Improvement Suggestions")
            for sugg in suggestions:
                st.markdown(f"👉 {sugg}")

    # Show historical resume reports if any
    st.write("---")
    st.markdown("### 🕒 Latest Resume Report")
    latest_resume = db_manager.get_latest_resume(user_id)
    if latest_resume:
        st.write(f"**Filename:** {latest_resume['file_name']} | **Analyzed on:** {latest_resume['created_at'][:10]}")
        st.markdown(f"**Overall Score:** `{latest_resume['resume_score']}/100`")
        
        # Expand details
        with st.expander("Show detailed skill matches from history"):
            col_match, col_miss = st.columns(2)
            with col_match:
                st.write("**Matched:**", ", ".join([s.title() for s in latest_resume['skills_found']]))
            with col_miss:
                st.write("**Missing:**", ", ".join([s.title() for s in latest_resume['missing_skills']]))
    else:
        st.info("No resumes analyzed yet. Upload one above to get started!")

def generate_roadmap_steps(role, missing_skills):
    """
    Generates a structured dictionary list representing learning roadmap steps
    based on the role and what skills the user lacks.
    """
    roadmap = []
    
    # Generic milestones which we populate based on missing skills
    if role == "Python Developer":
        roadmap = [
            {
                "title": "Phase 1: Advanced Python Core",
                "description": "Strengthen your core. Focus on OOP concepts, writing decorators, generators, and packaging.",
                "skills": ["python", "oop", "data structures", "algorithms"]
            },
            {
                "title": "Phase 2: Web Frameworks & REST APIs",
                "description": "Build backend endpoints. Understand routing, middleware, database ORMs, and user auth.",
                "skills": ["django", "flask", "fastapi", "rest api"]
            },
            {
                "title": "Phase 3: Database & Testing",
                "description": "Learn to write raw SQL queries, manage SQLite/PostgreSQL, and write PyTest suites.",
                "skills": ["sql", "sqlite", "postgresql", "unit testing"]
            },
            {
                "title": "Phase 4: Devops & Deployment",
                "description": "Containerize your applications and track your code changes professionally.",
                "skills": ["git", "docker", "redis", "celery"]
            }
        ]
    elif role == "Data Analyst":
        roadmap = [
            {
                "title": "Phase 1: Foundations of Data Manipulation",
                "description": "Master cleaning data, importing CSV/JSON, filtering, and joining data structures.",
                "skills": ["python", "pandas", "numpy", "r"]
            },
            {
                "title": "Phase 2: Querying & Database Extraction",
                "description": "Learn relational databases and ETL pipelines. Write joins, window functions, and subqueries.",
                "skills": ["sql", "data cleaning", "etl"]
            },
            {
                "title": "Phase 3: Business Intelligence & Dashboards",
                "description": "Build interactive visualizations to show insights to stakeholders.",
                "skills": ["tableau", "power bi", "dashboard", "excel"]
            },
            {
                "title": "Phase 4: Stats & Basic Modeling",
                "description": "Understand regression, descriptive statistics, hypothesis testing, and core charts.",
                "skills": ["statistics", "probability", "matplotlib", "seaborn", "machine learning"]
            }
        ]
    elif role == "AI Engineer":
        roadmap = [
            {
                "title": "Phase 1: Mathematics & Data Prep",
                "description": "Review linear algebra, matrix operations, gradient optimization, and data preprocessing.",
                "skills": ["python", "numpy", "pandas", "linear algebra", "calculus"]
            },
            {
                "title": "Phase 2: Machine Learning & Algorithms",
                "description": "Implement classification, regression, clustering, ensemble models, and feature engineering.",
                "skills": ["scikit-learn", "machine learning", "git"]
            },
            {
                "title": "Phase 3: Deep Learning Frameworks",
                "description": "Build multi-layer perceptrons, CNNs, RNNs, and understand backpropagation.",
                "skills": ["pytorch", "tensorflow", "keras", "deep learning", "cnn", "rnn", "lstm"]
            },
            {
                "title": "Phase 4: NLP & Advanced AI",
                "description": "Study transformer architectures, HuggingFace repositories, and fine-tuning LLMs.",
                "skills": ["nlp", "computer vision", "transformers", "huggingface", "bert", "gpt", "llm"]
            }
        ]
    elif role == "Frontend Developer":
        roadmap = [
            {
                "title": "Phase 1: Semantic Markup & Styles",
                "description": "Build solid page structures, master Flexbox/Grid layouts, and handle styles.",
                "skills": ["html", "css", "bootstrap", "tailwind", "responsive design", "sass"]
            },
            {
                "title": "Phase 2: Dynamic Scripts & Frameworks",
                "description": "Learn core JavaScript, ES6 features, asynchronous calls, DOM manipulation, and TypeScript.",
                "skills": ["javascript", "typescript", "jquery"]
            },
            {
                "title": "Phase 3: Component-based UI",
                "description": "Create component trees, handle state management, hooks, and client-side routing.",
                "skills": ["react", "vue", "angular"]
            },
            {
                "title": "Phase 4: Bundlers, Packages & SSR",
                "description": "Use NPM, build pipelines, and render sites on the server for speed and SEO.",
                "skills": ["webpack", "npm", "git", "next.js"]
            }
        ]
    else: # Java Developer
        roadmap = [
            {
                "title": "Phase 1: Core Java & Data Structures",
                "description": "Master Java OOPs, exception handling, collections framework, and standard algorithms.",
                "skills": ["java", "data structures", "algorithms"]
            },
            {
                "title": "Phase 2: Database Connectivity & Persistence",
                "description": "Learn database drivers, object-relational mapping, and SQL query transactions.",
                "skills": ["sql", "hibernate", "jpa", "jdbc"]
            },
            {
                "title": "Phase 3: Microservices & Frameworks",
                "description": "Create REST APIs, set up routing, inject dependencies, and run Spring frameworks.",
                "skills": ["spring boot", "spring mvc", "microservices", "rest api"]
            },
            {
                "title": "Phase 4: Testing & Deployment Pipelines",
                "description": "Write testing suites, version control code, and run containerized deployments.",
                "skills": ["git", "maven", "gradle", "docker", "junit"]
            }
        ]
        
    # Mark which items are missing for this specific user
    custom_roadmap = []
    for step in roadmap:
        step_missing = [s for s in step["skills"] if s in missing_skills]
        # Only keep steps or modify the description to show focus areas
        focus_desc = step["description"]
        if step_missing:
            focus_desc += f"\n\n**Focus Areas (Missing Skills):** {', '.join([s.title() for s in step_missing])}"
            status = "🔴 Needs Action"
        else:
            status = "🟢 Completed"
            
        custom_roadmap.append({
            "phase": step["title"],
            "description": focus_desc,
            "status": status,
            "skills": step["skills"]
        })
        
    return custom_roadmap
