import re
import spacy
from typing import Dict, List, Optional
import pdfplumber
import docx2txt
from pathlib import Path

class ResumeParser:
    """
    Parse resumes into structured sections as per the reference design.
    """
    # Expanded section header patterns (case-insensitive, flexible)
    SECTION_PATTERNS = {
        'summary': re.compile(r'^(summary|professional summary|profile|objective|about|introduction)\b', re.I),
        'experience': re.compile(r'^(experience|work experience|work history|employment|professional experience)\b', re.I),
        'projects': re.compile(r'^(projects|key projects|technical projects|portfolio)\b', re.I),
        'education': re.compile(r'^(education|academic|qualifications|degree|academic background)\b', re.I),
        'skills': re.compile(r'^(skills|technical skills|competencies|expertise)\b', re.I)
    }

    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None

    def extract_text_from_file(self, file_path: str) -> str:
        path = Path(file_path)
        if path.suffix.lower() == '.pdf':
            return self._extract_from_pdf(file_path)
        elif path.suffix.lower() in ['.docx', '.doc']:
            return self._extract_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")

    def _extract_from_pdf(self, file_path: str) -> str:
        try:
            with pdfplumber.open(file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {e}")

    def _extract_from_docx(self, file_path: str) -> str:
        try:
            return docx2txt.process(file_path)
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {e}")

    def parse_resume(self, text: str) -> Dict[str, any]:
        text = self._clean_text(text)
        sections = self._split_into_sections(text)
        parsed = {
            "summary": self._extract_section(sections, 'summary'),
            "experience": self._extract_bullets(sections, 'experience'),
            "projects": self._extract_bullets(sections, 'projects'),
            "education": self._extract_bullets(sections, 'education'),
            "skills": self._extract_skills(sections)
        }
        return parsed

    def _clean_text(self, text: str) -> str:
        # Normalize line endings and remove excessive whitespace
        text = text.replace('\r', '\n')
        text = re.sub(r'\n+', '\n', text)
        return text.strip()

    def _split_into_sections(self, text: str) -> Dict[str, List[str]]:
        """
        Split resume into sections based on flexible headers.
        Returns: {section_name: [lines]}
        """
        lines = text.split('\n')
        sections = {}
        current_section = None
        for line in lines:
            line_stripped = line.strip()
            found_section = None
            for section, pattern in self.SECTION_PATTERNS.items():
                if pattern.match(line_stripped):
                    found_section = section
                    break
            if found_section:
                current_section = found_section
                if current_section not in sections:
                    sections[current_section] = []
                continue
            if current_section:
                sections.setdefault(current_section, []).append(line_stripped)
        return sections

    def _extract_section(self, sections: Dict[str, List[str]], section: str) -> str:
        # Return joined text for summary or empty string
        return '\n'.join(sections.get(section, [])).strip()

    def _extract_bullets(self, sections: Dict[str, List[str]], section: str) -> List[str]:
        # Return non-empty lines as bullets
        return [line for line in sections.get(section, []) if line and len(line) > 3]

    def _extract_skills(self, sections: Dict[str, List[str]]) -> List[str]:
        # Try to split skills by comma, semicolon, or pipe
        skills_lines = sections.get('skills', [])
        if not skills_lines:
            return []
        skills_text = ' '.join(skills_lines)
        # Try common delimiters
        for delim in [',', ';', '|']:
            if delim in skills_text:
                return [s.strip() for s in skills_text.split(delim) if s.strip()]
        # Fallback: split by whitespace
        return [s.strip() for s in skills_text.split() if len(s.strip()) > 2]

# -------------------
# Quick Local Testing
# -------------------
def _test_resume_parser():
    parser = ResumeParser()
    samples = [
        """
        SUMMARY
        Experienced Python developer with React skills.
        
        EXPERIENCE
        Built internal APIs in Java.
        Worked on AWS projects using Docker.
        
        SKILLS
        Python, React, AWS, Docker
        """,
        """
        Professional Summary
        Backend developer with 5+ years of experience.
        
        Work Experience
        - Developed REST APIs in Node.js
        - Led migration to AWS cloud
        
        Projects
        • E-commerce platform (React, AWS)
        
        Education
        B.Tech in Computer Science
        
        Technical Skills
        Node.js | AWS | React | SQL
        """
    ]
    for i, sample in enumerate(samples):
        print(f"\n--- Sample {i+1} ---")
        result = parser.parse_resume(sample)
        for k, v in result.items():
            print(f"{k}: {v}")

if __name__ == "__main__":
    _test_resume_parser() 