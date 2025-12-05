import requests
import json

url = "http://127.0.0.1:8000/analyze_regulation"
payload = {
    "new_regulation_text": "All employees must work from the office every day with no remote work allowed.",
    "date_of_law": "2025-12-05"
}
headers = {"Content-Type": "application/json"}

try:
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    print(f"Status: {response.status_code}\n")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
except Exception as e:
    print(f"ERROR: {str(e)}")
