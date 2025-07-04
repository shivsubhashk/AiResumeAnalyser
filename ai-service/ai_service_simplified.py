from fastapi import FastAPI, Request, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
import numpy as np
import json
import asyncio
from kafka import KafkaConsumer, KafkaProducer
import threading

from embed_model import get_embeddings
from ner_model import extract_entities
from keyphrase_model import extract_keyphrases
from similarity import compute_similarity, calculate_ats_score, calculate_section_to_jd_matching
from ats_checker import ATSComplianceChecker
from resume_parser import ResumeParser
from section_rewriter import SectionRewriter

# Initialize FastAPI app
app = FastAPI(title="AI Resume Service", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Kafka configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
RESUME_ANALYSIS_TOPIC = "resume-analysis-requests"
RESUME_RESULTS_TOPIC = "resume-analysis-results"

# Initialize Kafka producer
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    key_serializer=lambda k: k.encode('utf-8') if k else None
)

def convert_numpy_values(obj):
    """Convert numpy values to Python native types for JSON serialization."""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_numpy_values(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_values(item) for item in obj]
    else:
        return obj

# Pydantic models
class TextRequest(BaseModel):
    text: str

class ATSRequest(BaseModel):
    resume_text: str
    jd_text: str

class EmbeddingRequest(BaseModel):
    texts: List[str]

class RewriteRequest(BaseModel):
    resumeText: str
    jobDescription: str

# Kafka consumer for processing analysis requests
def start_kafka_consumer():
    """Start Kafka consumer in a separate thread"""
    consumer = KafkaConsumer(
        RESUME_ANALYSIS_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        auto_offset_reset='earliest',
        group_id='ai-service'
    )
    
    for message in consumer:
        try:
            request_data = message.value
            request_id = request_data.get('requestId')
            user_id = request_data.get('userId')
            resume_text = request_data.get('resumeText')
            job_description = request_data.get('jobDescription')
            request_type = request_data.get('requestType')
            
            print(f"Processing request {request_id} of type {request_type}")
            
            # Process based on request type
            if request_type == "ATS_ANALYSIS":
                result = calculate_ats_score(resume_text, job_description)
            elif request_type == "RESUME_REWRITE":
                rewriter = SectionRewriter()
                result = rewriter.rewrite_bullets(resume_text, job_description)
            elif request_type == "FEEDBACK_GENERATION":
                # Generate feedback
                result = {"feedback": "AI feedback generated"}
            else:
                result = {"error": "Unknown request type"}
            
            # Send result back to Kafka
            result_message = {
                "requestId": request_id,
                "userId": user_id,
                "result": convert_numpy_values(result),
                "status": "completed"
            }
            
            producer.send(RESUME_RESULTS_TOPIC, key=request_id, value=result_message)
            producer.flush()
            
        except Exception as e:
            print(f"Error processing request: {e}")
            # Send error result
            error_message = {
                "requestId": request_data.get('requestId'),
                "userId": request_data.get('userId'),
                "error": str(e),
                "status": "failed"
            }
            producer.send(RESUME_RESULTS_TOPIC, key=request_data.get('requestId'), value=error_message)
            producer.flush()

# Start Kafka consumer in background thread
kafka_thread = threading.Thread(target=start_kafka_consumer, daemon=True)
kafka_thread.start()

@app.get("/")
async def root():
    return {
        "message": "AI Resume Service is running",
        "version": "1.0.0",
        "models": [
            "dslim/bert-base-NER",
            "ml6team/keyphrase-extraction-distilbert-inspec", 
            "sentence-transformers/all-mpnet-base-v2"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai-resume-service"}

@app.post("/embed")
async def embed_text(request: TextRequest):
    """Generate embeddings for a single text using MPNet model."""
    try:
        result = get_embeddings(request.text)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/embed-batch")
async def embed_batch(request: EmbeddingRequest):
    """Generate embeddings for multiple texts using MPNet model."""
    try:
        result = get_embeddings(request.texts)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/ner")
async def extract_ner(request: TextRequest):
    """Extract named entities from text using BERT NER model."""
    try:
        result = extract_entities(request.text)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/keywords")
async def extract_keywords(request: TextRequest):
    """Extract keyphrases from text using DistilBERT keyphrase extraction model."""
    try:
        result = extract_keyphrases(request.text)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/ats-score")
async def calculate_ats(request: ATSRequest):
    """Calculate ATS score using weighted model."""
    try:
        result = calculate_ats_score(request.resume_text, request.jd_text)
        result = convert_numpy_values(result)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/rewrite")
async def rewrite_resume(request: RewriteRequest):
    """Rewrite resume bullets using AI to match job description."""
    try:
        rewriter = SectionRewriter()
        rewritten_bullets = rewriter.rewrite_bullets(request.resumeText, request.jobDescription)
        return {"success": True, "rewrittenBullets": rewritten_bullets}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/comprehensive-ats-analysis")
async def comprehensive_ats_analysis(request: ATSRequest):
    """Comprehensive ATS compliance analysis."""
    try:
        ats_checker = ATSComplianceChecker()
        compliance_result = ats_checker.check_compliance(
            resume_text=request.resume_text,
            job_description=request.jd_text,
            file_path=""
        )
        
        section_analysis = calculate_section_to_jd_matching(request.resume_text, request.jd_text)
        overall_result = calculate_ats_score(request.resume_text, request.jd_text)
        
        overall_score = overall_result.get('ats_score', 0) / 100.0
        compliance_score = compliance_result['ats_compliance_score'] / 100.0
        final_score = (overall_score * 0.6) + (compliance_score * 0.4)
        
        result = {
            "overall_ats_score": float(final_score * 100),
            "compliance_analysis": convert_numpy_values(compliance_result),
            "section_analysis": convert_numpy_values(section_analysis),
            "similarity_analysis": convert_numpy_values(overall_result),
            "compliance_level": compliance_result['compliance_level'],
            "priority_actions": compliance_result['priority_actions'],
            "detailed_recommendations": compliance_result['recommendations'],
            "failed_checks": compliance_result['failed_checks'],
            "warnings": compliance_result['warnings'],
            "detailed_checks": compliance_result['detailed_checks']
        }
        
        return convert_numpy_values(result)
    
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 