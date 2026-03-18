import os
import io
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from dotenv import load_dotenv

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
CREDENTIALS_FILE = 'credentials.json'

class DriveScanner:
    def __init__(self, folder_id):
        self.folder_id = folder_id
        if not os.path.exists(CREDENTIALS_FILE):
            raise FileNotFoundError(f"{CREDENTIALS_FILE} not found. Please ensure it is in the root directory.")
        
        self.creds = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE, scopes=SCOPES
        )
        self.service = build('drive', 'v3', credentials=self.creds)
        
        # Keywords indicating folders that likely contain relevant document types
        self.target_keywords = ['offre', 'livrable', 'documents de travail', 'organisation', 'risques', 'responsabilités']
        
        self.cache_dir = os.path.join(os.getcwd(), 'cache')
        os.makedirs(self.cache_dir, exist_ok=True)

    def scan_and_download(self):
        """Starts scanning from the root shared folder and returns a list of downloaded items."""
        print(f"Scanning Drive Folder ID: {self.folder_id}")
        files = self._list_folder(self.folder_id)
        
        downloaded_items = []
        for f in files:
            if f['mimeType'] == 'application/vnd.google-apps.folder':
                # Usually level 1 folders are Client names
                print(f"Found Client Folder: {f['name']}")
                found_files = self._traverse_and_download(f['id'], f['name'])
                downloaded_items.extend(found_files)
                
        return downloaded_items

    def _traverse_and_download(self, parent_id, path):
        """Recursively traverses folders and downloads expected formats from matching folder names."""
        downloaded = []
        files = self._list_folder(parent_id)
        
        for f in files:
            if f['mimeType'] == 'application/vnd.google-apps.folder':
                downloaded.extend(self._traverse_and_download(f['id'], f"{path}/{f['name']}"))
            else:
                # Is this file in a target folder?
                folder_name = path.split('/')[-1].lower()
                is_target = any(kw in folder_name for kw in self.target_keywords)
                
                if is_target:
                    ext = os.path.splitext(f['name'])[1].lower()
                    if ext in ['.pdf', '.docx', '.pptx']:
                        print(f"--> Found relevant document: {path}/{f['name']}")
                        local_path = self._download_file(f['id'], f['name'])
                        
                        client_name = path.split('/')[0] # Assuming root child is client
                        category = path.split('/')[-1]
                        
                        downloaded.append({
                            'local_path': local_path,
                            'google_path': f"{path}/{f['name']}",
                            'client_name': client_name,
                            'category': category,
                            'filename': f['name'],
                            'web_view_link': f.get('webViewLink', '')
                        })
        return downloaded

    def _list_folder(self, folder_id):
        results = []
        page_token = None
        while True:
            response = self.service.files().list(
                q=f"'{folder_id}' in parents and trashed=false",
                spaces='drive',
                fields='nextPageToken, files(id, name, mimeType, webViewLink)',
                pageToken=page_token
            ).execute()
            results.extend(response.get('files', []))
            page_token = response.get('nextPageToken', None)
            if page_token is None:
                break
        return results

    def _download_file(self, file_id, file_name):
        request = self.service.files().get_media(fileId=file_id)
        
        name, ext = os.path.splitext(file_name)
        safe_name = f"{name}_{file_id}{ext}"
        local_path = os.path.join(self.cache_dir, safe_name)
        
        if os.path.exists(local_path):
            return local_path # Skip re-downloading
            
        fh = io.FileIO(local_path, 'wb')
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        return local_path
