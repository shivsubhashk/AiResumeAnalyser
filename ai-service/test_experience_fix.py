#!/usr/bin/env python3
"""
Test script to verify the experience relevance calculation fix.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from similarity import calculate_experience_relevance, extract_skills_from_text

def test_experience_relevance():
    """Test the experience relevance calculation with sample data."""
    
    # Test resume with experience
    test_resume = """
    SUMMARY
    Experienced Python developer with React skills.
    
    EXPERIENCE
    Built internal APIs in Java.
    Worked on AWS projects using Docker.
    Developed REST APIs using Node.js.
    Led migration to cloud infrastructure.
    """
    
    # Test job description
    test_jd = """
    We are looking for a Python developer with experience in:
    - Python programming
    - React development
    - AWS cloud services
    - Docker containerization
    - REST API development
    - Java programming
    - Node.js development
    """
    
    print("=== TESTING EXPERIENCE RELEVANCE FIX ===\n")
    
    # Test skill extraction
    print("1. Testing Skill Extraction:")
    resume_skills = extract_skills_from_text(test_resume)
    jd_skills = extract_skills_from_text(test_jd)
    print(f"  Resume skills: {resume_skills}")
    print(f"  JD skills: {jd_skills}")
    
    if jd_skills:
        skill_overlap = len(resume_skills.intersection(jd_skills))
        skill_score = skill_overlap / len(jd_skills)
        print(f"  Skill overlap: {skill_overlap}/{len(jd_skills)} = {skill_score:.2f}")
    
    # Test experience relevance
    print("\n2. Testing Experience Relevance:")
    try:
        experience_score = calculate_experience_relevance(test_resume, test_jd)
        print(f"  Experience relevance score: {experience_score:.2f} ({experience_score*100:.1f}%)")
        
        if experience_score > 0:
            print("  ✅ Experience relevance calculation is working!")
        else:
            print("  ❌ Experience relevance calculation still returning 0")
            
    except Exception as e:
        print(f"  ❌ Error in experience relevance calculation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_experience_relevance() 