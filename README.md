# Resume Information Extractor

A web application that extracts key information from resumes in PDF format and highlights the extracted data.

**Created by:** Rudraksh Jhaveri  
**Contact:** +91 9054284761  
**Email:** [rudrakshjhaveri28@gmail.com](mailto:rudrakshjhaveri28@gmail.com)

## Demo Video

[Watch Demo](https://cap.so/s/m0mbdzx6peqsq4p)

## Features

- Upload PDF resumes
- Extract key information including:
  - Name
  - College/University
  - Projects
  - Achievements
  - Contact Information
- View extracted information in a clean interface
- Preview the uploaded PDF

## Prerequisites

- Python 3.10+
- pip (Python package manager)

## Installation

1. **Extract the zip file** to your desired location

2. **Navigate to the project directory** in your terminal:

   ```bash
   cd path/to/extracted/folder
   ```

3. **Set up a virtual environment**:

   ```bash
   # Windows
   python -m venv venv

   .\venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   
   source venv/bin/activate
   ```

4. **Install dependencies**:

   ```bash
   pip install --upgrade pip

   pip install -r requirements.txt
   ```

5. **Install NLTK data**:

   ```bash
   python -c "import nltk; nltk.download(['punkt', 'averaged_perceptron_tagger', 'maxent_ne_chunker', 'words'])"
   ```

6. **Install spaCy model**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Running the Application

1. Start the FastAPI server:

   ```bash
   uvicorn app.main:app --reload
   ```

2. Open your browser and navigate to:
   ```
   http://localhost:8000
   ```

## Running Tests

To run the test suite:

```bash
pytest
```

## Project Structure

```
resume-extractor/
│
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── models.py        # Data models
│   ├── services/        # Business logic
│   │   ├── __init__.py
│   │   ├── extractor.py # PDF text extraction
│   │   └── parser.py    # Information parsing logic
│
├── tests/               # Test files
│   ├── __init__.py
│   └── test_main.py
│
├── static/              # Static files (CSS, JS)
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
├── templates/           # HTML templates
│   └── index.html
│
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Assumptions

1. Resumes are in PDF format
2. The text in the PDF is selectable (not scanned images)
3. The resume follows a relatively standard format
4. Contact information is present in the resume

## Future Improvements

1. Add support for scanned PDFs using OCR
2. Improve information extraction accuracy with machine learning
3. Add more fields to extract (skills, work experience, etc.)
4. Add user authentication
5. Add database storage for processed resumes
6. Add support for multiple file formats (DOCX, TXT, etc.)
7. Add batch processing for multiple resumes
8. Add export functionality (JSON, CSV, etc.)
