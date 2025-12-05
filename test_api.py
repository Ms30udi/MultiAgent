import requests
import json
from datetime import datetime

# API endpoint
url = "http://127.0.0.1:8000/analyze_regulation"

# Test data
payload = {
    "new_regulation_text": "New employees don't have to sign contract",
    "date_of_law": "2025-12-01"
}

# Headers
headers = {
    "Content-Type": "application/json"
}

try:
    # Send POST request
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    
    # Print response status
    print(f"Status Code: {response.status_code}\n")
    
    # Print response content
    print("Response:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
except requests.exceptions.ConnectionError:
    print("ERROR: Could not connect to the API. Make sure the server is running on http://127.0.0.1:8000")
except Exception as e:
    print(f"ERROR: {str(e)}")
