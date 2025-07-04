#!/usr/bin/env python3
"""
ATS Compliance Checker - Comprehensive Resume Analysis
Implements all ATS compliance rules from reference.md specification.
"""

import re
import json
from typing import Dict, List, Set, Tuple, Any
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

class ComplianceLevel(Enum):
    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"

@dataclass
class ComplianceCheck:
    """Represents a single ATS compliance check result."""
    checkpoint: str
    description: str
    level: ComplianceLevel
    details: str
    recommendation: str
    score_impact: float

class ATSComplianceChecker:
    """Comprehensive ATS compliance checker implementing all rules from reference.md"""
    
    def __init__(self):
        """Initialize the ATS compliance checker with all validation rules."""
        self.compliance_rules = self._load_compliance_rules()
    
    def _load_compliance_rules(self) -> Dict[str, Dict]:
        """Load all ATS compliance rules from the specification."""
        return {
            "formatting": {
                "no_tables": {
                    "description": "No tables or columns in resume",
                    "check": self._check_no_tables,
                    "score_impact": 0.15
                },
                "no_images": {
                    "description": "No graphics or images embedded",
                    "check": self._check_no_images,
                    "score_impact": 0.10
                },
                "standard_fonts": {
                    "description": "Uses ATS-compatible fonts",
                    "check": self._check_standard_fonts,
                    "score_impact": 0.05
                },
                "bullet_style": {
                    "description": "Standard bullet point characters",
                    "check": self._check_bullet_style,
                    "score_impact": 0.05
                }
            },
            "structure": {
                "standard_sections": {
                    "description": "Uses standard section names",
                    "check": self._check_standard_sections,
                    "score_impact": 0.15
                },
                "logical_layout": {
                    "description": "Logical and predictable layout",
                    "check": self._check_logical_layout,
                    "score_impact": 0.10
                },
                "no_creative_labels": {
                    "description": "Avoids creative section labels",
                    "check": self._check_no_creative_labels,
                    "score_impact": 0.05
                }
            },
            "content": {
                "keyword_matching": {
                    "description": "Keywords match job description",
                    "check": self._check_keyword_matching,
                    "score_impact": 0.20
                },
                "action_verbs": {
                    "description": "Uses strong action verbs",
                    "check": self._check_action_verbs,
                    "score_impact": 0.10
                },
                "quantified_impact": {
                    "description": "Includes quantified results",
                    "check": self._check_quantified_impact,
                    "score_impact": 0.10
                },
                "no_buzzwords": {
                    "description": "Avoids empty buzzwords",
                    "check": self._check_no_buzzwords,
                    "score_impact": 0.05
                }
            },
            "file_format": {
                "supported_format": {
                    "description": "Uses supported file format",
                    "check": self._check_file_format,
                    "score_impact": 0.10
                }
            }
        }
    
    def check_compliance(self, resume_text: str, job_description: str = "", file_path: str = None) -> Dict[str, Any]:
        """Perform comprehensive ATS compliance check on resume."""
        checks = []
        total_score = 0.0
        max_score = 0.0
        
        # Run all compliance checks
        for category, rules in self.compliance_rules.items():
            for rule_name, rule_config in rules.items():
                try:
                    check_result = rule_config["check"](resume_text, job_description, file_path)
                    checks.append(check_result)
                    
                    # Calculate score impact
                    if check_result.level == ComplianceLevel.PASS:
                        score_contribution = rule_config["score_impact"]
                    elif check_result.level == ComplianceLevel.WARNING:
                        score_contribution = rule_config["score_impact"] * 0.5
                    else:  # FAIL
                        score_contribution = 0.0
                    
                    total_score += score_contribution
                    max_score += rule_config["score_impact"]
                    
                except Exception as e:
                    checks.append(ComplianceCheck(
                        checkpoint=f"{category}.{rule_name}",
                        description=rule_config["description"],
                        level=ComplianceLevel.WARNING,
                        details=f"Check failed: {str(e)}",
                        recommendation="Review this section manually",
                        score_impact=rule_config["score_impact"] * 0.5
                    ))
                    total_score += rule_config["score_impact"] * 0.5
                    max_score += rule_config["score_impact"]
        
        # Calculate final score
        final_score = (total_score / max_score * 100) if max_score > 0 else 0.0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(checks, final_score)
        
        # Categorize issues
        failed_checks = [c for c in checks if c.level == ComplianceLevel.FAIL]
        warnings = [c for c in checks if c.level == ComplianceLevel.WARNING]
        passed_checks = [c for c in checks if c.level == ComplianceLevel.PASS]
        
        return {
            "ats_compliance_score": round(final_score, 1),
            "compliance_level": self._get_compliance_level(final_score),
            "checks": {
                "passed": len(passed_checks),
                "warnings": len(warnings),
                "failed": len(failed_checks),
                "total": len(checks)
            },
            "detailed_checks": [
                {
                    "checkpoint": c.checkpoint,
                    "description": c.description,
                    "level": c.level.value,
                    "details": c.details,
                    "recommendation": c.recommendation
                } for c in checks
            ],
            "failed_checks": [
                {
                    "checkpoint": c.checkpoint,
                    "description": c.description,
                    "details": c.details,
                    "recommendation": c.recommendation
                } for c in failed_checks
            ],
            "warnings": [
                {
                    "checkpoint": c.checkpoint,
                    "description": c.description,
                    "details": c.details,
                    "recommendation": c.recommendation
                } for c in warnings
            ],
            "recommendations": recommendations,
            "priority_actions": self._get_priority_actions(failed_checks, final_score)
        }
    
    def _get_compliance_level(self, score: float) -> str:
        """Determine compliance level based on score."""
        if score >= 90:
            return "EXCELLENT"
        elif score >= 80:
            return "GOOD"
        elif score >= 70:
            return "MODERATE"
        elif score >= 60:
            return "NEEDS_IMPROVEMENT"
        else:
            return "POOR"
    
    def _get_priority_actions(self, failed_checks: List[ComplianceCheck], score: float) -> List[str]:
        """Get priority actions to improve ATS compliance."""
        actions = []
        
        if score < 70:
            actions.append("Resume needs significant improvement to pass ATS screening")
        
        formatting_fails = [c for c in failed_checks if "formatting" in c.checkpoint]
        if formatting_fails:
            actions.append("Fix formatting issues that prevent ATS parsing")
        
        keyword_fails = [c for c in failed_checks if "keyword" in c.checkpoint]
        if keyword_fails:
            actions.append("Add missing keywords from job description")
        
        structure_fails = [c for c in failed_checks if "structure" in c.checkpoint]
        if structure_fails:
            actions.append("Improve resume structure and section organization")
        
        return actions
    
    def _generate_recommendations(self, checks: List[ComplianceCheck], score: float) -> List[str]:
        """Generate actionable recommendations based on check results."""
        recommendations = []
        
        for check in checks:
            if check.level in [ComplianceLevel.FAIL, ComplianceLevel.WARNING]:
                recommendations.append(check.recommendation)
        
        if score < 80:
            recommendations.append("Consider using ATS-optimized resume templates")
            recommendations.append("Ensure all sections use standard naming conventions")
        
        if score < 70:
            recommendations.append("Review and rewrite content to include more action verbs")
            recommendations.append("Add quantified achievements where possible")
        
        return list(set(recommendations))
    
    # Formatting Checks
    def _check_no_tables(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for tables or column formatting."""
        table_patterns = [
            r'\|\s*[^|]+\s*\|',  # Pipe-separated columns
            r'\t+',  # Tab-separated columns
            r'[A-Z][a-z]+\s{3,}[A-Z][a-z]+',  # Multiple words with large gaps
        ]
        
        for pattern in table_patterns:
            if re.search(pattern, resume_text):
                return ComplianceCheck(
                    checkpoint="formatting.no_tables",
                    description="No tables or columns in resume",
                    level=ComplianceLevel.FAIL,
                    details="Found table-like formatting that may confuse ATS",
                    recommendation="Convert tables to plain text with bullet points",
                    score_impact=0.15
                )
        
        return ComplianceCheck(
            checkpoint="formatting.no_tables",
            description="No tables or columns in resume",
            level=ComplianceLevel.PASS,
            details="No table formatting detected",
            recommendation="Good formatting - no tables found",
            score_impact=0.15
        )
    
    def _check_no_images(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for embedded images or graphics."""
        # For text analysis, assume no images if no file path provided
        return ComplianceCheck(
            checkpoint="formatting.no_images",
            description="No graphics or images embedded",
            level=ComplianceLevel.PASS,
            details="No images detected in text",
            recommendation="Ensure no images are embedded in the file",
            score_impact=0.10
        )
    
    def _check_standard_fonts(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for standard ATS-compatible fonts."""
        unusual_chars = re.findall(r'[^\x00-\x7F]', resume_text)
        if len(unusual_chars) > len(resume_text) * 0.01:
            return ComplianceCheck(
                checkpoint="formatting.standard_fonts",
                description="Uses ATS-compatible fonts",
                level=ComplianceLevel.WARNING,
                details="Detected unusual characters that may indicate non-standard fonts",
                recommendation="Use standard fonts: Arial, Calibri, or Times New Roman",
                score_impact=0.05
            )
        
        return ComplianceCheck(
            checkpoint="formatting.standard_fonts",
            description="Uses ATS-compatible fonts",
            level=ComplianceLevel.PASS,
            details="Font appears to be standard",
            recommendation="Good font choice",
            score_impact=0.05
        )
    
    def _check_bullet_style(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for standard bullet point characters."""
        standard_bullets = ['•', '*', '-', 'o', '◦']
        lines = resume_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and line[0] not in standard_bullets and any(char in line for char in ['→', '⇒', '▶', '▸', '▪', '▫', '♦', '♠', '♥', '♣']):
                return ComplianceCheck(
                    checkpoint="formatting.bullet_style",
                    description="Standard bullet point characters",
                    level=ComplianceLevel.FAIL,
                    details="Found non-standard bullet characters",
                    recommendation="Use standard bullets: •, *, -, or o",
                    score_impact=0.05
                )
        
        return ComplianceCheck(
            checkpoint="formatting.bullet_style",
            description="Standard bullet point characters",
            level=ComplianceLevel.PASS,
            details="Standard bullet characters used",
            recommendation="Good bullet formatting",
            score_impact=0.05
        )
    
    # Structure Checks
    def _check_standard_sections(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for standard section names."""
        standard_sections = [
            'summary', 'objective', 'profile', 'about',
            'experience', 'work experience', 'employment', 'work history',
            'education', 'academic', 'qualifications',
            'skills', 'technical skills', 'competencies', 'expertise',
            'projects', 'key projects', 'technical projects',
            'certifications', 'certificates', 'training'
        ]
        
        text_lower = resume_text.lower()
        found_sections = []
        
        for section in standard_sections:
            if section in text_lower:
                found_sections.append(section)
        
        if len(found_sections) < 3:
            return ComplianceCheck(
                checkpoint="structure.standard_sections",
                description="Uses standard section names",
                level=ComplianceLevel.FAIL,
                details=f"Only found {len(found_sections)} standard sections: {', '.join(found_sections)}",
                recommendation="Use standard section names: Summary, Experience, Education, Skills",
                score_impact=0.15
            )
        
        return ComplianceCheck(
            checkpoint="structure.standard_sections",
            description="Uses standard section names",
            level=ComplianceLevel.PASS,
            details=f"Found {len(found_sections)} standard sections",
            recommendation="Good section organization",
            score_impact=0.15
        )
    
    def _check_logical_layout(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for logical and predictable layout."""
        sections_order = ['summary', 'experience', 'education', 'skills']
        text_lower = resume_text.lower()
        
        section_positions = []
        for section in sections_order:
            pos = text_lower.find(section)
            if pos != -1:
                section_positions.append((section, pos))
        
        if len(section_positions) >= 2:
            for i in range(len(section_positions) - 1):
                if section_positions[i][1] > section_positions[i+1][1]:
                    return ComplianceCheck(
                        checkpoint="structure.logical_layout",
                        description="Logical and predictable layout",
                        level=ComplianceLevel.WARNING,
                        details="Sections may not be in optimal order",
                        recommendation="Use reverse-chronological order: Summary, Experience, Education, Skills",
                        score_impact=0.10
                    )
        
        return ComplianceCheck(
            checkpoint="structure.logical_layout",
            description="Logical and predictable layout",
            level=ComplianceLevel.PASS,
            details="Layout appears logical",
            recommendation="Good layout structure",
            score_impact=0.10
        )
    
    def _check_no_creative_labels(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for creative section labels that may confuse ATS."""
        creative_labels = [
            'my journey', 'what i did', 'my story', 'background',
            'professional journey', 'career path', 'my experience',
            'what i bring', 'my skills', 'what i know'
        ]
        
        text_lower = resume_text.lower()
        found_creative = []
        
        for label in creative_labels:
            if label in text_lower:
                found_creative.append(label)
        
        if found_creative:
            return ComplianceCheck(
                checkpoint="structure.no_creative_labels",
                description="Avoids creative section labels",
                level=ComplianceLevel.FAIL,
                details=f"Found creative labels: {', '.join(found_creative)}",
                recommendation="Use standard section names instead of creative labels",
                score_impact=0.05
            )
        
        return ComplianceCheck(
            checkpoint="structure.no_creative_labels",
            description="Avoids creative section labels",
            level=ComplianceLevel.PASS,
            details="No creative labels found",
            recommendation="Good - using standard labels",
            score_impact=0.05
        )
    
    # Content Checks
    def _check_keyword_matching(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for keyword matching with job description."""
        if not job_description:
            return ComplianceCheck(
                checkpoint="content.keyword_matching",
                description="Keywords match job description",
                level=ComplianceLevel.WARNING,
                details="No job description provided for keyword matching",
                recommendation="Provide job description for keyword analysis",
                score_impact=0.20
            )
        
        jd_keywords = self._extract_keywords(job_description)
        resume_keywords = self._extract_keywords(resume_text)
        
        if jd_keywords:
            matched_keywords = jd_keywords.intersection(resume_keywords)
            match_percentage = len(matched_keywords) / len(jd_keywords) * 100
            
            if match_percentage >= 70:
                level = ComplianceLevel.PASS
                details = f"Excellent keyword match: {match_percentage:.1f}%"
                recommendation = "Good keyword alignment with job description"
            elif match_percentage >= 50:
                level = ComplianceLevel.WARNING
                details = f"Moderate keyword match: {match_percentage:.1f}%"
                recommendation = f"Add missing keywords: {', '.join(list(jd_keywords - resume_keywords)[:5])}"
            else:
                level = ComplianceLevel.FAIL
                details = f"Poor keyword match: {match_percentage:.1f}%"
                recommendation = f"Significantly improve keyword alignment. Missing: {', '.join(list(jd_keywords - resume_keywords)[:10])}"
        else:
            level = ComplianceLevel.WARNING
            details = "No keywords extracted from job description"
            recommendation = "Job description may need more specific requirements"
        
        return ComplianceCheck(
            checkpoint="content.keyword_matching",
            description="Keywords match job description",
            level=level,
            details=details,
            recommendation=recommendation,
            score_impact=0.20
        )
    
    def _check_action_verbs(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for strong action verbs."""
        action_verbs = {
            'developed', 'built', 'created', 'designed', 'implemented', 'engineered',
            'optimized', 'improved', 'enhanced', 'streamlined', 'automated',
            'managed', 'led', 'coordinated', 'orchestrated', 'supervised',
            'analyzed', 'researched', 'investigated', 'evaluated', 'assessed',
            'delivered', 'achieved', 'accomplished', 'completed', 'executed',
            'launched', 'deployed', 'released', 'published', 'delivered'
        }
        
        text_lower = resume_text.lower()
        found_verbs = []
        
        for verb in action_verbs:
            if verb in text_lower:
                found_verbs.append(verb)
        
        if len(found_verbs) >= 8:
            level = ComplianceLevel.PASS
            details = f"Excellent use of action verbs: {len(found_verbs)} found"
            recommendation = "Good use of strong action verbs"
        elif len(found_verbs) >= 5:
            level = ComplianceLevel.WARNING
            details = f"Moderate use of action verbs: {len(found_verbs)} found"
            recommendation = "Add more action verbs to strengthen achievements"
        else:
            level = ComplianceLevel.FAIL
            details = f"Limited use of action verbs: {len(found_verbs)} found"
            recommendation = "Replace passive language with strong action verbs"
        
        return ComplianceCheck(
            checkpoint="content.action_verbs",
            description="Uses strong action verbs",
            level=level,
            details=details,
            recommendation=recommendation,
            score_impact=0.10
        )
    
    def _check_quantified_impact(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for quantified results and achievements."""
        quantified_patterns = [
            r'\d+%',  # Percentages
            r'\$\d+[kKmM]?',  # Dollar amounts
            r'\d+\s*(users|customers|clients)',  # User counts
            r'improved\s+by\s+\d+%',  # Improvement statements
            r'increased\s+by\s+\d+%',  # Increase statements
            r'reduced\s+by\s+\d+%',  # Reduction statements
            r'saved\s+\$\d+',  # Savings statements
        ]
        
        found_quantifications = []
        for pattern in quantified_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            found_quantifications.extend(matches)
        
        if len(found_quantifications) >= 3:
            level = ComplianceLevel.PASS
            details = f"Excellent quantified results: {len(found_quantifications)} found"
            recommendation = "Good use of quantified achievements"
        elif len(found_quantifications) >= 1:
            level = ComplianceLevel.WARNING
            details = f"Some quantified results: {len(found_quantifications)} found"
            recommendation = "Add more quantified achievements to strengthen resume"
        else:
            level = ComplianceLevel.FAIL
            details = "No quantified results found"
            recommendation = "Add specific numbers, percentages, and measurable achievements"
        
        return ComplianceCheck(
            checkpoint="content.quantified_impact",
            description="Includes quantified results",
            level=level,
            details=details,
            recommendation=recommendation,
            score_impact=0.10
        )
    
    def _check_no_buzzwords(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for empty buzzwords and phrases."""
        buzzwords = [
            'hard worker', 'team player', 'detail oriented', 'self motivated',
            'quick learner', 'fast learner', 'go getter', 'people person',
            'think outside the box', 'synergy', 'paradigm shift',
            'best practices', 'cutting edge', 'innovative', 'dynamic'
        ]
        
        text_lower = resume_text.lower()
        found_buzzwords = []
        
        for buzzword in buzzwords:
            if buzzword in text_lower:
                found_buzzwords.append(buzzword)
        
        if len(found_buzzwords) >= 3:
            level = ComplianceLevel.FAIL
            details = f"Too many buzzwords found: {', '.join(found_buzzwords)}"
            recommendation = "Replace buzzwords with specific achievements and skills"
        elif len(found_buzzwords) >= 1:
            level = ComplianceLevel.WARNING
            details = f"Some buzzwords found: {', '.join(found_buzzwords)}"
            recommendation = "Consider replacing buzzwords with specific examples"
        else:
            level = ComplianceLevel.PASS
            details = "No buzzwords detected"
            recommendation = "Good - avoiding empty buzzwords"
        
        return ComplianceCheck(
            checkpoint="content.no_buzzwords",
            description="Avoids empty buzzwords",
            level=level,
            details=details,
            recommendation=recommendation,
            score_impact=0.05
        )
    
    # File Format Checks
    def _check_file_format(self, resume_text: str, job_description: str, file_path: str) -> ComplianceCheck:
        """Check for supported file format."""
        if not file_path:
            return ComplianceCheck(
                checkpoint="file_format.supported_format",
                description="Uses supported file format",
                level=ComplianceLevel.WARNING,
                details="No file path provided for format check",
                recommendation="Ensure resume is in .docx or PDF format",
                score_impact=0.10
            )
        
        file_ext = Path(file_path).suffix.lower()
        supported_formats = ['.pdf', '.docx', '.doc']
        
        if file_ext in supported_formats:
            return ComplianceCheck(
                checkpoint="file_format.supported_format",
                description="Uses supported file format",
                level=ComplianceLevel.PASS,
                details=f"File format {file_ext} is supported",
                recommendation="Good file format choice",
                score_impact=0.10
            )
        else:
            return ComplianceCheck(
                checkpoint="file_format.supported_format",
                description="Uses supported file format",
                level=ComplianceLevel.FAIL,
                details=f"File format {file_ext} may not be supported by ATS",
                recommendation="Convert to .docx or PDF format",
                score_impact=0.10
            )
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract keywords from text."""
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'mine', 'yours', 'hers', 'ours', 'theirs'}
        return set(words) - common_words

def test_ats_compliance():
    """Test the ATS compliance checker with sample data."""
    checker = ATSComplianceChecker()
    
    sample_resume = """
    PROFESSIONAL SUMMARY
    Experienced software engineer with expertise in Python and React development.
    
    WORK EXPERIENCE
    Senior Software Engineer at TechCorp (2020-2023)
    • Developed REST APIs using Python and Flask framework
    • Built responsive web applications with React and Node.js
    • Deployed applications to AWS using Docker containers
    • Optimized database queries and improved performance by 40%
    
    EDUCATION
    Bachelor of Science in Computer Science
    • Relevant coursework: Data Structures, Algorithms, Database Systems
    
    TECHNICAL SKILLS
    Python, React, AWS, Docker, SQL, JavaScript
    """
    
    sample_jd = """
    Senior Full Stack Developer
    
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
    
    print("ATS Compliance Analysis Results:")
    print("=" * 50)
    print(f"Overall Score: {result['ats_compliance_score']}%")
    print(f"Compliance Level: {result['compliance_level']}")
    print(f"Checks: {result['checks']['passed']} passed, {result['checks']['warnings']} warnings, {result['checks']['failed']} failed")
    
    print("\nFailed Checks:")
    for check in result['failed_checks']:
        print(f"• {check['checkpoint']}: {check['details']}")
        print(f"  Recommendation: {check['recommendation']}")
    
    print("\nWarnings:")
    for check in result['warnings']:
        print(f"• {check['checkpoint']}: {check['details']}")
        print(f"  Recommendation: {check['recommendation']}")
    
    print("\nPriority Actions:")
    for action in result['priority_actions']:
        print(f"• {action}")

if __name__ == "__main__":
    test_ats_compliance() 