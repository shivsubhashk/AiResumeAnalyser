# AI Resume Optimizer - Phase-wise Implementation Plan

## Phase 1: Core Parsing & Extraction
- **Goal:** Extract structured content from resumes and job descriptions.
- **Tasks:**
  - Implement robust resume parser (PDF/DOCX/TXT → summary, experience, projects, education, skills)
  - Implement JD parser & skill extractor (roles, skills, tools, soft skills)
  - Test with multiple resume/JD formats
- **Deliverables:**
  - `/parse-resume` and `/parse-jd` endpoints
  - Output: structured JSON for both resume and JD
- **Checkpoint:**
  - Can parse and extract all sections from at least 3 real resumes and 3 JDs

---

## Phase 2: Semantic Matching & ATS Scoring ✅
- **Goal:** Match resume sections to JD requirements and compute ATS score
- **Tasks:**
  - ✅ Implement semantic similarity engine (Sentence-BERT, cosine similarity)
  - ✅ Compute section/bullet-to-JD match
  - ✅ Implement ATS scoring (skills %, experience %, phrasing %)
  - ✅ Return missing/matched skills, match score
- **Deliverables:**
  - ✅ `/enhanced-ats-score` endpoint
  - ✅ Output: match score, missing/matched skills, breakdown, section analysis
- **Checkpoint:**
  - ✅ Can show accurate match/missing skills and a reasonable ATS score for test cases

---

## Phase 3: Section-wise Rewriting & Enrichment ✅
- **Goal:** Rewrite/enrich each resume section using LLMs and JD context
- **Tasks:**
  - ✅ Implement section-wise rewriter (summary, experience, projects, education, skills)
  - ✅ Use prompt templates from reference.md for each section
  - ✅ Add missing skills/keywords to relevant sections
  - ✅ Return both original and rewritten sections
- **Deliverables:**
  - ✅ `/rewrite` endpoint
  - ✅ Output: rewritten sections, missing skills, match score
- **Checkpoint:**
  - ✅ Rewritten resume sections are more tailored to the JD and include missing skills

---

## Phase 4: PDF Generation & Output Formatting ✅
- **Goal:** Generate a clean, ATS-friendly PDF resume from optimized content
- **Tasks:**
  - ✅ Implement markdown/HTML-to-PDF pipeline (ReportLab)
  - ✅ Use clear headers, bullet points, no tables/images
  - ✅ Add download endpoint for PDF
- **Deliverables:**
  - ✅ `/generate-pdf` endpoint
  - ✅ Output: downloadable PDF, final JSON summary
- **Checkpoint:**
  - ✅ PDF output matches reference formatting guidelines and passes ATS checks

---

## Phase 5: Feedback, Recommendations & Extensibility ✅
- **Goal:** Provide actionable feedback and prepare for future features
- **Tasks:**
  - ✅ Implement feedback/recommendation engine (e.g., GPT-4 feedback prompt)
  - ✅ Add endpoints for saving rewrites, versioning, and bulk JD comparison
  - ✅ Plan for LinkedIn/GitHub enrichment, frontend integration, etc.
- **Deliverables:**
  - ✅ `/feedback`, `/save-version`, `/get-versions`, `/bulk-compare` endpoints
  - ✅ Output: feedback, recommendations, versioned rewrites
- **Checkpoint:**
  - ✅ User receives actionable feedback and can track/compare multiple rewrites

---

## Phase 6: Paid vs. Unpaid Flows, Event-Driven Rewriting, and Productionization (Planned)

### Goals
- Support both paid (OpenAI LLM, instant) and unpaid (DeepSeek, async) user flows
- Implement event-driven (pub/sub) resume rewriting for unpaid users
- Add user authentication and account management
- Improve backend logging, monitoring, and admin visibility
- Enable user notifications and request status tracking

### Steps
1. **User Authentication & Account Management**
   - Implement login/signup (email/password, Google, etc.)
   - Store user info, plan (paid/unpaid), and usage history
   - Use JWT/session tokens for secure API access
   - Add user context to all backend/AI requests

2. **Paid vs. Unpaid Flow Logic**
   - Paid: Use OpenAI API for LLM rewriting (fast, synchronous)
   - Unpaid: Use DeepSeek for LLM rewriting (slower, async)
   - Route requests based on user plan
   - For unpaid, enqueue rewrite requests and return "processing" status

3. **Event-Driven / Pub-Sub Resume Rewriting**
   - Use a message queue (Redis, RabbitMQ, or DB table as queue)
   - Unpaid requests: store in queue, return immediately
   - Background worker processes queue, rewrites resume, updates user record
   - Notify user when rewrite is ready (email, in-app, or polling)

4. **User Notification & Polling**
   - Add "My Requests" or "History" page for request status
   - Show "In Progress" until rewrite is ready, then allow download/view
   - Optionally, send email or in-app notification when done

5. **Backend Improvements**
   - Logging: Use logging library for all API and background events
   - Monitoring: Integrate with Prometheus, Grafana, Sentry, etc.
   - Admin Dashboard: View user activity, queue status, errors, system health

6. **Payment Integration (for Paid Plan)**
   - Integrate Stripe, Razorpay, or other provider
   - Allow users to upgrade/downgrade plans
   - Enforce usage limits for unpaid users

7. **Scalability & Production Readiness**
   - Deploy with Docker/Kubernetes
   - Use production DB (Postgres, MySQL)
   - Secure endpoints (HTTPS, CORS, rate limiting)
   - Add automated tests and CI/CD

### Flow Diagram

```mermaid
flowchart TD
    A[User logs in] --> B{Paid or Unpaid?}
    B -- Paid --> C[Rewrite Resume (OpenAI, sync)]
    C --> D[Return rewritten resume instantly]
    B -- Unpaid --> E[Enqueue rewrite request (DeepSeek)]
    E --> F[Return 'processing' status]
    F --> G[Background worker rewrites resume]
    G --> H[Update user record, notify user]
    H --> I[User downloads rewritten resume]
```

### Key Technologies
- Auth: JWT, OAuth, Firebase Auth, or Auth0
- Queue: Redis, RabbitMQ, Celery, or custom DB queue
- Notifications: Email (SendGrid, SES), WebSockets, or polling
- Monitoring: Sentry, Prometheus, Grafana
- Payments: Stripe, Razorpay, PayPal

### Next Steps
- Decide on authentication provider and implement user accounts
- Add plan logic and backend routing for paid/unpaid
- Set up a queue and background worker for event-driven rewriting
- Add user-facing status/history page and notification system
- Integrate logging, monitoring, and (optionally) payments

---

## How to Use This Plan
- Work phase by phase; only move to the next phase when the checkpoint is met.
- Check off deliverables as you complete them.
- Use this file as a living document—update as you add features or change priorities. 