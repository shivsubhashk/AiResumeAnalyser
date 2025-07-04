# Hugging Face Models for Resume Optimizer - Detailed Module Guide

This document describes each module of the resume optimization system and the corresponding open-source Hugging Face models to be used, including installation, usage, and code samples.

---

## 1. Resume–JD Similarity Matcher

### 🎯 Goal:

Compare the semantic similarity between the resume and the job description.

### ✅ Models:

* `sentence-transformers/all-MiniLM-L6-v2`
* `intfloat/e5-base-v2`
* `BAAI/bge-base-en-v1.5`

### 🛠️ Setup:

```bash
pip install sentence-transformers scikit-learn
```

### 💡 Code:

```python
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("BAAI/bge-base-en-v1.5")
resume = model.encode("Developed APIs in Java")
jd = model.encode("Backend developer with Java Spring Boot")
similarity = cosine_similarity([resume], [jd])[0][0]
print(f"Similarity: {similarity * 100:.2f}%")
```

---

## 2. Resume Bullet Rewriting

### 🎯 Goal:

Rewrite resume bullets to match job descriptions using LLMs.

### ✅ Models:

* `mistralai/Mistral-7B-Instruct-v0.1`
* `meta-llama/Meta-Llama-3-8B-Instruct`
* `openchat/openchat-3.5-1210`

### 🛠️ Setup:

```bash
pip install transformers torch accelerate
```

### 💡 Code:

```python
from transformers import pipeline
pipe = pipeline("text-generation", model="mistralai/Mistral-7B-Instruct-v0.1")
response = pipe("Rewrite: Developed Java APIs. JD: Spring Boot, Kafka.", max_new_tokens=100)
print(response[0]['generated_text'])
```

---

## 3. Resume Summary Generation

### 🎯 Goal:

Generate or rewrite professional summary sections.

### ✅ Models:

* `HuggingFaceH4/zephyr-7b-beta`
* `google/flan-t5-xl`
* `Tiiuae/falcon-7b-instruct`

### 💡 Code (Flan-T5):

```python
from transformers import pipeline
pipe = pipeline("text2text-generation", model="google/flan-t5-xl")
prompt = "Create a summary for a Java developer with 4 years of Spring Boot experience."
response = pipe(prompt)
print(response[0]['generated_text'])
```

---

## 4. Skill & Entity Extraction

### 🎯 Goal:

Extract skills, entities, and job roles from resume text.

### ✅ Models:

* `dslim/bert-base-NER`
* `elastic/distilbert-base-cased-finetuned-conll03-english`

### 💡 Code:

```python
from transformers import pipeline
ner = pipeline("ner", model="dslim/bert-base-NER", aggregation_strategy="simple")
text = "Experienced with Java, Spring Boot, and AWS."
entities = ner(text)
print(entities)
```

---

## 5. ATS Scoring

### 🎯 Goal:

Score resumes for JD match quality using classic ML.

### ✅ Tools:

* `sklearn` with TF-IDF + `LogisticRegression`

### 🛠️ Setup:

```bash
pip install scikit-learn
```

### 💡 Code:

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

resumes = ["Java, Spring Boot, AWS", "Python, Flask"]
labels = [1, 0]  # Good match, Poor match
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(resumes)
model = LogisticRegression().fit(X, labels)

test_resume = ["Java Spring Boot"]
score = model.predict_proba(vectorizer.transform(test_resume))[0][1]
print(f"ATS Match Score: {score*100:.2f}%")
```

---

## 6. Keyword Injection / Completion

### 🎯 Goal:

Inject JD-related keywords into resume text.

### ✅ Models:

* `tiiuae/falcon-rw-1b`
* `OpenAssistant/oasst-sft-1-pythia-12b`

### 💡 Code:

```python
from transformers import pipeline
pipe = pipeline("text-generation", model="tiiuae/falcon-rw-1b")
prompt = "Improve this resume bullet with AWS and CI/CD: Developed APIs in Java."
response = pipe(prompt, max_new_tokens=80)
print(response[0]['generated_text'])
```

---

## 7. Cover Letter Generation

### 🎯 Goal:

Generate tailored cover letters from resume and JD.

### ✅ Models:

* `meta-llama/Meta-Llama-3-70B-Instruct`
* `HuggingFaceH4/zephyr-7b-alpha`

### 💡 Code:

```python
from transformers import pipeline
pipe = pipeline("text-generation", model="HuggingFaceH4/zephyr-7b-alpha")
prompt = "Generate a professional cover letter for a Java backend role using this experience: Developed microservices..."
response = pipe(prompt, max_new_tokens=300)
print(response[0]['generated_text'])
```

---

## 8. Grammar and Tone Correction

### 🎯 Goal:

Fix grammar and tone in resume bullets.

### ✅ Models:

* `vennify/t5-base-grammar-correction`
* `prithivida/grammar_error_correcter_v1`

### 💡 Code:

```python
from transformers import pipeline
pipe = pipeline("text2text-generation", model="vennify/t5-base-grammar-correction")
response = pipe("He builded a backend in Java.")
print(response[0]['generated_text'])
```

---

## 9. PDF Generation (Non-Hugging Face)

### 🎯 Goal:

Generate ATS-compliant PDFs from structured resume data.

### ✅ Tools:

* `WeasyPrint`, `pdfkit`, or `ReportLab`

### 💡 Code (WeasyPrint):

```python
from weasyprint import HTML
HTML(string="""
<h1>John Doe</h1>
<h2>Experience</h2>
<ul><li>Developed Java APIs...</li></ul>
""").write_pdf("resume.pdf")
```

---

Let me know if you'd like a codebase starter, API wrapper functions, or a local server using these models.
