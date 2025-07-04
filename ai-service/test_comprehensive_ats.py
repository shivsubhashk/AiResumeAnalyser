#!/usr/bin/env python3
"""
Test script for comprehensive ATS analysis with precise recommendations and section rewrites.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from similarity import calculate_section_to_jd_matching

def test_comprehensive_ats():
    """Test the comprehensive ATS analysis with sample data."""
    
    # Sample resume
    test_resume = """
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
    """
    
    # Sample job description
    test_jd = """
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
    
    print("🔍 **Comprehensive ATS Analysis Test**")
    print("=" * 50)
    
    # Run the analysis
    section_analysis = calculate_section_to_jd_matching(test_resume, test_jd)
    
    # Display results
    print(f"\n📊 **Overall Analysis:**")
    overall_score = sum(section['score'] for section in section_analysis.values()) / len(section_analysis)
    print(f"Overall ATS Score: {overall_score:.1%}")
    
    print(f"\n📋 **Section-by-Section Analysis:**")
    for section_name, analysis in section_analysis.items():
        print(f"\n**{section_name.upper()}**")
        print(f"  Score: {analysis['score']:.1%}")
        print(f"  Matched Skills: {', '.join(analysis['matched_skills'])}")
        print(f"  Missing Skills: {', '.join(analysis['missing_skills'])}")
        print(f"  ATS Compliance: {analysis['rewrites']['ats_compliance_score']:.1%}")
        
        print(f"  📝 **Recommendations:**")
        for rec in analysis['recommendations']:
            print(f"    {rec}")
        
        if analysis['rewrites']['improved_content']:
            print(f"  ✨ **Improved Content:**")
            if isinstance(analysis['rewrites']['improved_content'], list):
                for i, content in enumerate(analysis['rewrites']['improved_content'][:3]):  # Show first 3
                    print(f"    {i+1}. {content}")
            else:
                print(f"    {analysis['rewrites']['improved_content']}")
        
        if analysis['rewrites']['skill_integration']:
            print(f"  🔧 **Skill Integration:**")
            for integration in analysis['rewrites']['skill_integration'][:2]:  # Show first 2
                print(f"    • {integration}")
    
    print(f"\n🎯 **Action Plan for 100% ATS Compliance:**")
    for section_name, analysis in section_analysis.items():
        if analysis['rewrites']['ats_compliance_score'] < 0.8:
            print(f"• **{section_name.title()}**: {len(analysis['missing_skills'])} skills missing")
            if analysis['rewrites']['skill_integration']:
                print(f"  - {analysis['rewrites']['skill_integration'][0]}")

if __name__ == "__main__":
    test_comprehensive_ats() 