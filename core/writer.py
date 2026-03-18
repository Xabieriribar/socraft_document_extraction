import pandas as pd
import os

class OutputWriter:
    @staticmethod
    def write_excel(doc_data: list[dict], client_data: list[dict], output_path: str = "output.xlsx"):
        if not doc_data:
            print("No data to write.")
            return

        # Flatten the document dictionary
        flat_doc_data = []
        for d in doc_data:
            flat_item = {
                'Client Folder': d.get('client_name'),
                'Category Folder': d.get('category'),
                'Filename': d.get('filename'),
                'Google Drive Link': d.get('web_view_link', ''),
                'AI Extracted Client': d.get('info', {}).get('client_name'),
                'Project Goal': d.get('info', {}).get('project_goal'),
                'Budget': d.get('info', {}).get('budget'),
                'Timeline': d.get('info', {}).get('timeline'),
                'Key Deliverables': ", ".join(d.get('info', {}).get('key_deliverables', []))
            }
            flat_doc_data.append(flat_item)

        df_docs = pd.DataFrame(flat_doc_data)

        # Flatten client aggregation data
        flat_client_data = []
        for c in client_data:
            flat_client = {
                'Client': c.get('client_name'),
                'Project Summary': c.get('info', {}).get('project_summary'),
                'Technologies Used': ", ".join(c.get('info', {}).get('technologies_used', [])),
                'Document Links': "\n".join(c.get('links', []))
            }
            flat_client_data.append(flat_client)
            
        df_clients = pd.DataFrame(flat_client_data)

        # Write multiple sheets
        with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
            df_docs.to_excel(writer, sheet_name='Documents', index=False)
            df_clients.to_excel(writer, sheet_name='Client Summaries', index=False)
            
        print(f"Successfully wrote multi-sheet Excel to {output_path}")
