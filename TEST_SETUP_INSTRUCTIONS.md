# Test Setup Instructions

## Current Status

✅ **API Server**: Fixed import error and server is ready to run
✅ **Test File**: `test_specific_regulation.json` is configured with your change management regulation
❌ **API Key**: GOOGLE_API_KEY needs to be configured

## Quick Setup

### Step 1: Get Google Gemini API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your API key

### Step 2: Set Environment Variable

**Option A: Create .env file (Recommended)**
```powershell
# In MultiAgent directory, create .env file with:
GOOGLE_API_KEY=your_actual_api_key_here
```

**Option B: Set PowerShell environment variable**
```powershell
$env:GOOGLE_API_KEY = "your_actual_api_key_here"
```

### Step 3: Run the Test

```powershell
# Start the API server (in one terminal)
python -m uvicorn api_integrated:app --host 127.0.0.1 --port 8000

# Run the test (in another terminal or after server starts)
python run_test.py
```

## Test Configuration

The test is configured to analyze this regulation:

**Regulation**: Morocco Change Management Requirements
- Applies to digital service providers, web agencies, software development companies
- 90-day compliance window
- **Article 2.1**: Infrastructure changes require 72-hour written approval
- Emergency changes only for >50% user outages or active security breaches

**Expected Output**: 
- Analysis of conflicts between this regulation and existing company policies
- Risk assessment with severity levels (HIGH, MEDIUM, LOW)
- Specific recommendations for policy updates

## Fixed Issues

✅ Fixed ImportError: Changed from CrewAI agent pattern to direct utility function call for Agent 3
✅ Updated imports to use `generate_structured_json` from `structured_data_writer.py`


