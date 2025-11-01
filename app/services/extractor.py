import PyPDF2
from typing import Tuple, Optional, Dict, Any
import io
import logging
from pdfminer.high_level import extract_text as pdfminer_extract

logger = logging.getLogger(__name__)

class PDFExtractor:
    @staticmethod
    def extract_text_with_pypdf2(file_content: bytes) -> str:
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            logger.warning(f"PyPDF2 extraction failed: {str(e)}")
            return ""

    @staticmethod
    def extract_text_with_pdfminer(file_content: bytes) -> str:
        try:
            return pdfminer_extract(io.BytesIO(file_content)).strip()
        except Exception as e:
            logger.warning(f"PDFMiner extraction failed: {str(e)}")
            return ""

    @classmethod
    def process_pdf(cls, file_content: bytes) -> str:
        if not file_content:
            raise ValueError("No file content provided")
            
        text = cls.extract_text_with_pypdf2(file_content)
        
        if not text.strip():
            text = cls.extract_text_with_pdfminer(file_content)
            
        if not text.strip():
            raise ValueError("Failed to extract text from PDF using any method")
            
        return text
