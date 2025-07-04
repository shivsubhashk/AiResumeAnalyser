#!/usr/bin/env python3
"""
Simple test for ATS compliance checker.
"""

from ats_checker import ATSComplianceChecker

def test_ats_checker():
    """Test the ATS compliance checker with sample data."""
    
    # Initialize checker
    checker = ATSComplianceChecker()
    
    # Sample resume with issues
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
    """
    
    print("🔍 Testing ATS Compliance Checker")
    print("=" * 50)
    
    # Run compliance check
    result = checker.check_compliance(sample_resume, sample_jd)
    
    print(f"📊 ATS Compliance Score: {result['ats_compliance_score']}%")
    print(f"🎯 Compliance Level: {result['compliance_level']}")
    print(f"📋 Checks: {result['checks']['passed']} passed, {result['checks']['warnings']} warnings, {result['checks']['failed']} failed")
    
    # Show detailed checks
    print(f"\n📋 Detailed Checks:")
    for check in result['detailed_checks']:
        status = "✅" if check['level'] == 'PASS' else "⚠️" if check['level'] == 'WARNING' else "❌"
        print(f"   {status} {check['checkpoint']}: {check['details']}")
    
    # Show failed checks
    if result['failed_checks']:
        print(f"\n❌ Failed Checks:")
        for check in result['failed_checks']:
            print(f"   • {check['checkpoint']}: {check['details']}")
            print(f"     Recommendation: {check['recommendation']}")
    
    # Show warnings
    if result['warnings']:
        print(f"\n⚠️  Warnings:")
        for warning in result['warnings']:
            print(f"   • {warning['checkpoint']}: {warning['details']}")
            print(f"     Recommendation: {warning['recommendation']}")
    
    # Show priority actions
    if result['priority_actions']:
        print(f"\n🎯 Priority Actions:")
        for action in result['priority_actions']:
            print(f"   • {action}")
    
    # Show recommendations
    if result['recommendations']:
        print(f"\n💡 Recommendations:")
        for rec in result['recommendations'][:5]:  # Show first 5
            print(f"   • {rec}")
    
    print(f"\n✅ Test completed successfully!")

if __name__ == "__main__":
    test_ats_checker() 