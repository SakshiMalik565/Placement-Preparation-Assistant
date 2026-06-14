"""
database.py
Purpose: Handles all SQLite database operations for the AI Placement Preparation Assistant.
Uses Object-Oriented Programming (OOP) principles to encapsulate database transactions.
Every table is created automatically during initialization if it does not already exist.
"""

import sqlite3
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path="placement_prep.db"):
        """
        Initializes the database connection and creates the necessary tables.
        """
        self.db_path = db_path
        self.init_db()

    def _get_connection(self):
        """
        Helper method to create and return a database connection.
        Enables row factory for returning dictionary-like rows.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """
        Creates all required tables if they do not exist.
        Each table represents a key component of the placement assistant.
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # 1. Users Table: Stores user credentials and target roles.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                target_role TEXT NOT NULL DEFAULT 'Python Developer',
                created_at TEXT NOT NULL
            )
        """)

        # 2. Resumes Table: Stores extracted text and evaluation results for resumes.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                extracted_text TEXT NOT NULL,
                resume_score INTEGER NOT NULL,
                skills_found TEXT NOT NULL, -- JSON string representing list of skills
                missing_skills TEXT NOT NULL, -- JSON string representing list of skills
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # 3. Interview Results Table: Logs scores and details of mock interviews.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interview_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                score INTEGER NOT NULL,
                feedback TEXT NOT NULL, -- JSON string containing detailed Q&A feedback
                interview_date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # 4. Aptitude Results Table: Tracks MCQ performance.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS aptitude_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                attempt_date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # 5. Skill Analysis Table: Holds gap analysis and learning roadmaps.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS skill_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                readiness_score INTEGER NOT NULL,
                matching_skills TEXT NOT NULL, -- JSON string
                missing_skills TEXT NOT NULL, -- JSON string
                learning_roadmap TEXT NOT NULL, -- JSON string of steps
                updated_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        conn.commit()
        conn.close()

    # --- User Operations ---

    def create_user(self, username, password_hash, full_name, target_role="Python Developer"):
        """
        Creates a new user record. Returns True if successful, False if username exists.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        created_at = datetime.now().isoformat()
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, full_name, target_role, created_at) VALUES (?, ?, ?, ?, ?)",
                (username, password_hash, full_name, target_role, created_at)
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Username already exists
        finally:
            conn.close()

    def get_user_by_username(self, username):
        """
        Retrieves a user by username.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_user_by_id(self, user_id):
        """
        Retrieves a user by database ID.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def update_user_target_role(self, user_id, target_role):
        """
        Updates the student's desired job role.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET target_role = ? WHERE id = ?",
            (target_role, user_id)
        )
        conn.commit()
        conn.close()

    # --- Resume Operations ---

    def save_resume(self, user_id, file_name, extracted_text, resume_score, skills_found, missing_skills):
        """
        Saves resume parsing and evaluation results.
        Skills are passed as lists and saved as JSON strings.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        created_at = datetime.now().isoformat()
        skills_found_json = json.dumps(skills_found)
        missing_skills_json = json.dumps(missing_skills)

        cursor.execute(
            """INSERT INTO resumes (user_id, file_name, extracted_text, resume_score, skills_found, missing_skills, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user_id, file_name, extracted_text, resume_score, skills_found_json, missing_skills_json, created_at)
        )
        conn.commit()
        conn.close()

    def get_latest_resume(self, user_id):
        """
        Retrieves the most recently uploaded resume metadata and evaluation results.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM resumes WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            data = dict(row)
            data["skills_found"] = json.loads(data["skills_found"])
            data["missing_skills"] = json.loads(data["missing_skills"])
            return data
        return None

    # --- Interview Operations ---

    def save_interview_result(self, user_id, role, score, feedback):
        """
        Saves a mock interview attempt. Feedback is stored as a JSON string containing question-wise grading.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        interview_date = datetime.now().isoformat()
        feedback_json = json.dumps(feedback)

        cursor.execute(
            """INSERT INTO interview_results (user_id, role, score, feedback, interview_date)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, role, score, feedback_json, interview_date)
        )
        conn.commit()
        conn.close()

    def get_interview_history(self, user_id):
        """
        Retrieves all past interview attempts for a user.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM interview_results WHERE user_id = ? ORDER BY interview_date DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        history = []
        for row in rows:
            data = dict(row)
            data["feedback"] = json.loads(data["feedback"])
            history.append(data)
        return history

    # --- Aptitude Operations ---

    def save_aptitude_result(self, user_id, category, score, total_questions):
        """
        Saves the result of an aptitude practice test.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        attempt_date = datetime.now().isoformat()

        cursor.execute(
            """INSERT INTO aptitude_results (user_id, category, score, total_questions, attempt_date)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, category, score, total_questions, attempt_date)
        )
        conn.commit()
        conn.close()

    def get_aptitude_history(self, user_id):
        """
        Retrieves all past aptitude practice attempts.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM aptitude_results WHERE user_id = ? ORDER BY attempt_date DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_aptitude_category_stats(self, user_id):
        """
        Aggregates aptitude results by category to compute average proficiency.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT category, SUM(score) as total_score, SUM(total_questions) as total_q
               FROM aptitude_results WHERE user_id = ? GROUP BY category""",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return {row["category"]: (row["total_score"] / row["total_q"] * 100) if row["total_q"] > 0 else 0 for row in rows}

    # --- Skill Analysis Operations ---

    def save_skill_analysis(self, user_id, role, readiness_score, matching_skills, missing_skills, learning_roadmap):
        """
        Saves or updates a skill gap analysis for a specific target role.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        updated_at = datetime.now().isoformat()
        matching_json = json.dumps(matching_skills)
        missing_json = json.dumps(missing_skills)
        roadmap_json = json.dumps(learning_roadmap)

        # We will keep only the latest analysis per role for a user
        cursor.execute(
            "SELECT id FROM skill_analysis WHERE user_id = ? AND role = ?",
            (user_id, role)
        )
        row = cursor.fetchone()

        if row:
            cursor.execute(
                """UPDATE skill_analysis
                   SET readiness_score = ?, matching_skills = ?, missing_skills = ?, learning_roadmap = ?, updated_at = ?
                   WHERE id = ?""",
                (readiness_score, matching_json, missing_json, roadmap_json, updated_at, row["id"])
            )
        else:
            cursor.execute(
                """INSERT INTO skill_analysis (user_id, role, readiness_score, matching_skills, missing_skills, learning_roadmap, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, role, readiness_score, matching_json, missing_json, roadmap_json, updated_at)
            )
        conn.commit()
        conn.close()

    def get_latest_skill_analysis(self, user_id, role=None):
        """
        Gets the latest skill analysis for a user. If role is provided, gets for that role.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        if role:
            cursor.execute(
                "SELECT * FROM skill_analysis WHERE user_id = ? AND role = ? ORDER BY updated_at DESC LIMIT 1",
                (user_id, role)
            )
        else:
            cursor.execute(
                "SELECT * FROM skill_analysis WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1",
                (user_id,)
            )
        row = cursor.fetchone()
        conn.close()
        if row:
            data = dict(row)
            data["matching_skills"] = json.loads(data["matching_skills"])
            data["missing_skills"] = json.loads(data["missing_skills"])
            data["learning_roadmap"] = json.loads(data["learning_roadmap"])
            return data
        return None
