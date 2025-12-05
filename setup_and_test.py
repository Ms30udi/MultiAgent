"""
Setup and Test Script for ARCA System
This script helps set up the GOOGLE_API_KEY and run the regulation test.
"""

import os
import sys
import json
import requests
from pathlib import Path

def check_api_key():
    """Check if GOOGLE_API_KEY is set."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key and api_key != "your_api_key_here":
        return True, api_key
    return False, None

def create_env_file():
    """Create .env file with API key prompt."""
    env_path = Path(".env")
    
    if env_path.exists():
        print("✓ .env file already exists")
        with open(env_path, 'r') as f:
            content = f.read()
            if "GOOGLE_API_KEY=" in content and "your_api_key_here" not in content:
                # Try to load it
                from dotenv import load_dotenv
                load_dotenv()
                has_key, key = check_api_key()
                if has_key:
                    print("✓ API key found in .env file")
                    return True
    
    print("\n" + "="*60)
    print("GOOGLE_API_KEY Setup Required")
    print("="*60)
    print("\nTo run the test, you need a Google Gemini API key.")
    print("Get your free API key from: https://makersuite.google.com/app/apikey")
    print("\nOptions:")
    print("1. Create .env file manually with: GOOGLE_API_KEY=your_key_here")
    print("2. Set environment variable: $env:GOOGLE_API_KEY = 'your_key_here'")
    print("3. Enter your API key now (will be saved to .env):")
    
    api_key = input("\nEnter your GOOGLE_API_KEY (or press Enter to skip): ").strip()
    
    if api_key:
        with open(env_path, 'w') as f:
            f.write(f"GOOGLE_API_KEY={api_key}\n")
        print(f"✓ API key saved to {env_path}")
        os.environ["GOOGLE_API_KEY"] = api_key
        return True
    else:
        print("⚠ Skipping API key setup. You'll need to set it manually.")
        return False

def check_server_running():
    """Check if API server is running on port 8000."""
    try:
        response = requests.get("http://127.0.0.1:8000/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def run_test():
    """Run the regulation test."""
    test_file = Path("test_specific_regulation.json")
    
    if not test_file.exists():
        print(f"❌ Test file not found: {test_file}")
        return False
    
    print("\n" + "="*60)
    print("Running Regulation Test")
    print("="*60)
    
    # Load test data
    with open(test_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\nRegulation: {data.get('date_of_law', 'N/A')}")
    print(f"Text length: {len(data.get('new_regulation_text', ''))} characters")
    
    # Check if server is running
    if not check_server_running():
        print("\n⚠ API server is not running!")
        print("Please start it with: python -m uvicorn api_integrated:app --host 127.0.0.1 --port 8000")
        return False
    
    # Send request
    print("\nSending request to API...")
    try:
        response = requests.post(
            "http://127.0.0.1:8000/analyze_regulation",
            json=data,
            timeout=300  # 5 minutes timeout for analysis
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n" + "="*60)
            print("TEST RESULTS")
            print("="*60)
            print(f"\nRegulation ID: {result.get('regulation_id', 'N/A')[:16]}...")
            print(f"Date Processed: {result.get('date_processed', 'N/A')}")
            print(f"Total Risks Flagged: {result.get('total_risks_flagged', 0)}")
            
            risks = result.get('risks', [])
            if risks:
                print("\nRisks Identified:")
                for i, risk in enumerate(risks, 1):
                    print(f"\n{i}. [{risk.get('severity', 'UNKNOWN')}] {risk.get('divergence_summary', 'N/A')}")
                    print(f"   Policy ID: {risk.get('policy_id', 'N/A')[:16]}...")
                    print(f"   Recommendation: {risk.get('recommendation', 'N/A')[:100]}...")
            
            # Save results
            output_file = Path("test_results_change_management.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"\n✓ Results saved to: {output_file}")
            
            return True
        else:
            print(f"\n❌ Error: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("\n❌ Request timed out. The analysis may take several minutes.")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

def main():
    """Main function."""
    print("="*60)
    print("ARCA System - Setup and Test")
    print("="*60)
    
    # Check API key
    has_key, _ = check_api_key()
    if not has_key:
        # Try to create .env file
        from dotenv import load_dotenv
        load_dotenv()
        has_key, _ = check_api_key()
        
        if not has_key:
            if not create_env_file():
                print("\n⚠ Cannot proceed without API key.")
                print("Please set GOOGLE_API_KEY and try again.")
                return
            load_dotenv()
            has_key, _ = check_api_key()
    
    if has_key:
        print("✓ API key configured")
    else:
        print("❌ API key not found")
        return
    
    # Run test
    run_test()

if __name__ == "__main__":
    main()


