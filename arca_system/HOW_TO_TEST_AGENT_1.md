# 🧪 How to Test Agent 1 (Policy Researcher)

## ✅ Agent 1 Configuration

**Agent 1 uses:**
- ✅ **Gemini 1.5 Flash LLM** - For extracting key points from regulations
- ✅ **all-MiniLM-L6-v2 Embedding Model** - For vector database search (in the tool)
- ✅ **Vector DB Search Tool** - To query the policies_vff database

---

## 📋 Prerequisites

### 1. Install Dependencies

```bash
cd arca_system
pip install -r requirements.txt
```

This will install:
- `crewai` - Multi-agent framework
- `langchain` - Tool integration
- `langchain-google-genai` - Gemini LLM
- `chromadb` - Vector database
- `sentence-transformers` - Embedding model

### 2. Get Gemini API Key

1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your API key

### 3. Set Up Environment

Create a `.env` file in the `arca_system` folder:

```bash
cd arca_system
cp .env.template .env
```

Edit `.env` and add your API key:
```
GOOGLE_API_KEY=AIzaSy...your_actual_key_here
```

---

## 🚀 Testing Methods

### Method 1: Quick Test (Recommended)

```bash
cd arca_system
python test_agent_1.py
```

**What this does:**
1. Loads the sample regulation from `test_regulations/sample_regulation.txt`
2. Initializes the vector DB tool
3. Creates Agent 1 with Gemini LLM
4. Runs the agent
5. Displays the output

**Expected output:**
```
================================================================================
ARCA SYSTEM - AGENT 1 TEST
Policy Researcher Agent
================================================================================

✓ Loaded test regulation from file
✓ Agent created: Policy Researcher
✓ Task created
✓ Crew created

================================================================================
EXECUTING AGENT 1
================================================================================

[Agent thinking and using tools...]

> Entering new CrewAgentExecutor chain...
I need to extract key points and search for relevant policies.

Action: vector_db_search
Action Input: {"query": "data encryption retention training incident reporting"}

[Tool output with 5 policies...]

Thought: I now have the relevant policies. Let me format the output.

Final Answer:

KEY POINTS FROM NEW REGULATION:
- Data encryption: AES-256 required at rest and in transit
- Data retention: Maximum 24 months
- Access logging: Minimum 12 months retention
- Employee training: Within 7 days of onboarding
- Incident reporting: Within 24 hours

RELEVANT INTERNAL POLICIES:
[Full policy content from vector database...]

================================================================================
AGENT 1 OUTPUT
================================================================================
[Complete formatted output]

================================================================================
PARSED OUTPUT
================================================================================

✓ Output parsed successfully

Key Points Extracted:
  1. Data encryption: AES-256 required at rest and in transit
  2. Data retention: Maximum 24 months
  3. Access logging: Minimum 12 months retention
  4. Employee training: Within 7 days of onboarding
  5. Incident reporting: Within 24 hours

Policies Retrieved: 5 policies found

================================================================================
TEST COMPLETED SUCCESSFULLY
================================================================================
```

---

### Method 2: Test Just the Tool (No API Key Needed)

If you don't have a Gemini API key yet, test just the vector DB tool:

```bash
cd arca_system
python -c "from tools.vector_db_tool import test_vector_db_tool; test_vector_db_tool()"
```

**What this does:**
- Tests only the vector database search
- No LLM needed
- No API key needed

**Expected output:**
```
Testing Vector DB Search Tool
================================================================================
✓ Vector DB loaded from: ../policies_vff

Test Query: Data must be encrypted and retained for maximum 2 years

Found 5 relevant internal policies:

================================================================================

POLICY 1
--------------------------------------------------------------------------------
Source Document: 01_MA_Data_Retention_Policy.pdf
Section: 1 of 4
Relevance: High (score: 0.2340)

Policy Content:
[Full policy text...]

================================================================================
[... 4 more policies ...]
```

---

### Method 3: Interactive Python Test

```bash
cd arca_system
python
```

Then in Python:

