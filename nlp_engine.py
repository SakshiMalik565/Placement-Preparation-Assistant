"""
nlp_engine.py
Purpose: Contains the core NLP (Natural Language Processing) and evaluation logic.
Extracts text from PDFs, tokenizes/preprocesses text using NLTK, matches skills,
performs TF-IDF + Cosine Similarity matching, and evaluates mock interview answers.
"""

import re
import json
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# --- Offline-First Robust NLTK Downloading ---
# Downloads required NLTK resources. If network is unavailable, it catches the error
# and falls back to simple regex-based tokenization and stopword lists.
NLTK_AVAILABLE = True
try:
    # Attempt to download silently
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    
    # Verify they can be imported
    STOPWORDS = set(stopwords.words('english'))
    LEMMATIZER = WordNetLemmatizer()
except Exception as e:
    print(f"NLTK setup warning (running with basic fallback): {e}")
    NLTK_AVAILABLE = False
    # Fallback stopwords
    STOPWORDS = {
        'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've",
        "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself',
        'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself', 'they', 'them',
        'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', "that'll",
        'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has',
        'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or',
        'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against',
        'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from',
        'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once',
        'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more',
        'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than',
        'too', 'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should', "should've",
        'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't",
        'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't",
        'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't", 'shan',
        "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't", 'weren', "weren't", 'won', "won't",
        'wouldn', "wouldn't"
    }


