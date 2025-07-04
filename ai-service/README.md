# AI Resume Service

A FastAPI microservice that provides AI-powered resume analysis using Hugging Face Transformers models.

## 🚀 Features

- **Named Entity Recognition (NER)**: Extract skills, organizations, and entities using `dslim/bert-base-NER`
- **Keyphrase Extraction**: Extract important keywords using `ml6team/keyphrase-extraction-distilbert-inspec`
- **Semantic Embeddings**: Generate embeddings using `sentence-transformers/all-mpnet-base-v2`
- **ATS Score Calculation**: Weighted scoring (40% skills, 40% experience, 20% phrasing)
- **Similarity Analysis**: Cosine similarity between resume and job description

## 🏗️ Architecture

```
ai-service/
├── api.py              # FastAPI application with REST endpoints
├── ner_model.py        # BERT NER model for entity extraction
├── keyphrase_model.py  # DistilBERT keyphrase extraction
├── embed_model.py      # MPNet embeddings
├── similarity.py       # Similarity computation and ATS scoring
├── requirements.txt    # Python dependencies
└── start.sh           # Startup script
```

## 🛠️ Installation

1. **Prerequisites**:
   - Python 3.8+
   - pip

2. **Setup**:
   ```bash
   cd ai-service
   chmod +x start.sh
   ./start.sh
   ```

   Or manually:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn api:app --host 0.0.0.0 --port 8000 --reload
   ```

## 📡 API Endpoints

### Health Check
- `GET /` - Service status and model information
- `GET /health` - Health check

### Core Analysis
- `POST /ats-score` - Calculate ATS score with breakdown
- `POST /analyze-resume` - Comprehensive resume analysis
- `POST /similarity` - Compute similarity between sentences

### Individual Models
- `POST /embed` - Generate embeddings for text
- `POST /embed-batch` - Generate embeddings for multiple texts
- `POST /ner` - Extract named entities
- `POST /keywords` - Extract keyphrases

## 🔧 Usage Examples

### ATS Score Calculation
```bash
curl -X POST "http://localhost:8000/ats-score" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Experienced software engineer with 5 years in Java development...",
    "jd_text": "We are looking for a Java developer with Spring Boot experience..."
  }'
```

### Entity Extraction
```bash
curl -X POST "http://localhost:8000/ner" \
  -H "Content-Type: application/json" \
  -d '{"text": "Software Engineer at Google with 5 years experience in Python and Java"}'
```

### Embeddings
```bash
curl -X POST "http://localhost:8000/embed" \
  -H "Content-Type: application/json" \
  -d '{"text": "Experienced software engineer"}'
```

## 📊 Response Format

### ATS Score Response
```json
{
  "success": true,
  "data": {
    "ats_score": 85.5,
    "breakdown": {
      "skills_match": 90.0,
      "experience_relevance": 85.0,
      "phrasing_match": 78.0
    },
    "analysis": {
      "resume_entities": {...},
      "jd_entities": {...},
      "resume_keyphrases": {...},
      "jd_keyphrases": {...},
      "similarity_analysis": {...}
    }
  }
}
```

## 🔗 Integration with Spring Boot

The Spring Boot backend calls this service at `http://localhost:8000/ats-score` for comprehensive resume analysis. If the AI service is unavailable, the backend falls back to simple keyword matching.

## 🎯 Models Used

1. **BERT NER** (`dslim/bert-base-NER`): Extracts named entities like skills, organizations, locations
2. **Keyphrase Extraction** (`ml6team/keyphrase-extraction-distilbert-inspec`): Identifies important keywords and phrases
3. **MPNet Embeddings** (`sentence-transformers/all-mpnet-base-v2`): Generates semantic embeddings for similarity calculation
4. **DeepSeek Local** (`deepseek-ai/deepseek-coder-1.3b-instruct`): Used for all LLM-based ATS scoring, similarity, and technical skill validation
5. **OpenAI GPT-4**: Used for resume rewriting (with automatic fallback to DeepSeek local and a simple rule-based system if OpenAI is unavailable)

## 🛠️ LLM Usage Architecture

- **ATS Scoring, Similarity, and Analysis**: All LLM-based analysis (e.g., technical skill validation) is performed using the DeepSeek local model. No OpenAI or cloud LLMs are used for these tasks.
- **Resume Rewriting**: Uses OpenAI (GPT-4) via the fallback handler. If OpenAI API calls are exhausted or unavailable, the system automatically falls back to DeepSeek local, and then to a simple rule-based system.

### How to Revert Resume Rewriting to DeepSeek Only

If you want to force resume rewriting to use DeepSeek local (e.g., when out of OpenAI API calls):

1. **Unset or Remove the OpenAI API Key**
   - Remove or comment out the `OPENAI_API_KEY` environment variable in your shell or `.env` file.
   - The fallback handler will then use DeepSeek local as the primary provider for rewriting.

2. **(Optional) Edit Fallback Priority**
   - In `ai-service/llm_fallback.py`, you can comment out or remove OpenAI from the `provider_priority` list to always prefer DeepSeek local.

---

## 📈 Performance

- **First Run**: Models are downloaded (~2GB total)
- **Subsequent Runs**: Models loaded from cache
- **Response Time**: ~2-5 seconds for full analysis
- **Memory Usage**: ~4GB RAM recommended

## 🚨 Troubleshooting

1. **Out of Memory**: Increase system RAM or use smaller models
2. **Model Download Issues**: Check internet connection and try again
3. **Port Already in Use**: Change port in `start.sh` or kill existing process

## 📝 License

This service is part of the AI Resume Generator project. 