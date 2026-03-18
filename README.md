# Gemini Document Extraction PoC 🚀

An automated Python pipeline to extract structured insights from documents stored in Google Drive using Gemini 3.1 Flash-Lite.

## Features
- **Direct Drive Integration**: Scans folders for consulting deliverables (PDF, DOCX, PPTX).
- **AI-Powered Extraction**: Uses Gemini to pull Project Goals, Budgets, and Timelines.
- **Client Aggregation**: Synthesizes a high-level summary across multiple documents per client.
- **Excel Export**: Generates a professional multi-sheet `.xlsx` report with clickable Drive links.

## Setup

1. **Credentials**:
   - Place your Google Service Account `credentials.json` in the root.
   - Create a `.env` file with:
     ```env
     GEMINI_API_KEY=your_key_here
     GOOGLE_DRIVE_FOLDER_ID=your_folder_id_here
     ```

2. **Install Dependencies**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or .\venv\Scripts\Activate
   pip install -r requirements.txt
   ```

3. **Run**:
   ```bash
   python main.py
   ```

## Tech Stack
- **Language**: Python 3.10+
- **LLM**: Google Gemini 3.1 Flash-Lite
- **APIs**: Google Drive API v3
- **Libraries**: Pandas, Pydantic, PyMuPDF, python-docx, python-pptx