class NLPEngine:
    def __init__(self):
        # Define skills per target job role
        self.role_skills = {
            "Python Developer": [
                "python", "django", "flask", "fastapi", "sql", "git", "rest api", 
                "unit testing", "docker", "postgresql", "sqlite", "oop", 
                "data structures", "algorithms", "pyramid", "celery", "redis"
            ],
            "Data Analyst": [
                "python", "sql", "excel", "tableau", "power bi", "pandas", 
                "numpy", "matplotlib", "seaborn", "statistics", "probability", 
                "data cleaning", "etl", "machine learning", "dashboard", "r"
            ],
            "AI Engineer": [
                "python", "machine learning", "deep learning", "nlp", "computer vision", 
                "tensorflow", "pytorch", "scikit-learn", "numpy", "pandas", "keras", 
                "transformers", "huggingface", "linear algebra", "calculus", "git", 
                "cnn", "rnn", "lstm", "bert", "gpt", "llm"
            ],
            "Frontend Developer": [
                "html", "css", "javascript", "react", "vue", "angular", "bootstrap", 
                "tailwind", "typescript", "webpack", "npm", "git", "responsive design", 
                "sass", "next.js", "jquery"
            ],
            "Java Developer": [
                "java", "spring boot", "hibernate", "sql", "git", "maven", "gradle", 
                "microservices", "docker", "junit", "rest api", "data structures", 
                "algorithms", "jpa", "spring mvc", "jdbc"
            ]
        }

        # Reference job descriptions representing each role (used for TF-IDF Cosine Similarity)
        self.role_job_descriptions = {
            "Python Developer": (
                "We are seeking a Python Developer to write clean, reusable, and efficient Python code. "
                "You will build server-side applications, integrate database systems, write unit tests, "
                "and deploy RESTful APIs using Django, Flask, or FastAPI. Strong knowledge of object-oriented "
                "programming (OOP), database systems like SQL/PostgreSQL, and version control using Git is required."
            ),
            "Data Analyst": (
                "We are looking for a Data Analyst to inspect, clean, transform, and model data. "
                "Your goal is to extract useful business insights and support decision-making. "
                "Required skills include Python (Pandas, NumPy, Matplotlib/Seaborn), SQL queries, "
                "and data visualization platforms like Tableau or Power BI. Knowledge of basic statistics, "
                "probability, and data cleaning (ETL) workflows is essential."
            ),
            "AI Engineer": (
                "Seeking an AI Engineer to design and implement Machine Learning and Deep Learning models. "
                "You will work with Natural Language Processing (NLP), Computer Vision, and neural networks. "
                "Experience with PyTorch, TensorFlow, and Scikit-learn is required, along with Python, "
                "numerical computing (NumPy, Pandas), linear algebra, and version control using Git."
            ),
            "Frontend Developer": (
                "Looking for a Frontend Developer to build responsive, modern, and user-friendly web interfaces. "
                "You will translate wireframes to code using HTML, CSS, JavaScript, and frameworks like React, Vue, "
                "or Next.js. Experience with Tailwind CSS, TypeScript, modern build tools, NPM, and Git is preferred."
            ),
            "Java Developer": (
                "We are hiring a Java Developer to build high-performance, robust enterprise applications. "
                "You will design backend microservices, use Spring Boot and Hibernate frameworks, connect to "
                "relational databases, write unit tests with JUnit, and use build systems like Maven or Gradle."
            )
        }

    def extract_text_from_pdf(self, pdf_file):
        """
        Reads and extracts text from an uploaded PDF resume.
        Supports file-like objects (e.g., Streamlit's UploadedFile).
        """
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            extracted_text = ""
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
            return extracted_text.strip()
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"

    def preprocess_text(self, text):
        """
        Preprocesses text by converting to lowercase, removing special characters,
        tokenizing, removing stopwords, and performing lemmatization.
        """
        # Lowercase
        text = text.lower()
        # Remove non-alphanumeric characters but keep spaces
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        
        # Tokenize
        if NLTK_AVAILABLE:
            tokens = word_tokenize(text)
            # Remove stopwords and lemmatize
            cleaned_tokens = [
                LEMMATIZER.lemmatize(token) 
                for token in tokens 
                if token not in STOPWORDS and len(token) > 1
            ]
        else:
            # Fallback split tokenization
            tokens = text.split()
            cleaned_tokens = [
                token 
                for token in tokens 
                if token not in STOPWORDS and len(token) > 1
            ]
            
        return " ".join(cleaned_tokens)

    def extract_skills(self, text, target_role):
        """
        Extracts matching and missing skills by scanning the resume text
        against the predefined skill bank for a given target role.
        """
        text_lower = text.lower()
        # Predefined skills for this target role
        required_skills = self.role_skills.get(target_role, [])
        
        matching_skills = []
        missing_skills = []
        
        for skill in required_skills:
            # Match word boundary for skills (e.g. 'git' should not match inside 'digital')
            # Handle multi-word skills like 'spring boot' or 'rest api' by using literal match
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                matching_skills.append(skill)
            else:
                missing_skills.append(skill)
                
        return matching_skills, missing_skills

    def calculate_cosine_similarity(self, resume_text, target_role):
        """
        Calculates the similarity between the resume text and the ideal job description.
        Uses TF-IDF Vectorization and Cosine Similarity.
        """
        job_description = self.role_job_descriptions.get(target_role, "")
        if not job_description or not resume_text:
            return 0.0
            
        # Clean both texts
        clean_resume = self.preprocess_text(resume_text)
        clean_jd = self.preprocess_text(job_description)
        
        # Vectorize using TF-IDF
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform([clean_resume, clean_jd])
        
        # Compute Cosine Similarity
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return float(similarity)

    def evaluate_resume(self, resume_text, target_role):
        """
        Full resume evaluation workflow.
        Returns:
            - overall_score (0-100)
            - matching_skills (list)
            - missing_skills (list)
            - similarity_score (float)
            - suggestions (list)
        """
        if not resume_text or len(resume_text.strip()) < 50:
            return 0, [], [], 0.0, ["The uploaded resume contains too little text. Please ensure it is a text-based PDF."]

        matching_skills, missing_skills = self.extract_skills(resume_text, target_role)
        similarity_score = self.calculate_cosine_similarity(resume_text, target_role)
        
        # Scoring weights:
        # 1. Skill Match Percentage (40%): matching skills / total required skills
        # 2. Cosine Similarity (40%): similarity score scaled to 100
        # 3. Formatting & Section Check (20%): check presence of key headers
        
        # Skill Match
        total_skills_count = len(matching_skills) + len(missing_skills)
        skill_score = (len(matching_skills) / total_skills_count * 100) if total_skills_count > 0 else 0
        
        # Formatting check: search for standard resume headings
        formatting_score = 0
        sections = ["education", "experience", "project", "skill", "certification", "award", "achieve"]
        resume_lower = resume_text.lower()
        for sec in sections:
            if re.search(r'\b' + sec + r'\b', resume_lower):
                formatting_score += 15
        formatting_score = min(formatting_score, 100)
        
        # Calculate overall score
        overall_score = int((skill_score * 0.40) + (similarity_score * 100 * 0.40) + (formatting_score * 0.20))
        overall_score = max(0, min(100, overall_score))
        
        # Generate suggestions
        suggestions = []
        if len(matching_skills) < 3:
            suggestions.append("Critical: Add more key technologies related to your target job profile.")
        if len(missing_skills) > 0:
            suggestions.append(f"Consider acquiring and listing these missing skills: {', '.join(missing_skills[:4])}.")
        if similarity_score < 0.25:
            suggestions.append("Rewrite your project and experience descriptions to incorporate industry terms and keywords from the job role.")
        if formatting_score < 60:
            suggestions.append("Improve resume formatting. Ensure sections like 'Experience', 'Education', 'Projects', and 'Skills' are clearly demarcated.")
            
        if not suggestions:
            suggestions.append("Excellent resume formatting and keyword coverage. Keep updating as you learn new projects!")

        return overall_score, matching_skills, missing_skills, similarity_score, suggestions

    def evaluate_answer(self, user_answer, ideal_answer, keywords):
        """
        Evaluates a mock interview text response.
        Compares it against an ideal answer using Cosine Similarity, keyword inclusion, and length constraints.
        Returns:
            - score (0-100)
            - feedback (dict)
        """
        if not user_answer or len(user_answer.strip()) < 10:
            return 0, {
                "score": 0,
                "similarity_score": 0.0,
                "keyword_score": 0,
                "length_feedback": "Answer is too short or empty.",
                "missing_keywords": keywords,
                "matched_keywords": [],
                "details": "Please provide a detailed response to the question."
            }

        # 1. Cosine Similarity between user answer and ideal answer
        clean_user = self.preprocess_text(user_answer)
        clean_ideal = self.preprocess_text(ideal_answer)
        
        try:
            vectorizer = TfidfVectorizer()
            tfidf = vectorizer.fit_transform([clean_user, clean_ideal])
            similarity = float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
        except Exception:
            similarity = 0.0
            
        # 2. Keyword Matching
        matched_keywords = []
        missing_keywords = []
        user_answer_lower = user_answer.lower()
        for kw in keywords:
            # Escape keywords and match bound
            pattern = r'\b' + re.escape(kw.lower()) + r'\b'
            if re.search(pattern, user_answer_lower):
                matched_keywords.append(kw)
            else:
                missing_keywords.append(kw)
                
        keyword_pct = len(matched_keywords) / len(keywords) if keywords else 1.0
        
        # 3. Answer Length check (word count)
        word_count = len(user_answer.split())
        length_score = 0
        if 30 <= word_count <= 120:
            length_score = 100
            length_feedback = "Optimal length. Your answer is comprehensive and concise."
        elif word_count < 30:
            length_score = max(30, word_count * 3)  # Scale down
            length_feedback = f"Answer is a bit too brief ({word_count} words). Elaborate more on your concepts."
        else:
            length_score = 90  # Slightly penalize overly verbose answers
            length_feedback = f"Your answer is quite long ({word_count} words). Make sure to keep it focused in real interviews."

        # Compute combined score
        # Cosine similarity = 40%
        # Keyword inclusion = 40%
        # Length/Detail = 20%
        final_score = int((similarity * 100 * 0.40) + (keyword_pct * 100 * 0.40) + (length_score * 0.20))
        final_score = max(0, min(100, final_score))
        
        # Construct helpful structured feedback
        feedback = {
            "score": final_score,
            "similarity_score": round(similarity * 100, 1),
            "keyword_score": int(keyword_pct * 100),
            "length_feedback": length_feedback,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "details": f"Your response matches {int(similarity * 100)}% of the conceptual vocabulary of the ideal answer. "
                       f"You successfully included these key terms: {', '.join(matched_keywords) if matched_keywords else 'None'}."
        }
        
        return final_score, feedback
