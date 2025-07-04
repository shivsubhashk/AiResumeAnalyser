# resume_ai_models.py

"""
This file defines and loads the AI models used in an AI-powered Resume Matcher, Analyzer, Rewriter, and ATS Scorer pipeline.
"""

# =========================================
# 🔹 Imports for Embeddings and Similarity
# =========================================
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# =========================================
# 🔹 Imports for LLM-based Rewriting and Analysis
# =========================================
import openai  # For GPT-3.5 / GPT-4

# =========================================
# 🔹 Imports for NER & Skill Extraction
# =========================================
import spacy  # For Named Entity Recognition

# =========================================
# 🔹 Imports for ATS Scoring
# =========================================
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer

# =========================================
# 🔹 Imports for Resume Parsing
# =========================================
import pdfplumber
import docx2txt


# -------------------------------------------
# 🔸 Embedding Model for Semantic Similarity
# -------------------------------------------
# Model Name: all-MiniLM-L6-v2 (Sentence-BERT)
# Use Case: Embed resume and job description to compare semantic similarity
resume_embedding_model = SentenceTransformer('all-MiniLM-L6-v2')


# -------------------------------------------
# 🔸 NER Model for Skill and Entity Extraction
# -------------------------------------------
# Model Name: en_core_web_sm (spaCy)
# Use Case: Extract skills, job titles, and organizations from resumes
ner_skill_model = spacy.load("en_core_web_sm")


# -------------------------------------------
# 🔸 GPT Model for Resume Rewriting & Analysis
# -------------------------------------------
# Model Name: GPT-4 (OpenAI)
# Use Case: Rewriting resume bullets, analyzing tone, optimizing for job description
import os
openai.api_key = os.getenv("OPENAI_API_KEY", "your-api-key-here")


def rewrite_resume_bullet(bullet: str, job_description: str) -> str:
    try:
        client = openai.OpenAI()
    messages = [
        {"role": "system", "content": "You are a professional resume assistant."},
        {"role": "user", "content": f"Rewrite this bullet to match the job description:\nBullet: {bullet}\nJob Description: {job_description}"}
    ]
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=200,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error rewriting bullet: {e}")
        return bullet  # Return original if rewriting fails


# -------------------------------------------
# 🔸 ATS Scoring Classifier (Trainable)
# -------------------------------------------
# Use Case: Predict whether resume will pass ATS filters based on keyword features
ats_vectorizer = TfidfVectorizer()
ats_score_model = LogisticRegression()  # Or use GradientBoostingClassifier()


# -------------------------------------------
# 🔸 Utility Functions
# -------------------------------------------
def extract_skills(text: str) -> list:
    doc = ner_skill_model(text)
    return [ent.text for ent in doc.ents if ent.label_ in ["ORG", "WORK_OF_ART", "PERSON"]]


def compute_resume_job_similarity(resume_text: str, jd_text: str) -> float:
    resume_vec = resume_embedding_model.encode([resume_text])[0]
    jd_vec = resume_embedding_model.encode([jd_text])[0]
    similarity_score = cosine_similarity([resume_vec], [jd_vec])[0][0]
    return round(similarity_score * 100, 2)


# -------------------------------------------
# 🔸 Example Usage
# -------------------------------------------
if __name__ == "__main__":
    sample_resume = "Developed microservices in Java and deployed on AWS."
    sample_jd = "Looking for backend Java developer with experience in Spring Boot and AWS."

    similarity = compute_resume_job_similarity(sample_resume, sample_jd)
    print(f"Semantic Similarity Score: {similarity}%")

    rewritten = rewrite_resume_bullet(sample_resume, sample_jd)
    print(f"Rewritten Bullet: {rewritten}")
