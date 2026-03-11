"""
Phase 1 — Ingestion Tests
Verifies text extraction from PDF, DOCX, and TXT.
"""
import pytest
from pathlib import Path
from backend.ingestion.extractor import DocumentExtractor, ExtractionError
from backend.config import settings

# Sample text for testing
TEST_TEXT = "ChronoGraph AI: Knowledge Graph Intelligence Platform."

@pytest.fixture
def sample_txt(tmp_path):
    p = tmp_path / "test.txt"
    p.write_text(TEST_TEXT, encoding="utf-8")
    return p

@pytest.fixture
def sample_docx(tmp_path):
    import docx
    p = tmp_path / "test.docx"
    doc = docx.Document()
    doc.add_paragraph(TEST_TEXT)
    doc.save(p)
    return p

@pytest.fixture
def sample_pdf(tmp_path):
    from reportlab.pdfgen import canvas
    p = tmp_path / "test.pdf"
    c = canvas.Canvas(str(p))
    c.drawString(100, 750, TEST_TEXT)
    c.save()
    return p

class TestDocumentExtractor:
    """Test suite for DocumentExtractor."""

    def test_extract_txt(self, sample_txt):
        text = DocumentExtractor.extract_text(sample_txt)
        assert TEST_TEXT in text

    def test_extract_docx(self, sample_docx):
        text = DocumentExtractor.extract_text(sample_docx)
        assert TEST_TEXT in text

    def test_extract_pdf(self, sample_pdf):
        # We need reportlab to create a test pdf, let's check if it's installed
        # If not, we might need to skip or mock
        try:
            text = DocumentExtractor.extract_text(sample_pdf)
            assert TEST_TEXT in text
        except ImportError:
            pytest.skip("reportlab not installed, skipping PDF generation test")

    def test_unsupported_extension(self, tmp_path):
        p = tmp_path / "test.exe"
        p.write_text("binary data")
        with pytest.raises(ExtractionError, match="Unsupported file extension"):
            DocumentExtractor.extract_text(p)

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            DocumentExtractor.extract_text("non_existent_file.txt")

    def test_empty_txt(self, tmp_path):
        p = tmp_path / "empty.txt"
        p.write_text("")
        text = DocumentExtractor.extract_text(p)
        assert text == ""
