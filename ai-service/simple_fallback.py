"""
Simple Fallback System for Resume Optimizer

Provides basic text rewriting and enhancement when all LLM APIs are unavailable.
"""

import re
from typing import List, Dict

class SimpleFallback:
    """Simple fallback system for text rewriting when LLM APIs fail"""
    
    def __init__(self):
        # Common skill keywords to inject
        self.skill_keywords = {
            'aws': ['AWS', 'Amazon Web Services', 'EC2', 'S3', 'Lambda', 'CloudFormation'],
            'docker': ['Docker', 'containerization', 'Kubernetes', 'microservices'],
            'python': ['Python', 'Django', 'Flask', 'FastAPI', 'pandas', 'numpy'],
            'java': ['Java', 'Spring Boot', 'Maven', 'Gradle', 'JUnit'],
            'javascript': ['JavaScript', 'Node.js', 'React', 'Vue.js', 'TypeScript'],
            'database': ['SQL', 'PostgreSQL', 'MySQL', 'MongoDB', 'Redis'],
            'devops': ['CI/CD', 'Jenkins', 'GitLab', 'GitHub Actions', 'Terraform'],
            'cloud': ['Azure', 'Google Cloud', 'AWS', 'Kubernetes', 'Docker'],
            'ml': ['Machine Learning', 'TensorFlow', 'PyTorch', 'scikit-learn', 'pandas']
        }
        
        # Action verbs for resume bullets
        self.action_verbs = [
            'Developed', 'Implemented', 'Designed', 'Built', 'Created', 'Optimized',
            'Deployed', 'Maintained', 'Enhanced', 'Streamlined', 'Automated',
            'Architected', 'Led', 'Managed', 'Coordinated', 'Collaborated'
        ]
        
        # Impact phrases
        self.impact_phrases = [
            'resulting in improved performance',
            'leading to increased efficiency',
            'achieving better scalability',
            'reducing costs by',
            'improving user experience',
            'enhancing system reliability'
        ]
    
    def rewrite_resume_bullet(self, bullet: str, target_skills: List[str] = None) -> str:
        """Rewrite a resume bullet to include target skills"""
        if not target_skills:
            return bullet
        
        # Extract current skills from bullet
        current_skills = self._extract_skills(bullet.lower())
        
        # Find missing skills to add
        missing_skills = []
        for skill in target_skills:
            skill_lower = skill.lower()
            if skill_lower not in current_skills and skill_lower not in bullet.lower():
                missing_skills.append(skill)
        
        if not missing_skills:
            return bullet
        
        # Enhance the bullet with missing skills
        enhanced_bullet = bullet
        
        # Add technical skills
        for skill in missing_skills[:2]:  # Limit to 2 skills to avoid overcrowding
            if skill.lower() in self.skill_keywords:
                keywords = self.skill_keywords[skill.lower()]
                for keyword in keywords:
                    if keyword.lower() not in enhanced_bullet.lower():
                        enhanced_bullet = self._inject_skill(enhanced_bullet, keyword)
                        break
        
        # Add impact if not present
        if not any(phrase in enhanced_bullet.lower() for phrase in self.impact_phrases):
            enhanced_bullet += f", {self.impact_phrases[0]}"
        
        return enhanced_bullet
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        skills = []
        for category, keywords in self.skill_keywords.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    skills.append(keyword.lower())
        return skills
    
    def _inject_skill(self, bullet: str, skill: str) -> str:
        """Inject a skill into a resume bullet"""
        # Find a good place to inject the skill
        if 'using' in bullet.lower():
            # Add after "using"
            parts = bullet.split('using')
            if len(parts) > 1:
                return f"{parts[0]}using {skill}, {parts[1]}"
        
        # Add at the end before any impact phrase
        if any(phrase in bullet.lower() for phrase in self.impact_phrases):
            for phrase in self.impact_phrases:
                if phrase in bullet:
                    return bullet.replace(phrase, f"with {skill} {phrase}")
        
        # Add at the end
        return f"{bullet} using {skill}"
    
    def improve_job_description(self, jd: str) -> str:
        """Improve a job description with more details"""
        improvements = []
        
        # Add common missing sections
        if 'requirements' not in jd.lower() and 'qualifications' not in jd.lower():
            improvements.append("Requirements:")
        
        if 'responsibilities' not in jd.lower() and 'duties' not in jd.lower():
            improvements.append("Responsibilities:")
        
        if 'benefits' not in jd.lower():
            improvements.append("Benefits:")
        
        if improvements:
            jd += "\n\n" + "\n".join(improvements)
        
        return jd
    
    def generate_summary(self, role: str, experience_years: int) -> str:
        """Generate a professional summary"""
        templates = [
            f"Experienced {role} with {experience_years} years of expertise in developing scalable solutions and driving technical excellence.",
            f"Results-driven {role} with {experience_years} years of experience delivering high-quality software solutions and leading development teams.",
            f"Skilled {role} with {experience_years} years of experience in full-stack development, system architecture, and agile methodologies."
        ]
        
        return templates[experience_years % len(templates)]

# Global instance
simple_fallback = SimpleFallback()

def rewrite_with_simple_fallback(prompt: str, target_skills: List[str] = None) -> str:
    """Rewrite text using simple fallback when LLM APIs fail"""
    if 'resume bullet' in prompt.lower() or 'rewrite' in prompt.lower():
        # Extract the bullet from the prompt
        bullet_match = re.search(r"'([^']+)'", prompt)
        if bullet_match:
            bullet = bullet_match.group(1)
            return simple_fallback.rewrite_resume_bullet(bullet, target_skills)
    
    elif 'job description' in prompt.lower() or 'improve' in prompt.lower():
        # Extract the JD from the prompt
        jd_match = re.search(r"'([^']+)'", prompt)
        if jd_match:
            jd = jd_match.group(1)
            return simple_fallback.improve_job_description(jd)
    
    elif 'summary' in prompt.lower() or 'professional' in prompt.lower():
        # Extract role and experience from prompt
        role_match = re.search(r'(\w+)\s+with\s+(\d+)\s+years', prompt)
        if role_match:
            role = role_match.group(1)
            years = int(role_match.group(2))
            return simple_fallback.generate_summary(role, years)
    
    # Default response
    return f"Enhanced: {prompt} (using simple fallback system)" 