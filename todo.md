---
## 🧩 Phase-Wise Project Pathway: AI-Powered Resume Generator & ATS Optimizer

### 🔹 How the Application Works (Real-World Flow)

#### 1. Upload Resume + Job Description
- User uploads a resume (PDF or DOCX)
- User pastes the Job Description (or uploads it)
- System parses, extracts and stores text

#### 2. Analyze Resume for the Job Description
- Spring Boot backend calls a Python-based microservice (`ai-service`) that wraps **Hugging Face Transformers** models:
  - `dslim/bert-base-NER`: Extract **skills and entities** from resume and JD
  - `ml6team/keyphrase-extraction-distilbert-inspec`: Extract **keyphrases** from JD
  - `sentence-transformers/all-mpnet-base-v2`: Generate **embeddings** for resume and JD
  - `cosine_similarity`: Compare JD requirements to resume bullet points
- ATS Score is computed using a weighted model:
  - Skills match (40%)
  - Experience relevance (40%)
  - Phrasing/context match (20%)

#### 3. Generate Tailored Resume (1-page only)
- Spring Boot backend calls GPT-4 API to rephrase and tailor resume content based on JD insights
- Irrelevant points are filtered using classification + similarity scores
- New bullet points are written based on JD phrases and key skill coverage
- Output is rendered via a custom **LaTeX** template, with one-page constraint enforced

#### 4. Download the Final Resume
- Final LaTeX-generated PDF is available for download via React frontend
- Versions stored and managed in PostgreSQL for revision tracking

➡️ This is now part of the official product goal.

---

### 🔹 Phase 1: Project Initialization & Design

#### 🔧 Tech Stack Decisions:
- **Frontend:** React (with Tailwind for UI), Axios for API calls, Zustand or Redux for state management
- **Backend:** Spring Boot (REST APIs)
- **AI Integration:** OpenAI GPT-4 for rephrasing, HuggingFace Transformers for embeddings, keyword extraction, and NER
- **Document Parsing:** Apache PDFBox (Java) for PDF parsing, `docx4j` for DOCX, optional Python microservice with `pdfminer.six`, `docx2txt`
- **Database:** PostgreSQL (store user data, resume/job text, ATS scores, edit history)
- **File Storage:** AWS S3 (or local `/uploads` for dev)
- **Authentication:** Spring Security with JWT
- **API Documentation:** Swagger (SpringDoc OpenAPI 3)

#### 🗂️ Folder Structure (Monorepo)
```
root/
├── client/       # React Frontend
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   ├── api/      # Axios wrappers
│   └── utils/
├── server/       # Spring Boot Backend
│   ├── controller/
│   ├── service/
│   ├── dto/
│   ├── config/
│   ├── model/
│   ├── repository/
│   └── OpenAPIConfig.java
├── ai-service/   # Python microservice for Hugging Face model inference
│   ├── ner_model.py
│   ├── embed_model.py
│   ├── keyphrase_model.py
│   ├── similarity.py
│   └── api.py                # FastAPI wrapper exposing REST endpoints
├── latex-export/ # LaTeX resume PDF rendering scripts
├── shared/       # Resume templates, prompts, constants
└── docs/         # OpenAPI specs, prompt templates, architecture diagrams
```

---

### 🔹 Phase 2: Resume & JD Upload
- Implement file uploader UI in React
- Validate file types (PDF, DOCX) on client side
- Backend extracts raw text using Apache PDFBox or docx4j
- Parsed content is stored in DB for analysis

### 🔹 Phase 3: JD & Resume NLP Analysis
- Send extracted text to Python microservice
- Models run to extract:
  - Named entities (NER)
  - Job keywords
  - Embeddings
- Return JSON with:
  - Key extracted entities and keywords
  - Similarity scores per resume bullet
  - Matched/mismatched bullet points

#### 🧪 FastAPI Microservice Sample (ai-service/api.py)
```python
from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import List
from embed_model import get_embeddings
from ner_model import extract_entities
from keyphrase_model import extract_keyphrases
from similarity import compute_similarity

app = FastAPI()

class TextRequest(BaseModel):
    text: str

class SimilarityRequest(BaseModel):
    resume_sentences: List[str]
    jd_sentences: List[str]

@app.post("/embed")
def embed(req: TextRequest):
    return {"embedding": get_embeddings(req.text)}

@app.post("/ner")
def ner(req: TextRequest):
    return {"entities": extract_entities(req.text)}

@app.post("/keywords")
def keywords(req: TextRequest):
    return {"keywords": extract_keyphrases(req.text)}

@app.post("/similarity")
def similarity(req: SimilarityRequest):
    return {"results": compute_similarity(req.resume_sentences, req.jd_sentences)}
```

> Each model (`embed_model.py`, `ner_model.py`, etc.) should use `transformers` and `sentence-transformers` libraries, returning native Python outputs.

---

### 🔹 Phase 4: ATS Score Calculation
- Use weighted formula (skills, experience, phrasing)
- Highlight gaps and strengths
- Store score and insights in user dashboard

### 🔹 Phase 5: Resume Bullet Tailoring
- Send low-similarity bullet points to GPT
- Prompt guides GPT to rewrite for job match
- Return rewritten bullets with match explanation
- React frontend shows side-by-side comparison
- User accepts/rejects changes

### 🔹 Phase 6: Final Resume Assembly & PDF Generation
- User confirms revised bullets
- Resume data structured into LaTeX template
- PDF generated server-side (Java or Python)
- Output is 1-page ATS-optimized resume

### 🔹 Phase 7: Download & History Tracking
- Resume version saved to PostgreSQL
- Download button triggers file stream from backend
- Resume history page shows version, score, timestamp

### 🔹 Phase 8: Swagger & OpenAPI
- All endpoints annotated using `@Operation` & `@Tag`
- Swagger UI available at `/swagger-ui.html`
- Fast testing and team collaboration via generated API docs

---
✅ All project phases are now fully detailed, end-to-end. FastAPI microservice for Hugging Face models is included. Let me know if you'd like controller/service code or the LaTeX exporter next!

## Future Plans and Enhancements

- Further tune ATS scoring weights for skills, experience, phrasing, education/certifications, or add new factors (e.g., soft skills, leadership, publications, awards, etc.)
- Allow user/admin configuration of ATS scoring weights via UI or config file
- Add more advanced semantic analysis for experience and phrasing (e.g., using LLMs for deeper context matching)
- Integrate additional resume sections (e.g., publications, awards, languages, interests) into ATS scoring
- Support for multi-language resumes and job descriptions
- Add explainability/visualization for ATS scoring breakdown (e.g., charts, graphs)
- Enable user feedback loop to improve AI recommendations and scoring
- Add more robust error handling and fallback strategies for all AI endpoints
- Support for additional file formats and parsing edge cases
- Continuous improvement of technical skill and keyword extraction (expand dictionaries, use new models)
- Option to use different AI providers/models for rewriting and scoring
