# =========================
# NLTK SETUP
# =========================
import nltk
nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("stopwords")
nltk.download("wordnet")

# =========================
# IMPORTS
# =========================
import re
import pdfplumber
from docx import Document
import matplotlib.pyplot as plt

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity

# =========================
# PDF TEXT EXTRACTION
# =========================
def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF resume"""
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    return text.strip()

# =========================
# DOCX TEXT EXTRACTION
# =========================
def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX resume"""
    doc = Document(file_path)
    return " ".join(para.text for para in doc.paragraphs)

# =========================
# TEXT CLEANING
# =========================
def clean_text(text: str) -> str:
    """Lowercase, remove special characters, normalize spaces"""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# =========================
# NLP PREPROCESSING
# =========================
stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()

def preprocess_text(text: str) -> str:
    """Tokenize, remove stopwords, lemmatize"""
    tokens = word_tokenize(text)
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]
    return " ".join(tokens)

# =========================
# SKILL EXTRACTION
# =========================
SKILLS_DB = [
    "python", "machine learning", "nlp", "sql", "java",
    "deep learning", "data analysis", "tensorflow", "pandas"
]

def extract_skills(text: str) -> list:
    """Extract skills based on keyword matching"""
    return [skill for skill in SKILLS_DB if skill in text]

# =========================
# TF-IDF VECTORIZATION
# =========================
vectorizer = TfidfVectorizer(max_features=1000)

def vectorize_texts(texts: list):
    return vectorizer.fit_transform(texts)

# =========================
# CLUSTERING
# =========================
def cluster_resumes(vectors, n_clusters: int = 3):
    model = KMeans(n_clusters=n_clusters, random_state=42)
    return model.fit_predict(vectors)

# =========================
# ELBOW METHOD
# =========================
def elbow_method(vectors):
    inertia = []
    for k in range(1, 11):
        km = KMeans(n_clusters=k, random_state=42)
        km.fit(vectors)
        inertia.append(km.inertia_)

    plt.plot(range(1, 11), inertia, marker="o")
    plt.xlabel("Number of Clusters")
    plt.ylabel("Inertia")
    plt.title("Elbow Method")
    plt.show()

# =========================
# JOB DESCRIPTION PROCESSING
# =========================
def process_job_description(jd_text: str) -> str:
    return preprocess_text(clean_text(jd_text))

# =========================
# SKILL MATCH SCORING
# =========================
def score_candidate(resume_skills: list, jd_skills: list):
    matched = set(resume_skills).intersection(jd_skills)
    score = (len(matched) / len(jd_skills)) * 100 if jd_skills else 0
    return round(score, 2), list(matched)

# =========================
# COSINE SIMILARITY
# =========================
def calculate_cosine_similarity(resume_vector, job_vector):
    return cosine_similarity(resume_vector, job_vector)[0][0]

# =========================
# FINAL RANKING SCORE
# =========================
def final_candidate_score(skill_score, similarity_score):
    return round((0.4 * skill_score) + (0.6 * similarity_score * 100), 2)

# =========================
# MAIN PIPELINE
# =========================
if __name__ == "__main__":

    # Load Resume
    resume_text = extract_text_from_pdf("sample_resume.pdf") # or use extract_text_from_docx for DOCX files
    resume_clean = preprocess_text(clean_text(resume_text))
    resume_skills = extract_skills(resume_clean)

    # Job Description
    job_description = """
    Looking for a Python developer with experience in
    machine learning, NLP, SQL, and data analysis.
    """

    jd_clean = process_job_description(job_description)
    jd_skills = extract_skills(jd_clean)

    # Skill Match Score
    skill_score, matched_skills = score_candidate(resume_skills, jd_skills)

    # Similarity Score
    vectors = vectorize_texts([resume_clean, jd_clean])
    similarity_score = calculate_cosine_similarity(vectors[0:1], vectors[1:2])

    # Final Score
    final_score = final_candidate_score(skill_score, similarity_score)

    # Output
    print("Resume Skills:", resume_skills)
    print("JD Skills:", jd_skills)
    print("Matched Skills:", matched_skills)
    print("Skill Match Score:", skill_score)
    print("Cosine Similarity:", round(similarity_score, 2))
    print("Final Candidate Score:", final_score)
