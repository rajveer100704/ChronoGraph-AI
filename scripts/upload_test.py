import requests
import os

def upload_paper(file_path):
    url = "http://localhost:8000/upload"
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found")
        return

    with open(file_path, 'rb') as f:
        files = {'file': (os.path.basename(file_path), f, 'application/pdf')}
        print(f"Uploading {file_path}...")
        response = requests.post(url, files=files)
        
    if response.status_code == 200:
        print("Upload successful!")
        print(response.json())
    else:
        print(f"Upload failed with status code {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    upload_paper("test_documents/transformer.pdf")
