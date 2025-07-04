#!/usr/bin/env python3
"""
Debug script to test section-by-section analysis and identify issues.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from resume_parser import ResumeParser
from similarity import extract_skills_from_text, calculate_section_to_jd_matching

def debug_section_analysis():
    """Debug the section-by-section analysis to find why experience shows 0% match."""
    
    # Test resume with clear experience section
    test_resume = """
    SUMMARY
    Experienced Python developer with React skills.
    
    EXPERIENCE
    Built internal APIs in Java.
    Worked on AWS projects using Docker.
    Developed REST APIs using Node.js.
    Led migration to cloud infrastructure.
    
    PROJECTS
    E-commerce platform (React, AWS)
    Data pipeline using Python and SQL
    
    EDUCATION
    B.Tech in Computer Science
    
    SKILLS
    Python, React, AWS, Docker, Java, Node.js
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
    
    print("=== DEBUGGING SECTION-BY-SECTION ANALYSIS ===\n")
    
    # Step 1: Test resume parsing
    print("1. Testing Resume Parser:")
    parser = ResumeParser()
    parsed_resume = parser.parse_resume(test_resume)
    
    for section_name, content in parsed_resume.items():
        print(f"  {section_name}: {content}")
        if isinstance(content, list):
            print(f"    Number of bullets: {len(content)}")
    
    print("\n2. Testing Skill Extraction:")
    jd_skills = extract_skills_from_text(test_jd)
    print(f"  JD Skills: {jd_skills}")
    
    # Step 3: Test experience section specifically
    print("\n3. Testing Experience Section:")
    if 'experience' in parsed_resume:
        experience_bullets = parsed_resume['experience']
        print(f"  Experience bullets: {experience_bullets}")
        
        for i, bullet in enumerate(experience_bullets):
            bullet_skills = extract_skills_from_text(bullet)
            print(f"    Bullet {i+1}: '{bullet}'")
            print(f"    Extracted skills: {bullet_skills}")
            
            if jd_skills:
                matched = bullet_skills.intersection(jd_skills)
                missing = jd_skills - bullet_skills
                score = len(matched) / len(jd_skills) if jd_skills else 0.0
                print(f"    Matched skills: {matched}")
                print(f"    Missing skills: {missing}")
                print(f"    Score: {score:.2f}")
    
    # Step 4: Test full section analysis
    print("\n4. Testing Full Section Analysis:")
    try:
        section_analysis = calculate_section_to_jd_matching(test_resume, test_jd)
        
        if 'error' in section_analysis:
            print(f"  Error: {section_analysis['error']}")
        else:
            for section_name, analysis in section_analysis['section_analysis'].items():
                print(f"  {section_name}:")
                print(f"    Score: {analysis['score']}%")
                print(f"    Matched skills: {analysis['matched_skills']}")
                print(f"    Missing skills: {analysis['missing_skills']}")
                print(f"    Coverage: {analysis['coverage']}%")
                if 'bullet_count' in analysis:
                    print(f"    Bullet count: {analysis['bullet_count']}")
                    print(f"    Average bullet score: {analysis['average_bullet_score']}%")
                print(f"    Recommendations: {analysis['recommendations']}")
                print()
    except Exception as e:
        print(f"  Error in section analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_section_analysis() 