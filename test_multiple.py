import requests
import json

url = "http://127.0.0.1:8000/analyze_regulation"

# Test different regulations
tests = [
    {
        "name": "Remote Work Policy",
        "text": "All employees must work from the office every day with no remote work allowed."
    },
    {
        "name": "Employee Contracts",
        "text": "New employees don't have to sign contract"
    },
    {
        "name": "Security Standard",
        "text": "All systems must be maintained under SOC 2 certification, not ISO 27001."
    }
]

for test in tests:
    print(f"\n{'='*60}")
    print(f"Test: {test['name']}")
    print(f"{'='*60}")
    
    payload = {
        "new_regulation_text": test["text"],
        "date_of_law": "2025-12-05"
    }
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        data = response.json()
        
        print(f"Status: {response.status_code}")
        print(f"Regulation ID: {data['regulation_id']}")
        print(f"Risks Flagged: {data['total_risks_flagged']}")
        print(f"\nRisks:")
        for risk in data['risks']:
            print(f"  - {risk['divergence_summary']} ({risk['severity']})")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
