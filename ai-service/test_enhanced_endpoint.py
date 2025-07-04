#!/usr/bin/env python3
"""
Test script for the enhanced-ats-score endpoint to verify section rewrites are included.
"""

import requests
import json

def test_enhanced_endpoint():
    """Test the enhanced-ats-score endpoint for section rewrites."""
    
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
    
    print("🔍 **Testing Enhanced ATS Score Endpoint**")
    print("=" * 50)
    
    try:
        # Make API call to the enhanced endpoint
        response = requests.post(
            "http://localhost:8000/enhanced-ats-score",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ API call successful!")
            print(f"📊 Overall ATS Score: {result.get('overall_ats_score', 'N/A')}%")
            print(f"🎯 Overall ATS Compliance: {result.get('overall_ats_compliance', 'N/A')}%")
            print(f"📋 Compliance Status: {result.get('ats_compliance_status', 'N/A')}")
            
            # Check if section rewrites are included
            section_rewrites = result.get('section_rewrites', {})
            if section_rewrites:
                print(f"\n✅ **Section Rewrites Found!**")
                print(f"Number of sections with rewrites: {len(section_rewrites)}")
                
                for section_name, rewrites in section_rewrites.items():
                    print(f"\n  **{section_name.upper()}**")
                    print(f"    ATS Compliance: {rewrites.get('ats_compliance_score', 0):.1%}")
                    
                    if rewrites.get('improved_content'):
                        print(f"    📝 **Improved Content:**")
                        content = rewrites['improved_content']
                        if isinstance(content, list):
                            for i, item in enumerate(content[:2]):  # Show first 2
                                print(f"      {i+1}. {item}")
                        else:
                            print(f"      {content}")
                    
                    if rewrites.get('skill_integration'):
                        print(f"    🔧 **Skill Integration:**")
                        for integration in rewrites['skill_integration'][:1]:  # Show first 1
                            print(f"      • {integration}")
            else:
                print(f"\n❌ **No Section Rewrites Found**")
                print(f"Available keys: {list(result.keys())}")
            
            # Show action plan
            action_plan = result.get('action_plan', [])
            if action_plan:
                print(f"\n🎯 **Action Plan:**")
                for action in action_plan:
                    print(f"  {action}")
                
        else:
            print(f"❌ API call failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_enhanced_endpoint() 