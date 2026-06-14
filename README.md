# AI Placement Preparation Assistant 🎯

A localized, offline-first web application designed to help final-year Computer Science students prepare for technical placements and interviews. Built with Python, Streamlit, SQLite, and Scikit-Learn/NLTK.

---

## 🚀 Setup & Execution Instructions

Follow these simple steps to set up and run the application on your local machine:

### Prerequisites
*   **Python 3.8+** (Tested on Python 3.11.5)
*   **pip** (Python package installer)

### Step 1: Install Dependencies
Open your terminal/command prompt in the project root directory and run the following command:

```bash
# Windows (Standard Launcher)
py -3 -m pip install -r requirements.txt

# macOS / Linux / Git Bash
pip install -r requirements.txt
```

### Step 2: Start the Application
Run the Streamlit server to open the web dashboard:

```bash
# Windows
py -3 -m streamlit run app.py

# macOS / Linux / Git Bash
streamlit run app.py
```

Streamlit will launch a local server and automatically open the application in your default web browser (usually at `http://localhost:8501`).

### Step 3: Log In / Sign Up
*   Use the **Sign Up** tab to register a new student account and set your desired job profile.
*   Alternatively, log in with the preloaded **Demo Student** credentials:
    *   **Username:** `demo`
    *   **Password:** `password123`

---

## 📂 Project Structure

```
AI Placement Preparation Assistant/
│
├── app.py                     # Main Streamlit web application & router
├── requirements.txt           # Python library dependencies
├── database.py                # DatabaseManager class (OOP-based SQLite operations)
├── nlp_engine.py              # NLPEngine class (PDF parsing, text cleaning, similarity, grading)
├── auth.py                    # Session authentication and secure password hashing helper
│
├── data/                      # Local JSON Question Banks
│   ├── interview_questions.json  # Predefined interview Q&As & keywords per role
│   └── aptitude_questions.json   # MCQ questions, options & explanations
│
└── modules/                   # Individual Feature views
    ├── dashboard.py           # Dashboard stats & Matplotlib analytics
    ├── resume_analyzer.py     # PDF resume parsing & suggestion report interface
    ├── mock_interview.py      # Interactive interview loop & scoring feedback
    ├── aptitude_practice.py   # MCQ testing, solutions & historical performance logs
    └── skill_gap.py           # Skill gap coverage and dynamic learning roadmaps
```

---

## ⚡ Key Features & Algorithms Used

1.  **Resume Analyzer (NLP & PDF Parsing)**:
    *   Extracts text using `PyPDF2`.
    *   Uses `NLTK` to clean, tokenize, and lemmatize text (offline fallbacks included).
    *   Matches skills against target job rules and uses **TF-IDF + Cosine Similarity** to calculate resume-to-role match percentages.
2.  **Mock Interview Module (Hybrid Answer Grading)**:
    *   Generates technical interview questions for Python Developer, Data Analyst, or AI Engineer roles.
    *   Evaluates written responses based on **Cosine Similarity (40%)**, **Technical Keyword Presence (40%)**, and **Length Constraints (20%)** to simulate real-world human interviewer grading.
3.  **Aptitude Practice Module**:
    *   Covers Quantitative, Logical, and Verbal reasoning categories.
    *   Tracks average category proficiency and prints step-by-step solutions for immediate learning.
4.  **Skill Gap & Learning Roadmap**:
    *   Highlights missing technologies and maps them directly to a 4-stage progress curriculum showing completed vs. pending tasks.
5.  **Interactive Dashboard**:
    *   Weighted placement readiness score (30% Resume + 30% Interview + 20% Skills + 20% Aptitude).
    *   Renders visual performance charts using `Matplotlib`.

---

## 🎓 Academic Presentation Resources
For final-year project reviews, presentations, or viva preparation:
*   A **Complete Architecture Diagram**, **Database Entity Relationship (ER) Schema**, **Detailed Workflows**, and **Likely Viva Questions** are fully detailed in [walkthrough.md](file:///C:/Users/HP/.gemini/antigravity/brain/a756f22c-15e0-4058-ad22-00111d1d60af/walkthrough.md). Make sure to read it before presenting this project in college interviews!
