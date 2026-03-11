"""
ChronoGraph AI — Document Ingestion
Extracts text from various file formats (PDF, DOCX, TXT).
"""
import os
import pdfplumber
import docx
from pathlib import Path
from typing import Dict, Any, Optional, Union
from backend.config import settings


class ExtractionError(Exception):
    """Raised when text extraction fails."""
    pass


class DocumentExtractor:
    """Handles text extraction from supported file formats."""

    @staticmethod
    def extract_text(file_path: Union[str, Path]) -> str:
        """
        Main entry point for extraction. Determines file type and extracts content.
        
        Args:
            file_path: Path to the document.
            
        Returns:
            Raw extracted text.
            
        Raises:
            ExtractionError: If file type is unsupported or extraction fails.
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
        ext = file_path.suffix.lower()
        
        if ext not in settings.allowed_extensions:
            raise ExtractionError(
                f"Unsupported file extension '{ext}'. Allowed: {settings.allowed_extensions}"
            )
            
        try:
            if ext == ".pdf":
                return DocumentExtractor._extract_pdf(file_path)
            elif ext == ".docx":
                return DocumentExtractor._extract_docx(file_path)
            elif ext == ".txt":
                return DocumentExtractor._extract_txt(file_path)
            else:
                # Should not happen due to extension check above
                raise ExtractionError(f"Logic error: extension {ext} not handled.")
        except Exception as e:
            raise ExtractionError(f"Failed to extract text from {file_path.name}: {str(e)}")

    @staticmethod
    def _extract_pdf(path: Path) -> str:
        """Extracts text from PDF using pdfplumber."""
        text_content = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
        
        if not text_content:
            return ""
        return "\n\n".join(text_content)

    @staticmethod
    def _extract_docx(path: Path) -> str:
        """Extracts text from DOCX using python-docx."""
        doc = docx.Document(path)
        return "\n".join([para.text for para in doc.paragraphs if para.text])

    @staticmethod
    def _extract_txt(path: Path) -> str:
        """Extracts text from plain text file."""
        return path.read_text(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    # Quick CLI test mode
    import sys
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        try:
            print(f"--- Extracting: {test_file} ---")
            text = DocumentExtractor.extract_text(test_file)
            print(f"Length: {len(text)} characters")
            print("Preview (100 chars):")
            print(text[:100] + "...")
        except Exception as err:
            print(f"Error: {err}")
