#!/usr/bin/env python3
"""
Test script for ATS compliance validation in PDF generation.
"""

import requests
import json

def test_ats_compliance_validation():
    """Test the ATS compliance validation for PDF generation endpoints."""
    
    # Test data - Resume with missing skills to test non-compliance
    resume_text = """
    PROFESSIONAL SUMMARY
    Experienced software developer with basic programming skills.
    
    EXPERIENCE
    Junior Developer at SmallTech (2022-2023)
    - Wrote simple scripts in Python
    - Used basic HTML and CSS
    - Worked with simple databases
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology, 2020
    
    SKILLS
    Programming Languages: Python, HTML, CSS
    Basic knowledge of databases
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
    
    # Test both endpoints
    endpoints = [
        ("/generate-pdf", "Enhanced PDF"),
        ("/generate-section-pdf", "Section Analysis PDF")
    ]
    
    for endpoint, name in endpoints:
        print(f"\n{'='*60}")
        print(f"Testing {name} Endpoint: {endpoint}")
        print(f"{'='*60}")
        
        url = f"http://localhost:8000{endpoint}"
        
        payload = {
            "resume_text": resume_text,
            "jd_text": job_description
        }
        
        try:
            print(f"Testing {name} generation with non-compliant resume...")
            response = requests.post(url, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                
                if not result.get("success") and result.get("ats_compliant") == False:
                    print("✅ ATS compliance validation working correctly!")
                    print(f"Current Score: {result.get('current_score', 0):.1f}%")
                    print(f"Target Score: {result.get('target_score', 100)}%")
                    
                    # Show missing skills
                    missing_skills = result.get('missing_skills', [])
                    if missing_skills:
                        print(f"\nMissing Skills ({len(missing_skills)}):")
                        for skill in missing_skills[:10]:
                            print(f"  • {skill}")
                    
                    # Show improvement plan
                    improvement_plan = result.get('improvement_plan', {})
                    if improvement_plan.get('priority_actions'):
                        print(f"\nPriority Actions:")
                        for action in improvement_plan['priority_actions']:
                            print(f"  • {action.get('action', 'Unknown action')}")
                    
                    print(f"\nMessage: {result.get('message', 'No message')}")
                    
                elif result.get("success") and result.get("ats_compliant") == True:
                    print("❌ Unexpected: Resume was marked as compliant when it shouldn't be")
                    print(f"Score: {result.get('analysis', {}).get('overall_ats_score', 0):.1f}%")
                    
                else:
                    print(f"❌ Unexpected response format: {result}")
                    
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

def test_compliant_resume():
    """Test with a more compliant resume to see if it passes validation."""
    
    # Test data - More compliant resume
    resume_text = """
    PROFESSIONAL SUMMARY
    Senior Software Engineer with 5+ years of experience in Java, Spring Boot, and microservices architecture.
    Expert in cloud platforms (AWS), Docker, Kubernetes, and CI/CD pipelines.
    
    EXPERIENCE
    Senior Software Engineer at TechCorp (2022-2023)
    - Developed RESTful APIs using Java and Spring Boot for microservices architecture
    - Implemented cloud-native applications on AWS with Docker and Kubernetes
    - Designed and optimized SQL and NoSQL databases for high-performance applications
    - Established CI/CD pipelines using Jenkins and GitLab for automated deployment
    - Led Agile/Scrum development teams and implemented DevOps best practices
    
    Software Engineer at StartupXYZ (2020-2022)
    - Built full-stack applications using React frontend and Node.js backend
    - Integrated third-party APIs and implemented RESTful API design patterns
    - Deployed applications on AWS cloud infrastructure with monitoring tools
    - Used message queues (Kafka) for real-time data processing
    
    PROJECTS
    E-commerce Platform
    - Built a complete e-commerce solution with user authentication and payment processing
    - Implemented microservices architecture with Docker containerization
    - Used AWS cloud services and implemented security best practices
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology, 2020
    
    SKILLS
    Programming Languages: Java, JavaScript, Python, SQL
    Frameworks: Spring Boot, React, Node.js, Express
    Cloud & DevOps: AWS, Docker, Kubernetes, Jenkins, GitLab CI/CD
    Databases: MySQL, MongoDB, Redis, PostgreSQL
    Message Queues: Kafka, RabbitMQ
    Monitoring: Prometheus, Grafana, ELK Stack
    Methodologies: Agile, Scrum, DevOps, Microservices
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
    
    print(f"\n{'='*60}")
    print("Testing with More Compliant Resume")
    print(f"{'='*60}")
    
    url = "http://localhost:8000/generate-pdf"
    
    payload = {
        "resume_text": resume_text,
        "jd_text": job_description
    }
    
    try:
        print("Testing PDF generation with more compliant resume...")
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get("success") and result.get("ats_compliant") == True:
                print("✅ Compliant resume passed validation!")
                print(f"Score: {result.get('analysis', {}).get('overall_ats_score', 0):.1f}%")
                print(f"Message: {result.get('message', 'No message')}")
                
                # Check if PDF data is present
                if result.get("data"):
                    print("✅ PDF data generated successfully")
                else:
                    print("❌ No PDF data in response")
                    
            else:
                print(f"❌ Compliant resume failed validation: {result}")
                
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_ats_compliance_validation()
    test_compliant_resume() 