#!/usr/bin/env python3
"""
Test script for the new section-wise PDF generation endpoint.
"""

import requests
import json
import base64

def test_section_pdf_generation():
    """Test the new /generate-section-pdf endpoint."""
    
    # Test data
    resume_text = """
    PROFESSIONAL SUMMARY
    Experienced software developer with expertise in Java, Spring Boot, and microservices architecture.
    
    EXPERIENCE
    Software Developer at TechCorp (2022-2023)
    - Developed RESTful APIs using Java and Spring Boot
    - Implemented microservices architecture for scalable applications
    - Worked with MySQL database and Redis caching
    
    Software Developer at StartupXYZ (2020-2022)
    - Built full-stack web applications using React and Node.js
    - Integrated third-party APIs and payment gateways
    - Deployed applications on AWS cloud infrastructure
    
    PROJECTS
    E-commerce Platform
    - Built a complete e-commerce solution with user authentication
    - Implemented payment processing with Stripe API
    - Used Docker for containerization and deployment
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology, 2020
    
    SKILLS
    Programming Languages: Java, JavaScript, Python
    Frameworks: Spring Boot, React, Node.js
    Databases: MySQL, MongoDB, Redis
    Cloud: AWS, Docker, Kubernetes
    """
    
    job_description = """
    Senior Software Engineer
    
    We are looking for a Senior Software Engineer with expertise in:
    - Java and Spring Boot for backend development
    - Microservices architecture and RESTful APIs
    - Cloud platforms (AWS, Azure, or GCP)
    - Database design and optimization (SQL and NoSQL)
    - DevOps practices and CI/CD pipelines
    - Docker and Kubernetes for containerization
    - Agile development methodologies
    
    Required Skills:
    - 5+ years of experience in software development
    - Strong knowledge of Java, Spring Boot, and microservices
    - Experience with cloud platforms (AWS preferred)
    - Knowledge of Docker, Kubernetes, and CI/CD
    - Experience with SQL and NoSQL databases
    - Understanding of RESTful APIs and API design
    - Familiarity with Agile/Scrum methodologies
    
    Nice to have:
    - Experience with React or Angular frontend development
    - Knowledge of message queues (Kafka, RabbitMQ)
    - Experience with monitoring and logging tools
    - Understanding of security best practices
    """
    
    # Test the endpoint
    url = "http://localhost:8000/generate-section-pdf"
    
    payload = {
        "resume_text": resume_text,
        "jd_text": job_description
    }
    
    try:
        print("Testing section-wise PDF generation...")
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get("success"):
                print("✅ PDF generation successful!")
                
                # Save the PDF
                pdf_data = base64.b64decode(result["data"])
                with open("section_analysis_report.pdf", "wb") as f:
                    f.write(pdf_data)
                print("📄 PDF saved as 'section_analysis_report.pdf'")
                
                # Show analysis summary
                analysis = result.get("analysis", {})
                overall_score = analysis.get("overall_ats_score", 0)
                print(f"📊 Overall ATS Score: {overall_score:.1f}%")
                
                # Show section scores
                section_analysis = analysis.get("section_analysis", {})
                print("\n📈 Section Scores:")
                for section, data in section_analysis.items():
                    score = data.get("score", 0)
                    print(f"   {section.capitalize()}: {score:.1f}%")
                
                # Show missing skills
                missing_skills = analysis.get("missing_skills", [])
                if missing_skills:
                    print(f"\n❌ Missing Skills ({len(missing_skills)}):")
                    for skill in missing_skills[:10]:  # Show first 10
                        print(f"   • {skill}")
                
                # Show rewrites count
                total_rewrites = 0
                for section_data in section_analysis.values():
                    rewrites = section_data.get("rewrites", [])
                    total_rewrites += len(rewrites)
                
                print(f"\n✏️  Total Section Rewrites: {total_rewrites}")
                
            else:
                print(f"❌ PDF generation failed: {result.get('error', 'Unknown error')}")
                
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_section_pdf_generation() 