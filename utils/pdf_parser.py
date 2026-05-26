import re
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class PDFParser:
    def extract_text(self, filepath, ext):
        try:
            if ext == 'pdf':
                return self._pdf(filepath)
            elif ext == 'docx':
                return self._docx(filepath)
            else:
                return self._text(filepath)
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            return ""

    def _pdf(self, path):
        try:
            from pdfminer.high_level import extract_text
            text = extract_text(path)
            return text.strip()
        except:
            try:
                import PyPDF2
                with open(path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    return '\n'.join(page.extract_text() or '' for page in reader.pages)
            except Exception as e:
                logger.warning(f"PDF fallback failed: {e}")
                return ""

    def _docx(self, path):
        try:
            from docx import Document
            doc = Document(path)
            return '\n'.join(p.text for p in doc.paragraphs)
        except Exception as e:
            logger.warning(f"DOCX failed: {e}")
            return ""

    def _text(self, path):
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except:
            return ""

    def extract_contact(self, text):
        if not text:
            return {'name': '', 'email': '', 'phone': ''}
        
        info = {'name': '', 'email': '', 'phone': ''}
        
        # Email
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        if emails:
            info['email'] = emails[0]
        
        # Phone
        phones = re.findall(r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}', text)
        if phones:
            info['phone'] = ''.join(phones[0]).strip()
        
        # Name (first few words)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if lines:
            first_line = lines[0]
            words = first_line.split()[:4]
            if len(words) >= 2:
                info['name'] = ' '.join(words)
        
        return info