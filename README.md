# AI-Powered Resume Generator & ATS Optimizer

A comprehensive AI-powered resume optimization system that helps job seekers create ATS-friendly resumes, get personalized feedback, and track their progress across multiple job applications.

## 🚀 **Features**

### Core Functionality
- **📄 Resume Parsing** - Extract structured content from PDF, DOCX, and TXT files
- **🎯 ATS Scoring** - Advanced scoring using embeddings, NER, and keyphrase extraction
- **🤖 AI Rewriting** - Intelligent resume bullet rewriting with missing skill integration
- **📊 Feedback Engine** - Comprehensive AI-powered feedback with actionable recommendations
- **📈 Version Management** - Save and track different resume versions
- **🔍 Bulk Comparison** - Compare resume against multiple job descriptions
- **📝 Cover Letter Generation** - AI-generated personalized cover letters
- **📄 LaTeX Generation** - Professional LaTeX resume templates
- **📱 PDF Export** - ATS-friendly PDF generation

### Advanced AI Features
- **🧠 Multi-LLM Fallback** - Automatic fallback between OpenAI, Anthropic, HuggingFace, and local DeepSeek
- **🔍 Semantic Matching** - Advanced similarity scoring using sentence transformers
- **📋 Skill Extraction** - Intelligent skill identification and validation
- **🎨 Section-wise Optimization** - Targeted improvements for each resume section

## 🏗️ **Architecture**

### Frontend (React + TypeScript + Tailwind CSS)
- Modern, responsive UI with professional design
- Real-time feedback and progress tracking
- Modal-based feature access
- File upload and text processing
- Interactive ATS score visualization

### Backend (Spring Boot + Java)
- RESTful API endpoints
- File processing and text extraction
- CORS configuration
- PDF generation capabilities
- Integration with AI microservice

### AI Microservice (Python + FastAPI)
- **Core Models:**
  - Sentence Transformers for embeddings
  - spaCy for NER and text processing
  - KeyBERT for keyphrase extraction
  - DeepSeek R1 for local LLM processing
- **Advanced Features:**
  - Multi-provider LLM fallback system
  - Intelligent skill validation
  - Comprehensive feedback generation
  - Version management and tracking

## 🛠️ **Installation & Setup**

### Prerequisites
- Python 3.11+
- Node.js 18+
- Java 17+
- Maven

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AIResume
   ```

2. **Start the AI Microservice**
   ```bash
   cd ai-service
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn api:app --host 0.0.0.0 --port 8000
   ```

3. **Start the Spring Boot Backend**
   ```bash
   cd server/server
   mvn spring-boot:run
   ```

4. **Start the React Frontend**
   ```bash
   cd client
   npm install
   npm run dev
   ```

5. **Access the application**
   - Frontend: http://localhost:5173
   - Backend: http://localhost:8080
   - AI Service: http://localhost:8000

## 📋 **API Endpoints**

### AI Service Endpoints
- `POST /ats-score` - Calculate ATS compatibility score
- `POST /rewrite` - AI-powered resume rewriting
- `POST /feedback` - Generate comprehensive feedback
- `POST /save-version` - Save resume version
- `GET /get-versions` - Retrieve saved versions
- `POST /bulk-compare` - Compare against multiple jobs
- `POST /parse-resume` - Parse resume structure
- `POST /optimize-resume` - Full resume optimization
- `GET /llm-status` - Check LLM provider status

### Backend Endpoints
- `POST /upload` - File upload and text extraction
- `POST /match` - ATS scoring with AI service integration
- `POST /rewrite` - Resume rewriting
- `POST /generate-cover` - Cover letter generation
- `POST /generate-latex` - LaTeX resume generation
- `POST /generate-pdf` - PDF generation

## 🎯 **Usage Workflow**

1. **Upload Resume** - Upload your resume in PDF, DOCX, or TXT format
2. **Paste Job Description** - Enter the target job description
3. **Get ATS Score** - View detailed compatibility analysis
4. **AI Rewriting** - Get AI-enhanced resume bullets
5. **Get Feedback** - Receive comprehensive improvement recommendations
6. **Save Versions** - Track different iterations
7. **Bulk Compare** - Test against multiple job descriptions
8. **Export** - Download optimized PDF, LaTeX, or cover letter

## 🔧 **Configuration**

### Environment Variables
```bash
# AI Service
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
HUGGINGFACE_API_KEY=your_huggingface_key

# Backend
SPRING_PROFILES_ACTIVE=dev
```

### LLM Provider Priority
The system automatically falls back between providers:
1. DeepSeek R1 (Local) - Primary for rewriting and feedback
2. OpenAI GPT-4 - Fallback for complex tasks
3. Anthropic Claude - Alternative fallback
4. HuggingFace - Final fallback

## 📊 **ATS Scoring Algorithm**

The system uses a weighted scoring model:
- **Skills Match (40%)** - Technical skills, tools, and technologies
- **Experience Relevance (40%)** - Role alignment and experience depth
- **Phrasing Optimization (20%)** - Keyword density and ATS-friendly language

## 🎨 **Features in Detail**

### AI Feedback Engine
- **Overall Assessment** - High-level resume evaluation
- **Strengths & Weaknesses** - Detailed analysis of resume sections
- **Priority Improvements** - Actionable recommendations with impact estimates
- **Skill Gaps** - Missing skills identification
- **Keywords to Add** - ATS optimization suggestions
- **Next Steps** - Step-by-step improvement roadmap

### Version Management
- **Save Versions** - Store different resume iterations
- **Track Progress** - Monitor ATS score improvements
- **Compare Versions** - Side-by-side analysis
- **User Notes** - Add context to each version

### Bulk Comparison
- **Multiple Job Testing** - Compare against several job descriptions
- **Score Ranking** - Identify best matches
- **Skill Analysis** - Track matching and missing skills across jobs
- **Summary Statistics** - Overall performance metrics

## 🚀 **Future Enhancements**

### Planned Features
- **LinkedIn Integration** - Import profile data
- **GitHub Analysis** - Code repository insights
- **Interview Preparation** - AI-powered interview coaching
- **Job Market Analysis** - Salary and demand insights
- **Resume Templates** - Industry-specific templates
- **Collaborative Editing** - Team feedback system

### Technical Improvements
- **Database Integration** - Persistent user data
- **Authentication** - User accounts and profiles
- **API Rate Limiting** - Production-ready scaling
- **Caching** - Performance optimization
- **Monitoring** - Usage analytics and error tracking

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 **License**

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 **Support**

For issues and questions:
1. Check the documentation
2. Review existing issues
3. Create a new issue with detailed information

---

**Built with ❤️ using React, Spring Boot, FastAPI, and advanced AI models**