```python
import os
os.environ["GOOGLE_API_KEY"] = "your_api_key_here"

from tools.vector_db_tool import VectorDBSearchTool
from agents.policy_researcher import create_policy_researcher, create_policy_research_task
from crewai import Crew

# Create tool
tool = VectorDBSearchTool()

# Create agent
agent = create_policy_researcher(tool)

# Your regulation
regulation = """
New regulation: All data must be encrypted with AES-256.
Data retention must not exceed 24 months.
"""

# Create task
task = create_policy_research_task(agent, regulation)

# Create crew
crew = Crew(agents=[agent], tasks=[task], verbose=True)

# Run
result = crew.kickoff()

# View result
print(result)
```

---

### Method 4: Test with Custom Regulation

Edit `test_regulations/sample_regulation.txt` with your own regulation text, then run:

```bash
cd arca_system
python test_agent_1.py
```

---

## 🔍 What to Verify

### ✅ Success Indicators:

1. **Tool loads successfully:**
   ```
   ✓ Vector DB loaded from: ../policies_vff
   ```

2. **Agent is created:**
   ```
   ✓ Agent created: Policy Researcher
   ```

3. **Agent uses the tool:**
   ```
   Action: vector_db_search
   Action Input: {"query": "..."}
   ```

4. **Keypoints are extracted:**
   ```
   KEY POINTS FROM NEW REGULATION:
   - [Point 1]
   - [Point 2]
   ...
   ```

5. **Policies are retrieved:**
   ```
   RELEVANT INTERNAL POLICIES:
   POLICY 1
   Source Document: ...
   [Policy content]
   ```

6. **Output is parsed:**
   ```
   ✓ Output parsed successfully
   Key Points Extracted: 5
   Policies Retrieved: 5 policies found
   ```

---

## ⚠️ Troubleshooting

### Error: "GOOGLE_API_KEY not found"

**Solution:**
```bash
# Make sure .env file exists
ls .env

# Check content
cat .env

# Should show:
# GOOGLE_API_KEY=AIzaSy...
```

If missing:
```bash
cp .env.template .env
# Then edit .env and add your key
```

---

### Error: "No module named 'crewai'"

**Solution:**
```bash
pip install -r requirements.txt
```

---

### Error: "Vector database not initialized"

**Solution:**
```bash
# Check that policies_vff exists
ls ../policies_vff/chroma.sqlite3

# If missing, make sure you're in the right directory
cd arca_system
python test_agent_1.py
```

---

### Error: "Rate limit exceeded"

**Solution:**
- Gemini free tier: 15 requests/minute
- Wait 1 minute and try again
- Or upgrade to paid tier

---

### Agent doesn't follow output format

**Solution:**
- This is normal with LLMs sometimes
- The parser has fallback logic
- You can adjust the prompt in `agents/policy_researcher.py`
- Or increase temperature for more creativity

---

## 📊 Understanding the Output

### Agent 1 Output Structure:

```
KEY POINTS FROM NEW REGULATION:
├── Point 1: [Specific requirement]
├── Point 2: [Specific requirement]
├── Point 3: [Specific requirement]
└── ...

RELEVANT INTERNAL POLICIES:
├── POLICY 1
│   ├── Source: [PDF filename]
│   ├── Section: [X of Y]
│   ├── Relevance: [High/Medium/Low]
│   └── Content: [Full policy text]
├── POLICY 2
│   └── ...
└── POLICY 5
    └── ...
```

### This output goes to Agent 2:
- **Keypoints** → Used for comparison
- **Policies** → Used to find conflicts

---

## 🎯 Quick Start Commands

```bash
# 1. Install
cd arca_system
pip install -r requirements.txt

# 2. Set up API key
cp .env.template .env
# Edit .env and add: GOOGLE_API_KEY=your_key

# 3. Test
python test_agent_1.py

# Done! ✅
```

---

## 📝 Next Steps After Testing

Once Agent 1 works correctly:

1. ✅ Verify keypoints are extracted
2. ✅ Verify 5 policies are retrieved
3. ✅ Verify output format is correct
4. ⏭️ **Proceed to build Agent 2** (Compliance Auditor)

---

## 💡 Tips

1. **First run is slow** - Downloads embedding model (~90MB)
2. **Subsequent runs are fast** - Model is cached
3. **Keep regulation text clear** - Better keypoint extraction
4. **Check API quota** - Free tier has limits
5. **Save successful outputs** - For testing Agent 2

---

**Ready to test? Run:**
```bash
cd arca_system
python test_agent_1.py
```

**Let me know the results!** 🚀
