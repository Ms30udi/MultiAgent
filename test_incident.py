import requests
import json

url = "http://127.0.0.1:8000/analyze_regulation"

payload = {
    "new_regulation_text": "incident must be reported within 8 hours\nproduct deployement must be done without need for testing",
    "date_of_law": "2025-12-05"
}

headers = {"Content-Type": "application/json"}

try:
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    data = response.json()
    
    print(f"Status Code: {response.status_code}\n")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
except Exception as e:
    print(f"ERROR: {str(e)}")
