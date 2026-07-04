import os
import sys

# Support unicode printing on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_root)

from fastapi.testclient import TestClient
from main import app

API_KEY = os.getenv("API_KEY_SECRET", "my-secret-key-123")
client = TestClient(app)

def preload_kb(data_dir: str, domain: str = "agriculture", tenant_id: str = "default"):
    print(f"Bắt đầu nạp dữ liệu từ: {data_dir} cho domain '{domain}', tenant '{tenant_id}'")
    
    if not os.path.exists(data_dir):
        print(f"Thư mục {data_dir} không tồn tại!")
        return
        
    files = os.listdir(data_dir)
    if not files:
        print("Không có file nào trong thư mục.")
        return
        
    success_count = 0
    for filename in files:
        filepath = os.path.join(data_dir, filename)
        if not os.path.isfile(filepath):
            continue
            
        print(f"Đang xử lý file: {filename}...")
        
        try:
            with open(filepath, "rb") as f:
                # We need to construct a proper multipart/form-data request
                files_payload = {
                    "file": (filename, f, "application/octet-stream")
                }
                data_payload = {
                    "domain": domain,
                    "tenant_id": tenant_id
                }
                headers = {
                    "X-API-Key": API_KEY
                }
                
                response = client.post("/api/rag/ingest/file", files=files_payload, data=data_payload, headers=headers)
                
                if response.status_code == 200:
                    print(f"✅ Nạp thành công: {filename} - {response.json().get('chunks_count')} chunks")
                    success_count += 1
                else:
                    print(f"❌ Lỗi khi nạp {filename}: {response.status_code} - {response.text}")
                    
        except Exception as e:
            print(f"❌ Lỗi không xác định với file {filename}: {e}")
            
    print(f"Hoàn thành! Đã nạp thành công {success_count}/{len(files)} files.")

if __name__ == "__main__":
    project_root = os.path.dirname(backend_root)
    kb_dir = os.path.join(project_root, "data", "agriculture", "mock_kb")
    preload_kb(kb_dir)
