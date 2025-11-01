import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import ResumeData
from app.services.parser import ResumeParser

client = TestClient(app)

def test_home_page():
    """Test that the home page loads successfully."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Resume Information Extractor" in response.text

def test_upload_invalid_file_type():
    """Test uploading a non-PDF file."""
    response = client.post(
        "/api/upload/",
        files={"file": ("test.txt", b"This is a test text file", "text/plain")}
    )
    assert response.status_code == 400
    assert "Only PDF files are allowed" in response.json()["detail"]

def test_parser_name_extraction():
    """Test name extraction from resume text."""
    parser = ResumeParser()
    test_text = """
    John Doe
    johndoe@example.com | (123) 456-7890
    
    EDUCATION
    University of Example, BS in Computer Science
    
    EXPERIENCE
    Software Engineer at Example Inc.
    """
    result = parser.extract_field(test_text, 'name')
    assert "John Doe" in result

def test_parser_college_extraction():
    """Test college extraction from resume text."""
    parser = ResumeParser()
    test_text = """
    EDUCATION
    University of Example, BS in Computer Science
    Graduated: May 2020
    """
    result = parser.extract_field(test_text, 'college')
    assert "University of Example" in result[0]

@pytest.mark.asyncio
async def test_upload_pdf():
    """Test uploading a PDF file."""