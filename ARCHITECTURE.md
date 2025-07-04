# AI Resume Optimizer - Event-Driven Architecture

## Overview

This project has been restructured into a modern event-driven microservices architecture using Kafka for communication between services.

## Architecture Components

### 1. AI Service (Python/FastAPI) - Port 8000
**Purpose:** Handle all AI/NLP processing and machine learning tasks

**Features:**
- NER (Named Entity Recognition) extraction
- Keyphrase extraction using DistilBERT
- Text embeddings using MPNet
- ATS scoring algorithms
- Resume rewriting with LLMs
- Similarity calculations
- ATS compliance checking
- Kafka consumer for processing requests

**Endpoints:**
- `POST /embed` - Generate text embeddings
- `POST /ner` - Extract named entities
- `POST /keywords` - Extract keyphrases
- `POST /ats-score` - Calculate ATS score
- `POST /rewrite` - Rewrite resume content
- `POST /comprehensive-ats-analysis` - Full ATS analysis

**Kafka Integration:**
- Consumes from: `resume-analysis-requests`
- Publishes to: `resume-analysis-results`

### 2. Backend Service (Java/Spring Boot) - Port 8080
**Purpose:** Handle business logic, user management, and file operations

**Features:**
- User authentication & authorization (JWT)
- File uploads and parsing (PDF, DOCX, TXT)
- PDF generation and formatting
- Version management
- Queue management for async processing
- Kafka producer for AI requests
- Database management (H2 for development)

**Endpoints:**
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User authentication
- `GET /api/auth/verify` - Token verification
- `POST /api/upload-resume` - File upload
- `POST /api/match` - Resume analysis (sync)
- `POST /api/queue/request` - Async processing
- `GET /api/queue/status/{id}` - Check processing status

**Kafka Integration:**
- Publishes to: `resume-analysis-requests`
- Consumes from: `resume-analysis-results`

### 3. Frontend (React/TypeScript) - Port 3000
**Purpose:** User interface and interaction

**Features:**
- Modern React with TypeScript
- Authentication modal (login/register)
- File upload interface
- Real-time status updates
- Jobscan-style ATS analysis display
- Responsive design with Tailwind CSS

## Event-Driven Communication

### Kafka Topics

1. **`resume-analysis-requests`**
   - **Producer:** Java Backend
   - **Consumer:** Python AI Service
   - **Message Format:**
   ```json
   {
     "requestId": "uuid",
     "userId": "user-uuid",
     "resumeText": "resume content",
     "jobDescription": "job description",
     "requestType": "ATS_ANALYSIS|RESUME_REWRITE|FEEDBACK_GENERATION"
   }
   ```

2. **`resume-analysis-results`**
   - **Producer:** Python AI Service
   - **Consumer:** Java Backend
   - **Message Format:**
   ```json
   {
     "requestId": "uuid",
     "userId": "user-uuid",
     "result": { /* AI analysis results */ },
     "status": "completed|failed"
   }
   ```

## Data Flow

### Synchronous Flow (Paid Users)
1. User uploads resume and job description
2. Frontend sends request to Java backend
3. Java backend calls AI service directly
4. Results returned immediately to user

### Asynchronous Flow (Free Users)
1. User uploads resume and job description
2. Frontend sends request to Java backend
3. Java backend publishes to Kafka topic
4. AI service consumes and processes request
5. AI service publishes results to Kafka
6. Java backend consumes results and updates status
7. Frontend polls for status updates

## Setup Instructions

### Prerequisites
- Java 17+
- Python 3.8+
- Node.js 16+
- Kafka (local or cloud)
- Maven

### 1. Start Kafka
```bash
# Using Docker
docker run -p 9092:9092 apache/kafka:2.13-3.6.0

# Or using local installation
bin/kafka-server-start.sh config/server.properties
```

### 2. Start AI Service
```bash
cd ai-service
pip install -r requirements.txt
python ai_service_simplified.py
```

### 3. Start Java Backend
```bash
cd server/server
mvn spring-boot:run
```

### 4. Start Frontend
```bash
cd client
npm install
npm run dev
```

## Configuration

### Environment Variables

**AI Service:**
- `KAFKA_BOOTSTRAP_SERVERS` - Kafka server address
- `OPENAI_API_KEY` - OpenAI API key
- `DEEPSEEK_API_KEY` - DeepSeek API key

**Java Backend:**
- `spring.kafka.bootstrap-servers` - Kafka server address
- `ai.service.url` - AI service URL
- `jwt.secret` - JWT signing secret

## Benefits of This Architecture

1. **Scalability:** Services can scale independently
2. **Resilience:** Event-driven communication provides fault tolerance
3. **Separation of Concerns:** AI logic separate from business logic
4. **Async Processing:** Free users get queued processing
5. **Technology Diversity:** Best tool for each job (Python for AI, Java for business)
6. **Event Sourcing:** All interactions are logged and traceable

## Future Enhancements

1. **Database Migration:** Replace H2 with PostgreSQL/MySQL
2. **Message Queuing:** Add RabbitMQ for additional queue management
3. **Monitoring:** Add Prometheus/Grafana for metrics
4. **Containerization:** Docker containers for all services
5. **Load Balancing:** Nginx reverse proxy
6. **Caching:** Redis for session management
7. **CI/CD:** GitHub Actions for automated deployment 