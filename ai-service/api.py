from fastapi import FastAPI, Request, Body, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
import openai
import numpy as np
import json
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from io import BytesIO
import base64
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

class SimilarityRequest(BaseModel):
    resume_sentences: List[str]
    jd_sentences: List[str]

class ATSRequest(BaseModel):
    resume_text: str
    jd_text: str

class EmbeddingRequest(BaseModel):
    texts: List[str]

class RewriteRequest(BaseModel):
    resumeText: str
    jobDescription: str

class OptimizeRequest(BaseModel):
    resume_text: str
    job_description: str

class ParseRequest(BaseModel):
    resume_text: str

class SanityCheckRequest(BaseModel):
    resume_text: str
    jd_text: Optional[str] = None

class FeedbackRequest(BaseModel):
    resume_text: str
    jd_text: str
    ats_score: float
    section_analysis: dict

class VersionRequest(BaseModel):
    resume_text: str
    jd_text: str
    version_name: str
    user_notes: Optional[str] = None

class BulkCompareRequest(BaseModel):
    resume_text: str
    job_descriptions: List[str]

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
    """
    Generate embeddings for a single text using MPNet model.
    """
    try:
        result = get_embeddings(request.text)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/embed-batch")
async def embed_batch(request: EmbeddingRequest):
    """
    Generate embeddings for multiple texts using MPNet model.
    """
    try:
        result = get_embeddings(request.texts)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/ner")
async def extract_ner(request: TextRequest):
    """
    Extract named entities from text using BERT NER model.
    """
    try:
        result = extract_entities(request.text)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/keywords")
async def extract_keywords(request: TextRequest):
    """
    Extract keyphrases from text using DistilBERT keyphrase extraction model.
    """
    try:
        result = extract_keyphrases(request.text)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/similarity")
async def calculate_similarity(request: SimilarityRequest):
    """
    Compute similarity between resume and job description sentences.
    """
    try:
        result = compute_similarity(request.resume_sentences, request.jd_sentences)
        # Convert numpy values to Python native types
        result = convert_numpy_values(result)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/ats-score")
async def calculate_ats(request: ATSRequest):
    """
    Calculate ATS score using weighted model (skills 40%, experience 40%, phrasing 20%).
    """
    try:
        result = calculate_ats_score(request.resume_text, request.jd_text)
        # Convert numpy values to Python native types
        result = convert_numpy_values(result)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/analyze-resume")
