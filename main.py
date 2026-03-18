import os
from dotenv import load_dotenv
from core.drive_scanner import DriveScanner
from core.parser import DocumentParser
from core.llm_extractor import LLMExtractor
from core.writer import OutputWriter
import time

def main():
    load_dotenv()
    folder_id = os.getenv("GOOGLE_DRIVE_FOLDER_ID")
    if not folder_id:
        print("Missing GOOGLE_DRIVE_FOLDER_ID in environment.")
        return

    print("--- 1. Scanning Google Drive ---")
    scanner = DriveScanner(folder_id)
    try:
        downloaded_docs = scanner.scan_and_download()
    except Exception as e:
        print(f"Failed to scan and download: {e}")
        return

    if not downloaded_docs:
        print("\nNo matching documents found in the targeted Drive folders.")
        return

    print(f"\nDownloaded {len(downloaded_docs)} relevant documents. Proceeding to parsing...\n")
    
    extractor = LLMExtractor()
    results = []
    
    print("--- 2. Parsing and Extracting ---")
    for doc in downloaded_docs:
        print(f"Processing ({doc['category']}) {doc['filename']}")
        # 1. Parse text natively
        raw_text = DocumentParser.parse_file(doc['local_path'])
        
        # 2. Extract structured fields via Gemini
        if not raw_text or "Error" in raw_text[:20]:
            print(f" -> Skipping due to parsing error.")
            continue
            
        print(" -> Querying Gemini...")
        info = extractor.extract_information(raw_text)
        print(f" -> Extracted Client: {info.get('client_name')}")
        
        doc['info'] = info
        results.append(doc)

        time.sleep(3) # rudimentary rate limiting since flash-lite is fast but free tier has quotas

    print("\n--- 2.5 Secondary Client Aggregation ---")
    grouped_docs = {}
    for r in results:
        c_name = r['client_name']
        if c_name not in grouped_docs:
            grouped_docs[c_name] = []
        grouped_docs[c_name].append(r)

    client_results = []
    for c_name, docs in grouped_docs.items():
        print(f"Aggregating {len(docs)} documents for Client: {c_name}")
        agg_info = extractor.aggregate_client_info(c_name, docs)
        links = [d.get('web_view_link') for d in docs if d.get('web_view_link')]
        
        client_results.append({
            'client_name': c_name,
            'info': agg_info,
            'links': links
        })
        time.sleep(3)

    print("\n--- 3. Writing Output ---")
    OutputWriter.write_excel(results, client_results)
    
if __name__ == "__main__":
    main()
