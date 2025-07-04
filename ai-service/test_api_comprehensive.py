#!/usr/bin/env python3
"""
Test script for the comprehensive ATS analysis API endpoint.
"""

import requests
import json

def test_comprehensive_ats_api():
    """Test the comprehensive ATS analysis API endpoint."""
    
    # Sample data
    test_data = {
        "resume_text": """
        SUMMARY
        Experienced Python developer with 3 years of experience in web development.
        
        SKILLS
        Python, JavaScript, HTML, CSS
        
        EXPERIENCE
        Developed web applications using Python and Django.
        Built responsive user interfaces with React and JavaScript.
        Collaborated with cross-functional teams to deliver projects on time.
        
        PROJECTS
        E-commerce platform built with Django and PostgreSQL.
        Portfolio website using React and Node.js.
        
        EDUCATION
        Bachelor's degree in Computer Science from XYZ University.
        """,
        "jd_text": """
        We are looking for a Full Stack Developer with expertise in:
        - Python programming
        - React and JavaScript
        - AWS cloud services
        - Docker containerization
        - PostgreSQL database management
        - RESTful API development
        
        The ideal candidate should have experience with:
        - Microservices architecture
        - CI/CD pipelines
        - Agile development methodologies
        """
    }
    
    print("🔍 **Testing Comprehensive ATS Analysis API**")
    print("=" * 50)
    
    try:
        # Make API call
        response = requests.post(
            "http://localhost:8000/comprehensive-ats-analysis",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ API call successful!")
            print(f"📊 Overall ATS Score: {result.get('overall_ats_score', 'N/A')}%")
            print(f"🎯 Overall ATS Compliance: {result.get('overall_ats_compliance', 'N/A')}%")
            print(f"📋 Compliance Status: {result.get('ats_compliance_status', 'N/A')}")
            
            print(f"\n📝 **Comprehensive Recommendations:**")
            for rec in result.get('comprehensive_recommendations', [])[:5]:  # Show first 5
                print(f"  • {rec}")
            
            print(f"\n✨ **Section Rewrites:**")
            section_rewrites = result.get('section_rewrites', {})
            for section_name, rewrites in section_rewrites.items():
                print(f"\n  **{section_name.upper()}**")
                print(f"    ATS Compliance: {rewrites.get('ats_compliance_score', 0):.1%}")
                
                if rewrites.get('improved_content'):
                    print(f"    📝 **Improved Content:**")
                    content = rewrites['improved_content']
                    if isinstance(content, list):
                        for i, item in enumerate(content[:3]):  # Show first 3
                            print(f"      {i+1}. {item}")
                    else:
                        print(f"      {content}")
                
                if rewrites.get('skill_integration'):
                    print(f"    🔧 **Skill Integration:**")
                    for integration in rewrites['skill_integration'][:2]:  # Show first 2
                        print(f"      • {integration}")
            
            print(f"\n🎯 **Action Plan:**")
            for action in result.get('action_plan', []):
                print(f"  {action}")
                
        else:
            print(f"❌ API call failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_comprehensive_ats_api() 