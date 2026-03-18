import fitz  # PyMuPDF
import docx
from pptx import Presentation
import os

class DocumentParser:
    @staticmethod
    def parse_file(file_path):
        """Routes the file to the correct parser based on extension."""
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            return DocumentParser._parse_pdf(file_path)
        elif ext == '.docx':
            return DocumentParser._parse_docx(file_path)
        elif ext == '.pptx':
            return DocumentParser._parse_pptx(file_path)
        else:
            return f"Unsupported file type: {ext}"

    @staticmethod
    def _parse_pdf(file_path):
        text = ""
        try:
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text("text") + "\n"
        except Exception as e:
            text = f"Error reading PDF: {str(e)}"
        return text.strip()

    @staticmethod
    def _parse_docx(file_path):
        text = ""
        try:
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        except Exception as e:
            text = f"Error reading DOCX: {str(e)}"
        return text.strip()

    @staticmethod
    def _parse_pptx(file_path):
        text = ""
        try:
            prs = Presentation(file_path)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
        except Exception as e:
            text = f"Error reading PPTX: {str(e)}"
        return text.strip()
