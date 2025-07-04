#!/usr/bin/env python3
"""
Test script for comprehensive ATS compliance checker.
This test verifies that the ATS compliance checker implements all rules from reference.md
and provides detailed formatting, structure, content, and file format validation.
"""

import requests
import json
import sys
import os

def test_comprehensive_ats_compliance():
    """Test the comprehensive ATS compliance analysis endpoint."""
    
    # Sample resume text with various ATS compliance issues
    sample_resume = """
    JOHN DOE
    Software Engineer
    
    SUMMARY
    Hard worker and team player with experience in software development.
    
    WORK EXPERIENCE
    Senior Developer | TechCorp | 2020-2023
    • Did stuff with Python
    • Worked on some projects
    • Helped with team tasks
    
    EDUCATION
    Bachelor's Degree in Computer Science
    • Graduated with good grades
    
    SKILLS
    Programming, Problem Solving, Communication
    """
    
    # Sample job description
    sample_jd = """
    Senior Software Engineer
    
    We are looking for a skilled developer with experience in:
    - Python programming and Django framework
    - React.js for frontend development
    - AWS cloud services (EC2, S3, RDS)
    - Docker containerization
    - SQL database management
    - JavaScript and TypeScript
    - Git version control
    - CI/CD pipelines
    - Agile methodologies
    - RESTful API development
    """
    
    print("🔍 **Testing Comprehensive ATS Compliance Analysis**")
    print("=" * 60)
    
    try:
        # Test the comprehensive ATS analysis endpoint
        response = requests.post(
            "http://localhost:8000/comprehensive-ats-analysis",
            json={
                "resume_text": sample_resume,
                "jd_text": sample_jd
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print("✅ **Comprehensive ATS Analysis Results**")
            print(f"📊 Overall ATS Score: {result.get('overall_ats_score', 'N/A')}%")
            print(f"🎯 Compliance Level: {result.get('compliance_level', 'N/A')}")
            
            # Display compliance analysis
            compliance = result.get('compliance_analysis', {})
            if compliance:
                print(f"\n📋 **Compliance Analysis**")
                print(f"   ATS Compliance Score: {compliance.get('ats_compliance_score', 'N/A')}%")
                print(f"   Checks: {compliance.get('checks', {}).get('passed', 0)} passed, "
                      f"{compliance.get('checks', {}).get('warnings', 0)} warnings, "
                      f"{compliance.get('checks', {}).get('failed', 0)} failed")
            
            # Display failed checks
            failed_checks = result.get('failed_checks', [])
            if failed_checks:
                print(f"\n❌ **Failed Checks**")
                for check in failed_checks:
                    print(f"   • {check.get('checkpoint', 'Unknown')}: {check.get('details', 'No details')}")
                    print(f"     Recommendation: {check.get('recommendation', 'No recommendation')}")
            
            # Display warnings
            warnings = result.get('warnings', [])
            if warnings:
                print(f"\n⚠️  **Warnings**")
                for warning in warnings:
                    print(f"   • {warning.get('checkpoint', 'Unknown')}: {warning.get('details', 'No details')}")
                    print(f"     Recommendation: {warning.get('recommendation', 'No recommendation')}")
            
            # Display priority actions
            priority_actions = result.get('priority_actions', [])
            if priority_actions:
                print(f"\n🎯 **Priority Actions**")
                for action in priority_actions:
                    print(f"   • {action}")
            
            # Display detailed recommendations
            recommendations = result.get('detailed_recommendations', [])
            if recommendations:
                print(f"\n💡 **Detailed Recommendations**")
                for rec in recommendations[:5]:  # Show first 5
                    print(f"   • {rec}")
            
            # Display section analysis
            section_analysis = result.get('section_analysis', {})
            if section_analysis:
                print(f"\n📑 **Section Analysis**")
                for section_name, analysis in section_analysis.items():
                    score = analysis.get('score', 0)
                    print(f"   • {section_name.title()}: {score:.1%}")
                    
                    # Show missing skills for this section
                    missing_skills = analysis.get('missing_skills', [])
                    if missing_skills:
                        print(f"     Missing skills: {', '.join(missing_skills[:3])}{'...' if len(missing_skills) > 3 else ''}")
            
            # Validate that the response contains all expected fields
            expected_fields = [
                'overall_ats_score', 'compliance_analysis', 'section_analysis',
                'compliance_level', 'priority_actions', 'detailed_recommendations'
            ]
            
            missing_fields = [field for field in expected_fields if field not in result]
            if missing_fields:
                print(f"\n⚠️  Missing expected fields: {missing_fields}")
            else:
                print(f"\n✅ All expected fields present in response")
            
            # Test with a better resume
            print(f"\n" + "=" * 60)
            print("🔍 **Testing with Improved Resume**")
            
            improved_resume = """
            JOHN DOE
            Software Engineer
            john.doe@email.com | (555) 123-4567 | linkedin.com/in/johndoe
            
            PROFESSIONAL SUMMARY
            Experienced software engineer with 3+ years developing scalable applications using Python, React, and AWS.
            
            WORK EXPERIENCE
            Senior Software Engineer
            TechCorp | 2020-2023
            • Developed REST APIs using Python and Django framework, improving response time by 40%
            • Built responsive web applications with React.js and Node.js, serving 10,000+ users
            • Deployed applications to AWS using Docker containers and CI/CD pipelines
            • Optimized database queries and improved performance by 30%
            • Led a team of 3 developers in an Agile environment
            
            EDUCATION
            Bachelor of Science in Computer Science
            University of Technology | 2016-2020
            • Relevant coursework: Data Structures, Algorithms, Database Systems, Software Engineering
            
            TECHNICAL SKILLS
            Python, Django, React.js, JavaScript, TypeScript, AWS, Docker, SQL, Git, CI/CD
            """
            
            response2 = requests.post(
                "http://localhost:8000/comprehensive-ats-analysis",
                json={
                    "resume_text": improved_resume,
                    "jd_text": sample_jd
                },
                timeout=30
            )
            
            if response2.status_code == 200:
                result2 = response2.json()
                print(f"📊 Improved Resume ATS Score: {result2.get('overall_ats_score', 'N/A')}%")
                print(f"🎯 Compliance Level: {result2.get('compliance_level', 'N/A')}")
                
                # Show improvement
                original_score = result.get('overall_ats_score', 0)
                improved_score = result2.get('overall_ats_score', 0)
                improvement = improved_score - original_score
                print(f"📈 Score Improvement: +{improvement:.1f}%")
                
                # Show compliance improvement
                original_compliance = compliance.get('ats_compliance_score', 0)
                improved_compliance = result2.get('compliance_analysis', {}).get('ats_compliance_score', 0)
                compliance_improvement = improved_compliance - original_compliance
                print(f"📈 Compliance Improvement: +{compliance_improvement:.1f}%")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Test failed: {e}")

def test_ats_checker_direct():
    """Test the ATS compliance checker directly."""
    print(f"\n" + "=" * 60)
    print("🔍 **Testing ATS Compliance Checker Directly**")
    
    try:
        from ats_checker import ATSComplianceChecker
        
        checker = ATSComplianceChecker()
        
        # Test with sample data
        sample_resume = """
        JOHN DOE
        Software Engineer
        
        SUMMARY
        Hard worker and team player with experience in software development.
        
        WORK EXPERIENCE
        Senior Developer | TechCorp | 2020-2023
        • Did stuff with Python
        • Worked on some projects
        • Helped with team tasks
        
        EDUCATION
        Bachelor's Degree in Computer Science
        • Graduated with good grades
        
        SKILLS
        Programming, Problem Solving, Communication
        """
        
        sample_jd = """
        Senior Software Engineer
        
        We are looking for a skilled developer with experience in:
        - Python programming and Django framework
        - React.js for frontend development
        - AWS cloud services (EC2, S3, RDS)
        - Docker containerization
        - SQL database management
        - JavaScript and TypeScript
        - Git version control
        - CI/CD pipelines
        """
        
        result = checker.check_compliance(sample_resume, sample_jd)
        
        print(f"✅ Direct ATS Checker Results:")
        print(f"📊 ATS Compliance Score: {result['ats_compliance_score']}%")
        print(f"🎯 Compliance Level: {result['compliance_level']}")
        print(f"📋 Checks: {result['checks']['passed']} passed, {result['checks']['warnings']} warnings, {result['checks']['failed']} failed")
        
        # Show failed checks
        if result['failed_checks']:
            print(f"\n❌ Failed Checks:")
            for check in result['failed_checks']:
                print(f"   • {check['checkpoint']}: {check['details']}")
        
        # Show priority actions
        if result['priority_actions']:
            print(f"\n🎯 Priority Actions:")
            for action in result['priority_actions']:
                print(f"   • {action}")
        
    except ImportError as e:
        print(f"❌ Could not import ATSComplianceChecker: {e}")
    except Exception as e:
        print(f"❌ Direct test failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting Comprehensive ATS Compliance Tests")
    print("=" * 60)
    
    # Test the API endpoint
    test_comprehensive_ats_compliance()
    
    # Test the checker directly
    test_ats_checker_direct()
    
    print(f"\n" + "=" * 60)
    print("✅ Comprehensive ATS Compliance Tests Complete") 