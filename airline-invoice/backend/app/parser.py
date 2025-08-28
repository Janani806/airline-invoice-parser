# app/parser.py
from pathlib import Path
from PyPDF2 import PdfReader
import re

def parse_pdf(pdf_path: Path):
    reader = PdfReader(str(pdf_path))
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    # Default values
    invoice_no = "N/A"
    date = "N/A"