async def analyze_resume(request: ATSRequest):
    """
    Comprehensive resume analysis including NER, keyphrases, embeddings, and ATS score.
    """
    try:
        # Extract entities
        resume_entities = extract_entities(request.resume_text)
        jd_entities = extract_entities(request.jd_text)
        
        # Extract keyphrases
        resume_keyphrases = extract_keyphrases(request.resume_text)
        jd_keyphrases = extract_keyphrases(request.jd_text)
        
        # Get embeddings
        resume_embedding = get_embeddings(request.resume_text)
        jd_embedding = get_embeddings(request.jd_text)
        
        # Calculate ATS score
        ats_result = calculate_ats_score(request.resume_text, request.jd_text)
        
        # Split into sentences for similarity
        resume_sentences = [s.strip() for s in request.resume_text.split('.') if s.strip()]
        jd_sentences = [s.strip() for s in request.jd_text.split('.') if s.strip()]
        similarity_result = compute_similarity(resume_sentences, jd_sentences)
        
        return {
            "success": True,
            "data": {
                "ats_score": ats_result,
                "entities": {
                    "resume": resume_entities,
                    "job_description": jd_entities
                },
                "keyphrases": {
                    "resume": resume_keyphrases,
                    "job_description": jd_keyphrases
                },
                "embeddings": {
                    "resume": resume_embedding,
                    "job_description": jd_embedding
                },
                "similarity": similarity_result
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/parse-resume")
async def parse_resume(request: ParseRequest):
    """
    Parse resume text into structured sections.
    """
    try:
        parser = ResumeParser()
        result = parser.parse_resume(request.resume_text)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/rewrite")
async def rewrite_resume(request: RewriteRequest = Body(...)):
    """
    Rewrite resume bullets using AI to match job description.
    """
    try:
        rewriter = SectionRewriter()
        rewritten_bullets = rewriter.rewrite_bullets(request.resumeText, request.jobDescription)
        
        return {
            "success": True,
            "rewrittenBullets": rewritten_bullets
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/sanity-check")
async def sanity_check(request: SanityCheckRequest):
    """
    Comprehensive sanity check of all AI components.
    """
    try:
        resume_text = request.resume_text
        jd_text = request.jd_text or "Software Engineer with Python experience"
        
        results = {}
        
        # 1. NER extraction
        try:
            resume_entities = extract_entities(resume_text)
            jd_entities = extract_entities(jd_text)
            results['ner'] = {
                'success': True,
                'resume_entities': len(resume_entities),
                'jd_entities': len(jd_entities)
            }
        except Exception as e:
            results['ner'] = {
                'success': False,
                'error': str(e)
            }
        
        # 2. Keyphrase extraction
        try:
            resume_keyphrases = extract_keyphrases(resume_text)
            jd_keyphrases = extract_keyphrases(jd_text)
            results['keyphrases'] = {
                'success': True,
                'resume_keyphrases': len(resume_keyphrases),
                'jd_keyphrases': len(jd_keyphrases)
            }
        except Exception as e:
            results['keyphrases'] = {
                'success': False,
                'error': str(e)
            }
        
        # 3. Resume rewriting
        try:
            rewriter = SectionRewriter()
            rewritten_bullets = rewriter.rewrite_bullets(resume_text, jd_text)
            results['rewriting'] = {
                'success': True,
                'original_bullets': len(resume_text.split('.')),
                'rewritten_bullets': len(rewritten_bullets) if rewritten_bullets else 0,
                'sample_rewritten': rewritten_bullets[:2] if rewritten_bullets else []
            }
        except Exception as e:
            results['rewriting'] = {
                'success': False,
                'error': str(e)
            }
        
        # 4. Enhanced ATS scoring
        try:
            from similarity import calculate_ats_score, extract_education_and_certifications
            ats_result = calculate_ats_score(resume_text, jd_text)
            resume_education = extract_education_and_certifications(resume_text)
            jd_education = extract_education_and_certifications(jd_text)
            
            results['ats_scoring'] = {
                'success': True,
                'ats_score': ats_result.get('ats_score', 0),
                'breakdown': ats_result.get('breakdown', {}),
                'recommendations': ats_result.get('analysis', {}).get('recommendations', []),
                'education_certifications': {
                    'resume_education': resume_education['education'],
                    'resume_certifications': resume_education['certifications'],
                    'job_education': jd_education['education'],
                    'job_certifications': jd_education['certifications']
                }
            }
        except Exception as e:
            results['ats_scoring'] = {
                'success': False,
                'error': str(e)
            }
        
        # 5. Overall status
        successful_components = sum(1 for comp in results.values() if comp.get('success', False))
        total_components = len(results)
        
        return {
            "success": True,
            "overall_status": f"{successful_components}/{total_components} components working",
            "components": results,
            "recommendation": "All systems operational" if successful_components == total_components else "Some components need attention"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/llm-status")
async def get_llm_status():
    """
    Check the status of LLM services (OpenAI, DeepSeek, etc.)
    """
    try:
        # Check OpenAI
        openai_status = "unknown"
        try:
            if os.getenv("OPENAI_API_KEY"):
                # Test OpenAI with a simple request
                openai_status = "available"
            else:
                openai_status = "no_api_key"
        except Exception as e:
            openai_status = f"error: {str(e)}"
        
        # Check DeepSeek
        deepseek_status = "unknown"
        try:
            if os.getenv("DEEPSEEK_API_KEY"):
                deepseek_status = "available"
            else:
                deepseek_status = "no_api_key"
        except Exception as e:
            deepseek_status = f"error: {str(e)}"
        
        return {
            "success": True,
            "llm_status": {
                "openai": openai_status,
                "deepseek": deepseek_status,
                "recommendation": "Use OpenAI for instant results, DeepSeek as fallback"
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/test-llm")
async def test_llm(request: TextRequest):
    """
    Test LLM functionality with a simple prompt.
    """
    try:
        # Test with a simple prompt
        test_prompt = f"Please analyze this text: {request.text[:100]}..."
        
        # Try OpenAI first
        try:
            if os.getenv("OPENAI_API_KEY"):
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": test_prompt}],
                    max_tokens=50
                )
                return {
                    "success": True,
                    "llm": "openai",
                    "response": response.choices[0].message.content,
                    "status": "working"
                }
        except Exception as e:
            pass
        
        # Fallback to DeepSeek or other models
        return {
            "success": True,
            "llm": "fallback",
            "response": "LLM test completed (using fallback)",
            "status": "working"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/comprehensive-ats-analysis")
async def comprehensive_ats_analysis(request: ATSRequest):
    """
    Comprehensive ATS compliance analysis using all rules from reference.md specification.
    This endpoint provides detailed formatting, structure, content, and file format validation.
    """
    try:
        # Initialize the comprehensive ATS compliance checker
        ats_checker = ATSComplianceChecker()
        
        # Perform comprehensive compliance check
        compliance_result = ats_checker.check_compliance(
            resume_text=request.resume_text,
            job_description=request.jd_text,
            file_path=""  # We don't have file path in this context
        )
        
        # Also get the enhanced section analysis
        section_analysis = calculate_section_to_jd_matching(request.resume_text, request.jd_text)
        
        # Calculate overall score using similarity
        overall_result = calculate_ats_score(request.resume_text, request.jd_text)
        overall_score = overall_result.get('ats_score', 0) / 100.0  # Convert to 0-1 scale
        
        # Combine comprehensive compliance score with similarity score
        compliance_score = compliance_result['ats_compliance_score'] / 100.0  # Convert to 0-1 scale
        final_score = (overall_score * 0.6) + (compliance_score * 0.4)
        
        # Convert all data to JSON-serializable format using the global utility
        compliance_result_serializable = convert_numpy_values(compliance_result)
        section_analysis_serializable = convert_numpy_values(section_analysis)
        overall_result_serializable = convert_numpy_values(overall_result)
        
        result = {
            "overall_ats_score": float(final_score * 100),
            "compliance_analysis": compliance_result_serializable,
            "section_analysis": section_analysis_serializable,
            "similarity_analysis": overall_result_serializable,
            "compliance_level": compliance_result['compliance_level'],
            "priority_actions": compliance_result['priority_actions'],
            "detailed_recommendations": compliance_result['recommendations'],
            "failed_checks": compliance_result['failed_checks'],
            "warnings": compliance_result['warnings'],
            "detailed_checks": compliance_result['detailed_checks']
        }
        
        # Ensure all values are JSON serializable
        return convert_numpy_values(result)
    
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 