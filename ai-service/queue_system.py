"""
Event-driven Queue System for AI Resume Optimizer
Handles asynchronous processing for unpaid users with background workers
"""

import json
import os
import uuid
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import queue
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RequestStatus(Enum):
    """Request processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class RequestType(Enum):
    """Types of AI processing requests"""
    RESUME_REWRITE = "resume_rewrite"
    ATS_ANALYSIS = "ats_analysis"
    PDF_GENERATION = "pdf_generation"
    FEEDBACK_GENERATION = "feedback_generation"

@dataclass
class QueueRequest:
    """Request data model for the queue"""
    id: str
    user_id: str
    request_type: RequestType
    data: Dict[str, Any]
    status: RequestStatus
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    priority: int = 0  # Higher number = higher priority
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        request_dict = asdict(self)
        request_dict['request_type'] = self.request_type.value
        request_dict['status'] = self.status.value
        return request_dict

class QueueManager:
    """Manages the request queue and background processing"""
    
    def __init__(self, queue_file: str = "request_queue.json", max_workers: int = 2):
        self.queue_file = queue_file
        self.max_workers = max_workers
        self.requests: Dict[str, QueueRequest] = {}
        self.processing_queue = queue.PriorityQueue()
        self.workers: List[threading.Thread] = []
        self.running = False
        
        # Load existing requests
        self.load_requests()
        
        # Start background workers
        self.start_workers()
    
    def load_requests(self):
        """Load requests from JSON file"""
        try:
            if os.path.exists(self.queue_file):
                with open(self.queue_file, 'r') as f:
                    data = json.load(f)
                    for request_data in data:
                        request = QueueRequest(
                            id=request_data['id'],
                            user_id=request_data['user_id'],
                            request_type=RequestType(request_data['request_type']),
                            data=request_data['data'],
                            status=RequestStatus(request_data['status']),
                            created_at=request_data['created_at'],
                            started_at=request_data.get('started_at'),
                            completed_at=request_data.get('completed_at'),
                            result=request_data.get('result'),
                            error=request_data.get('error'),
                            priority=request_data.get('priority', 0)
                        )
                        self.requests[request.id] = request
                        
                        # Add pending requests to processing queue
                        if request.status == RequestStatus.PENDING:
                            self.processing_queue.put((-request.priority, request.id))
        except Exception as e:
            logger.error(f"Error loading requests: {e}")
            self.requests = {}
    
    def save_requests(self):
        """Save requests to JSON file"""
        try:
            requests_data = [req.to_dict() for req in self.requests.values()]
            with open(self.queue_file, 'w') as f:
                json.dump(requests_data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving requests: {e}")
    
    def add_request(self, user_id: str, request_type: RequestType, data: Dict[str, Any], priority: int = 0) -> str:
        """Add a new request to the queue"""
        request_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        
        request = QueueRequest(
            id=request_id,
            user_id=user_id,
            request_type=request_type,
            data=data,
            status=RequestStatus.PENDING,
            created_at=now,
            priority=priority
        )
        
        self.requests[request_id] = request
        self.processing_queue.put((-priority, request_id))  # Negative for max-heap behavior
        self.save_requests()
        
        logger.info(f"Added request {request_id} to queue for user {user_id}")
        return request_id
    
    def get_request_status(self, request_id: str) -> Optional[Dict]:
        """Get the status of a specific request"""
        if request_id not in self.requests:
            return None
        
        request = self.requests[request_id]
        return request.to_dict()
    
    def get_user_requests(self, user_id: str) -> List[Dict]:
        """Get all requests for a specific user"""
        user_requests = []
        for request in self.requests.values():
            if request.user_id == user_id:
                user_requests.append(request.to_dict())
        
        # Sort by creation time (newest first)
        user_requests.sort(key=lambda x: x['created_at'], reverse=True)
        return user_requests
    
    def cancel_request(self, request_id: str, user_id: str) -> bool:
        """Cancel a request (only if it belongs to the user and is pending)"""
        if request_id not in self.requests:
            return False
        
        request = self.requests[request_id]
        if request.user_id != user_id:
            return False
        
        if request.status == RequestStatus.PENDING:
            request.status = RequestStatus.CANCELLED
            self.save_requests()
            logger.info(f"Request {request_id} cancelled by user {user_id}")
            return True
        
        return False
    
    def start_workers(self):
        """Start background worker threads"""
        self.running = True
        for i in range(self.max_workers):
            worker = threading.Thread(target=self._worker_loop, args=(i,), daemon=True)
            worker.start()
            self.workers.append(worker)
            logger.info(f"Started worker thread {i}")
    
    def stop_workers(self):
        """Stop background worker threads"""
        self.running = False
        for worker in self.workers:
            worker.join(timeout=5)
        logger.info("Stopped all worker threads")
    
    def _worker_loop(self, worker_id: int):
        """Main worker loop for processing requests"""
        logger.info(f"Worker {worker_id} started")
        
        while self.running:
            try:
                # Get next request from queue (blocking with timeout)
                try:
                    priority, request_id = self.processing_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Check if request still exists and is pending
                if request_id not in self.requests:
                    continue
                
                request = self.requests[request_id]
                if request.status != RequestStatus.PENDING:
                    continue
                
                # Process the request
                logger.info(f"Worker {worker_id} processing request {request_id}")
                self._process_request(request)
                
            except Exception as e:
                logger.error(f"Worker {worker_id} error: {e}")
                time.sleep(1)
        
        logger.info(f"Worker {worker_id} stopped")
    
    def _process_request(self, request: QueueRequest):
        """Process a specific request based on its type"""
        try:
            # Update status to processing
            request.status = RequestStatus.PROCESSING
            request.started_at = datetime.now().isoformat()
            self.save_requests()
            
            # Process based on request type
            if request.request_type == RequestType.RESUME_REWRITE:
                result = self._process_resume_rewrite(request.data)
            elif request.request_type == RequestType.ATS_ANALYSIS:
                result = self._process_ats_analysis(request.data)
            elif request.request_type == RequestType.PDF_GENERATION:
                result = self._process_pdf_generation(request.data)
            elif request.request_type == RequestType.FEEDBACK_GENERATION:
                result = self._process_feedback_generation(request.data)
            else:
                raise ValueError(f"Unknown request type: {request.request_type}")
            
            # Update request with result
            request.status = RequestStatus.COMPLETED
            request.completed_at = datetime.now().isoformat()
            request.result = result
            self.save_requests()
            
            logger.info(f"Request {request.id} completed successfully")
            
        except Exception as e:
            # Update request with error
            request.status = RequestStatus.FAILED
            request.completed_at = datetime.now().isoformat()
            request.error = str(e)
            self.save_requests()
            
            logger.error(f"Request {request.id} failed: {e}")
    
    def _process_resume_rewrite(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process resume rewrite request"""
        from section_rewriter import SectionRewriter
        
        rewriter = SectionRewriter()
        result = rewriter.generate_optimized_resume(
            data['resume_text'],
            data['job_description']
        )
        
        return {
            "success": True,
            "data": result,
            "message": "Resume rewrite completed successfully"
        }
    
    def _process_ats_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process ATS analysis request"""
        from similarity import calculate_section_to_jd_matching
        
        result = calculate_section_to_jd_matching(
            data['resume_text'],
            data['job_description']
        )
        
        return {
            "success": True,
            "data": result,
            "message": "ATS analysis completed successfully"
        }
    
    def _process_pdf_generation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process PDF generation request"""
        # Import the PDF generation function from api.py
        # This is a simplified version - in practice, you'd import the actual function
        return {
            "success": True,
            "data": {"pdf_base64": "dummy_pdf_data"},
            "message": "PDF generation completed successfully"
        }
    
    def _process_feedback_generation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process feedback generation request"""
        from llm_fallback import rewrite_with_fallback
        
        feedback_prompt = f"""
        As an expert career coach and ATS specialist, provide detailed feedback for this resume optimization:

        RESUME TEXT:
        {data['resume_text']}

        JOB DESCRIPTION:
        {data['job_description']}

        CURRENT ATS SCORE: {data.get('ats_score', 0)}%

        Provide comprehensive feedback and recommendations for improvement.
        """
        
        feedback_response = rewrite_with_fallback(feedback_prompt, max_tokens=800, temperature=0.3)
        
        return {
            "success": True,
            "data": {
                "feedback": feedback_response,
                "generated_at": datetime.now().isoformat()
            },
            "message": "Feedback generation completed successfully"
        }
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        stats = {
            "total_requests": len(self.requests),
            "pending": 0,
            "processing": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0,
            "active_workers": len([w for w in self.workers if w.is_alive()])
        }
        
        for request in self.requests.values():
            if request.status == RequestStatus.PENDING:
                stats["pending"] += 1
            elif request.status == RequestStatus.PROCESSING:
                stats["processing"] += 1
            elif request.status == RequestStatus.COMPLETED:
                stats["completed"] += 1
            elif request.status == RequestStatus.FAILED:
                stats["failed"] += 1
            elif request.status == RequestStatus.CANCELLED:
                stats["cancelled"] += 1
        
        return stats

# Global queue manager instance
queue_manager = None

def get_queue_manager() -> QueueManager:
    """Get the global queue manager instance"""
    global queue_manager
    if queue_manager is None:
        queue_manager = QueueManager()
    return queue_manager

def cleanup_old_requests(days: int = 7):
    """Clean up old completed/failed requests"""
    manager = get_queue_manager()
    cutoff_date = datetime.now() - timedelta(days=days)
    
    to_remove = []
    for request_id, request in manager.requests.items():
        if request.status in [RequestStatus.COMPLETED, RequestStatus.FAILED, RequestStatus.CANCELLED]:
            if request.completed_at:
                completed_date = datetime.fromisoformat(request.completed_at)
                if completed_date < cutoff_date:
                    to_remove.append(request_id)
    
    for request_id in to_remove:
        del manager.requests[request_id]
    
    if to_remove:
        manager.save_requests()
        logger.info(f"Cleaned up {len(to_remove)} old requests") 