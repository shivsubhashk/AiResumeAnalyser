import openai
import os
from typing import Dict, List, Optional
from resume_parser import ResumeParser
from llm_fallback import rewrite_with_fallback

class SectionRewriter:
    """
    Section-wise resume rewriter and enricher as per the reference design.
    """
    
    def __init__(self):
        self.resume_parser = ResumeParser()
    
    def rewrite_resume_sections(self, resume_text: str, job_description: str) -> Dict[str, any]:
        """
        Rewrite and enrich resume sections with relevant JD content.
        
        Args:
            resume_text: Raw resume text
            job_description: Job description text
            
        Returns:
            Dictionary with rewritten sections
        """
        # Parse resume into sections
        parsed_resume = self.resume_parser.parse_resume(resume_text)
        
        # Extract skills from job description
        jd_skills = self._extract_jd_skills(job_description)
        
        # Rewrite each section
        rewritten = {
            "summary": self._rewrite_summary(parsed_resume.get("summary", ""), job_description, jd_skills),
            "experience": self._rewrite_experience(parsed_resume.get("experience", []), job_description, jd_skills),
            "projects": self._rewrite_projects(parsed_resume.get("projects", []), job_description, jd_skills),
            "education": self._rewrite_education(parsed_resume.get("education", []), job_description, jd_skills),
            "skills": self._rewrite_skills(parsed_resume.get("skills", []), jd_skills)
        }
        
        return rewritten
    
    def _extract_jd_skills(self, job_description: str) -> List[str]:
        """Extract skills from job description."""
        # This is a simplified version - in practice, you'd use the same skill extraction
        # logic from the similarity module
        skills = []
        # Common technical skills to look for
        technical_terms = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask',
            'spring', 'laravel', 'rails', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
            'mysql', 'postgresql', 'mongodb', 'redis', 'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'git', 'jenkins', 'jira', 'agile', 'scrum', 'devops', 'machine learning', 'data science',
            'ai', 'artificial intelligence', 'cybersecurity', 'blockchain', 'api', 'rest', 'graphql'
        ]
        
        jd_lower = job_description.lower()
        for skill in technical_terms:
            if skill in jd_lower:
                skills.append(skill)
        
        return skills
    
    def _rewrite_summary(self, summary: str, job_description: str, jd_skills: List[str]) -> str:
        """Rewrite summary to align with job description."""
        if not summary:
            return ""
        
        # Shorter, more focused prompt for faster processing
        prompt = f"""Rewrite this summary to match the job:

Summary: {summary}
JD: {job_description[:200]}
Skills: {', '.join(jd_skills[:5])}  # Limit skills for speed

Rewritten:"""
        
        try:
            return rewrite_with_fallback(prompt, max_tokens=100, temperature=0.5)
        except Exception as e:
            print(f"Error rewriting summary: {e}")
            return summary
    
    def _rewrite_experience(self, experience_bullets: List[str], job_description: str, jd_skills: List[str]) -> List[str]:
        """Rewrite experience bullets to emphasize relevant skills and outcomes."""
        if not experience_bullets:
            return []
        
        rewritten_bullets = []
        
        for bullet in experience_bullets:
            # Shorter, more focused prompt for faster processing
            prompt = f"""Rewrite this bullet to include relevant skills:

Bullet: {bullet}
JD: {job_description[:200]}
Skills: {', '.join(jd_skills[:5])}

Rewritten:"""
            
            try:
                rewritten_text = rewrite_with_fallback(prompt, max_tokens=80, temperature=0.5)
                rewritten_bullets.append(rewritten_text)
            except Exception as e:
                print(f"Error rewriting experience bullet: {e}")
                rewritten_bullets.append(bullet)
        
        return rewritten_bullets
    
    def _rewrite_projects(self, project_bullets: List[str], job_description: str, jd_skills: List[str]) -> List[str]:
        """Rewrite project descriptions to highlight relevant technologies and deployment."""
        if not project_bullets:
            return []
        
        rewritten_projects = []
        
        for project in project_bullets:
            prompt = f"""
            Update this project description to highlight deployment, cloud relevance, and technical details.
            Add relevant technologies and tools from the job description if applicable.
            
            Original Project: {project}
            
            Job Description: {job_description}
            
            Key Skills from Job: {', '.join(jd_skills)}
            
            Instructions:
            - Add deployment details (Docker, AWS, etc.) if relevant
            - Mention performance metrics or scale if applicable
            - Highlight relevant technologies from the job description
            - Emphasize architecture and technical complexity
            - Add cloud or infrastructure details if relevant
            
            Updated Project Description:
            """
            
            try:
                rewritten_text = rewrite_with_fallback(prompt, max_tokens=120, temperature=0.7)
                rewritten_projects.append(rewritten_text)
            except Exception as e:
                print(f"Error rewriting project: {e}")
                rewritten_projects.append(project)
        
        return rewritten_projects
    
    def _rewrite_education(self, education_items: List[str], job_description: str, jd_skills: List[str]) -> List[str]:
        """Enhance education section with relevant courses and certifications."""
        if not education_items:
            return []
        
        # For education, we'll add relevant courses/certifications rather than rewriting
        enhanced_education = education_items.copy()
        
        # Check if we should add relevant certifications
        relevant_certs = []
        if any(skill in job_description.lower() for skill in ['aws', 'azure', 'gcp', 'cloud']):
            relevant_certs.extend(['AWS Certified Solutions Architect', 'Azure Developer Associate'])
        
        if any(skill in job_description.lower() for skill in ['docker', 'kubernetes', 'devops']):
            relevant_certs.extend(['Docker Certified Associate', 'Kubernetes Administrator'])
        
        if any(skill in job_description.lower() for skill in ['python', 'machine learning', 'ai']):
            relevant_certs.extend(['Google TensorFlow Developer', 'AWS Machine Learning Specialty'])
        
        # Add relevant certifications if not already present
        for cert in relevant_certs:
            if not any(cert.lower() in edu.lower() for edu in enhanced_education):
                enhanced_education.append(f"• {cert} (Recommended)")
        
        return enhanced_education
    
    def _rewrite_skills(self, resume_skills: List[str], jd_skills: List[str]) -> List[str]:
        """Filter and enhance skills list based on job requirements."""
        # Remove non-relevant skills (simplified approach)
        relevant_skills = []
        
        # Keep skills that are in the job description or are clearly technical
        technical_terms = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask',
            'spring', 'laravel', 'rails', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
            'mysql', 'postgresql', 'mongodb', 'redis', 'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'git', 'jenkins', 'jira', 'agile', 'scrum', 'devops', 'machine learning', 'data science',
            'ai', 'artificial intelligence', 'cybersecurity', 'blockchain', 'api', 'rest', 'graphql',
            'html', 'css', 'sql', 'nosql', 'linux', 'unix', 'bash', 'shell', 'terraform', 'ansible'
        ]
        
        for skill in resume_skills:
            skill_lower = skill.lower()
            if skill_lower in jd_skills or skill_lower in technical_terms:
                relevant_skills.append(skill)
        
        # Add missing skills from job description
        for skill in jd_skills:
            if skill not in [s.lower() for s in relevant_skills]:
                relevant_skills.append(skill.title())
        
        return relevant_skills
    
    def generate_optimized_resume(self, resume_text: str, job_description: str) -> Dict[str, any]:
        """
        Generate a complete optimized resume.
        
        Returns:
            {
                "summary": str,
                "experience": List[str],
                "projects": List[str],
                "education": List[str],
                "skills": List[str],
                "missing_skills": List[str],
                "match_score": float
            }
        """
        # Rewrite all sections
        rewritten = self.rewrite_resume_sections(resume_text, job_description)
        
        # Calculate missing skills
        jd_skills = self._extract_jd_skills(job_description)
        resume_skills_lower = [skill.lower() for skill in rewritten["skills"]]
        missing_skills = [skill for skill in jd_skills if skill not in resume_skills_lower]
        
        # Calculate match score (simplified)
        if jd_skills:
            match_score = len(set(resume_skills_lower) & set(jd_skills)) / len(jd_skills) * 100
        else:
            match_score = 0
        
        return {
            **rewritten,
            "missing_skills": missing_skills,
            "match_score": round(match_score, 2)
        }
    
    def rewrite_bullets(self, resume_text: str, job_description: str) -> List[str]:
        """
        Rewrite resume bullets to include missing skills and strengthen the profile.
        
        Args:
            resume_text (str): Original resume text
            job_description (str): Job description text
            
        Returns:
            List[str]: List of rewritten bullets
        """
        try:
            # Split resume into bullets
            bullets = [b.strip() for b in resume_text.split('\n') if b.strip()]
            
            # Build prompt
            prompt = (
                "You are an expert resume writer and career coach. "
                "Given the following resume bullets and a job description, rewrite each bullet to:\n"
                "- Incorporate any missing relevant skills from the job description\n"
                "- Make the candidate's profile stronger and more tailored for the job\n"
                "- Use clear, impactful language\n\n"
                f"Job Description:\n{job_description}\n\n"
                "Resume Bullets:\n" +
                "\n".join(f"{i+1}. {b}" for i, b in enumerate(bullets)) +
                "\n\nRewritten Bullets:\n"
            )
            
            # Call LLM with fallback
            rewritten_text = rewrite_with_fallback(prompt, max_tokens=800, temperature=0.7)
            
            # Parse rewritten bullets (assume numbered list)
            rewritten_bullets = []
            for line in rewritten_text.split('\n'):
                if line.strip() and (line.strip()[0].isdigit() or line.strip().startswith('-')):
                    # Remove number or dash
                    bullet = line.split('.', 1)[-1].strip() if '.' in line else line.lstrip('-').strip()
                    rewritten_bullets.append(bullet)
            
            # Fallback: if parsing fails, return the whole text as one bullet
            if not rewritten_bullets:
                rewritten_bullets = [rewritten_text.strip()]
            
            return rewritten_bullets
            
        except Exception as e:
            print(f"Error rewriting bullets: {e}")
            # Return original bullets if rewriting fails
            return [b.strip() for b in resume_text.split('\n') if b.strip()] 