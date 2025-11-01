import re
from typing import Dict, List, Optional, Any
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.chunk import ne_chunk
from nltk import pos_tag

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)
nltk.download('words', quiet=True)

class ResumeParser:
    def __init__(self):
        self.patterns = {
            'name': [
                r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',  # Matches title case names
            ],
            'college': [
                r'(?i)(?:education|university|college|institute)[^\n]*(?:\n\s*[A-Z][^\n]*(?:\n(?!\s*[A-Z][^:a-z]+:)[^\n]*)*)',
                r'(?i)(?:b\.?tech|b\.?e\.?|b\.?s\.?|m\.?s\.?|m\.?tech|ph\.?d\.?)\b[^\n]*(?:\n[^\n]*(?:university|college|institute|school)[^\n]*)',
            ],
            'contact': [
                r'(?<!pe\s)(\+?[\d\s-]{7,})',  
                r'(?:^|\s|[:\-])([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b'  # Email
            ],
            'projects': [   
                r'(?i)(?:projects?|project experience)[^\n]*(?:\n\s*[-•*]\s*([^\n]+(?:\n(?!\s*[-•*]\s*|\s*[A-Z][^:a-z]+:)[^\n]*)*))',
                r'(?i)(?:projects?|project experience)[^\n]*(?:\n\s*\d+\.\s*([^\n]+(?:\n(?!\s*\d+\.\s*|\s*[A-Z][^:a-z]+:)[^\n]*)*))',
                r'(?i)(?:project|project name)[\s:]*([^\n]+?)(?:\s*\n\s*(?:tech(?:nology)?(?: stack)?[\s:]*)?([^\n]+))?(?:\n\s*(?:description|details)[\s:]*([^\n]+(?:\n(?!\s*[A-Z][^:a-z]+:)[^\n]*)*))?',
                r'(?i)project[^\n]*\n[-_=~*]{3,}\n([^\n]+(?:\n(?!\s*[A-Z][^:a-z]+:)[^\n]*)*)'
            ],
            'achievements': [
                r'(?i)(?:achievements?|awards?|honors?)[^\n]*(?:\n\s*[-•*]\s*([^\n]+(?:\n(?!\s*[-•*]\s*|\s*[A-Z][^:a-z]+:)[^\n]*)*))',
                r'(?i)(?:awards?|honors?|recognitions?)[^\n]*(?:\n\s*\d+\.\s*([^\n]+(?:\n(?!\s*\d+\.\s*|\s*[A-Z][^:a-z]+:)[^\n]*)*))',
                r'(?i)(?:award|achievement|honor|recognition)[\s:]+([^\n]+(?:\n(?!\s*[A-Z][^:a-z]+:)[^\n]*)*)'
            ]
        }

    def extract_field(self, text: str, field: str) -> List[str]:
        """Extract a specific field from the resume text."""
        results = []
        text = text.replace('\r\n', '\n').replace('\r', '\n')  
        
        for pattern in self.patterns.get(field, []):
            try:
                matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
                if matches:
                    if isinstance(matches[0], (tuple, list)):
                        matches = [m for group in matches for m in group if m and m.strip()]
                    
                    for match in matches:
                        if not match or not match.strip():
                            continue
                            
                        match = match.strip()
                        match = re.sub(r'^[\s:•*\-]+|[\s:•*\-]+$', '', match)  
                        match = re.sub(r'\s+', ' ', match)  
                        
                        if (any(term in match.lower() for term in ['objective', 'summary', 'skills', 'reference']) or 
                            len(match) < 10):
                            continue
                        
                        if field == 'projects':
                            match = re.sub(
                                r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d{4}\s*[\-–]\s*'
                                r'(?:present|current|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d{4})?',
                                '', match, flags=re.IGNORECASE)
                            match = re.sub(r'\b\d{1,2}/\d{4}\s*[\-–]\s*(?:\d{1,2}/\d{4}|present|current)?', '', match)
                            match = re.sub(
                                r'\b(?:at|in|from)\s+[A-Z][a-zA-Z\s,]+(?:university|college|institute|school|company|inc\.?|ltd\.?)\b',
                                '', match, flags=re.IGNORECASE)
                        
                        if len(match.strip()) >= 10:
                            results.append(match.strip())
                            
            except re.error as e:
                print(f"Regex error with pattern: {pattern}")
                print(f"Error: {str(e)}")
                continue
        
        seen = set()
        unique_results = []
        for item in results:
            if item.lower() not in seen:
                seen.add(item.lower())
                unique_results.append(item)
                
        return unique_results[:10]  

    def extract_name(self, text: str) -> str:
        """Extract name using NLTK's named entity recognition."""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        for line in lines[:5]:  
            words = word_tokenize(line)
            if len(words) >= 2:  
                tagged = pos_tag(words)
                named_entities = ne_chunk(tagged)
                for chunk in named_entities:
                    if hasattr(chunk, 'label') and chunk.label() == 'PERSON':
                        return ' '.join(c[0] for c in chunk)
        return ""

    def parse_resume(self, text: str) -> Dict[str, Any]:
        """Parse resume text and return structured data."""
        try:
            text = '\n'.join(line.strip() for line in text.split('\n') if line.strip())
            
            name = self.extract_name(text)
            
            college = self.extract_field(text, 'college')
            contact = self.extract_field(text, 'contact')
            projects = self.extract_field(text, 'projects')
            achievements = self.extract_field(text, 'achievements')
            
            if not name and len(text.split('\n')) > 0:
                first_line = text.split('\n')[0].strip()
                if 2 <= len(first_line.split()) <= 4 and first_line.istitle():
                    name = first_line
            
            if not name:
                for line in text.split('\n')[:5]:
                    line = line.strip()
                    if 2 <= len(line.split()) <= 4 and line.istitle():
                        name = line
                        break
            
            college_name = ""
            if college:
                college_name = college[0]
                college_name = re.sub(
                    r'\b(?:B\.?Tech|B\.?E|B\.?S|M\.?S|M\.?Tech|Ph\.?D|20\d{2}|19\d{2})\b',
                    '', college_name, flags=re.IGNORECASE)
                college_name = re.sub(r'[^\w\s-]', ' ', college_name)  # Remove special chars
                college_name = ' '.join(college_name.split())  # Normalize whitespace
            
            projects = [p for p in projects if len(p) > 10]  # Remove very short project descriptions
            achievements = [a for a in achievements if len(a) > 10]  # Remove very short achievements
            
            if not projects:
                project_section = re.search(
                    r'(?i)(?:projects?|project experience)[^\n]*\n([\s\S]*?)(?=\n\s*(?:[A-Z][^:a-z]+:)|$)',
                    text, re.IGNORECASE)
                if project_section:
                    section_text = project_section.group(1)
                    project_items = re.split(r'\n\s*[•*]\s*|\n\s*\d+\.\s*', section_text)
                    projects.extend([p.strip() for p in project_items if len(p.strip()) > 10])
            
            if not projects:
                potential_projects = re.findall(r'\n\s*([A-Z][^\n]{10,}?)\s*\n(?:[^\n]{10,}?\s*\n)*', text)
                projects.extend([p.strip() for p in potential_projects if len(p.strip()) > 10])
            
            seen = set()
            unique_projects = []
            for p in projects:
                if p.lower() not in seen:
                    seen.add(p.lower())
                    unique_projects.append(p)
            projects = unique_projects[:10]  
            
            result = {
                'name': name or 'Not found',
                'college': college_name or (college[0] if college else 'Not found'),
                'contact': ', '.join(contact[:3]) if contact else 'Not found',
                'projects': projects[:10],  
                'achievements': achievements[:10]   
            }
            
            return result
            
        except Exception as e:
            print(f"Error parsing resume: {str(e)}")
            return {
                'name': 'Not found',
                'college': 'Not found',
                'contact': 'Not found',
                'projects': [],
                'achievements': []
            }
        achievements = [a for a in achievements if len(a) > 10]  # Remove very short achievements
        
        return {
            "name": name or "",
            "college": college_name,
            "contact": ', '.join(contact) if contact else "",
            "projects": projects[:5],  # Return max 5 projects
            "achievements": achievements[:5]  # Return max 5 achievements
        }
