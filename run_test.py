import requests
import json
import sys

def run_test():
    url = "http://127.0.0.1:8000/analyze_regulation"
    headers = {"Content-Type": "application/json"}
    
    try:
        with open("test_specific_regulation.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            
        print(f"Sending request to {url}...")
        response = requests.post(url, json=data)
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print("Error Response:")
            print(response.text)
            
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    run_test()
