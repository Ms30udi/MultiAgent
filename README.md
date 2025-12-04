# ARCA Multi-Agent System

**ARCA** (Agent de Conformité Réglementaire Agile) is a multi-agent system for regulatory compliance analysis using CrewAI, LangChain, and Gemini LLM.

## 📋 Agents

### Agent 1: Policy Researcher
- **Role:** Policy Researcher
- **Task:** Analyze new regulations and search for relevant internal policies
- **LLM:** Gemini 1.5 Flash (fast, efficient)
- **Output:** Key points + top 5 relevant policies
- **Guide:** [AGENT_1_GUIDE.md](arca_system/HOW_TO_TEST_AGENT_1.md)

### Agent 2: Compliance Auditor ✅ NEW
- **Role:** Senior Compliance Auditor
- **Task:** Compare regulations against policies, identify conflicts
- **LLM:** Gemini 1.5 Pro (advanced reasoning)
- **Output:** Structured audit report with conflict severity assessment
- **Guide:** [AGENT_2_GUIDE.md](arca_system/AGENT_2_GUIDE.md)

## 🏗️ Project Structure

```
.
├── arca_system/                    # Agent code
│   ├── agents/
│   │   ├── policy_researcher.py   # Agent 1 ✅
│   │   ├── compliance_auditor.py  # Agent 2 ✅
│   │
│   ├── tools/
│   │   ├── vector_db_tool.py      # Vector DB search
│   │
│   ├── test_agent_1.py            # Agent 1 tests
│   ├── test_agent_2.py            # Agent 2 tests ✅
│   ├── test_integration.py        # Full workflow test ✅
│   ├── test_data_retention.py     # Real-world test
│   │
│   ├── AGENT_2_GUIDE.md           # Agent 2 documentation ✅
│   ├── HOW_TO_TEST_AGENT_1.md     # Agent 1 guide
│   ├── requirements.txt            # Dependencies
│   ├── .env.template              # Environment setup
│   └── .env                       # Your API key (create this)
│
└── policies_vff/                   # Vector database (ChromaDB)
    ├── chroma.sqlite3
    ├── e93ddd63--.../             # Embeddings
    └── *.md
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd arca_system
pip install -r requirements.txt
```

### 2. Set Up API Key

Create a `.env` file in `arca_system/`:

```bash
cp .env.template .env
```

Edit `.env` and add your Gemini API key:
```
GOOGLE_API_KEY=your_api_key_here
```

Get a free API key from: https://makersuite.google.com/app/apikey

### 4. Test Agent 1

```bash
python test_agent_1.py
```

## 📚 Components

### Agent 1: Policy Researcher
- **Role**: Searches vector database for relevant policies
- **Input**: New regulation text
- **Output**: Key points + Top 5 relevant policies
- **Tool**: Vector DB Search (uses `all-MiniLM-L6-v2` embeddings)

### Vector Database (`policies_vff`)
- **Type**: ChromaDB
- **Content**: 12 company policy documents
- **Chunks**: ~56 chunks with metadata
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2`

## 🧪 Testing

### Test Agent 1 (Policy Researcher)

```bash
cd arca_system
python test_agent_1.py
```

### Test Agent 2 (Compliance Auditor) ✅

```bash
cd arca_system
python test_agent_2.py
```

This comprehensive test suite includes:
- Agent creation with default and custom configs
- Task creation and validation
- Crew execution
- Output parsing
- Utility functions
- Error handling scenarios

### Complete Integration Test ✅

```bash
cd arca_system
python test_integration.py
```

Runs the complete multi-agent workflow:
1. **Phase 1:** Agent 1 analyzes new regulation
2. **Phase 2:** Agent 2 performs compliance audit
3. **Phase 3:** Generates final compliance report

### Real-World Data Retention Test

```bash
python test_data_retention.py
```

## 📚 Components

### Vector Database (`policies_vff`)
- **Type**: ChromaDB
- **Content**: Company policy documents
- **Chunks**: Policy text split into searchable sections
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2`

### Tools
- **Vector DB Search Tool**: Used by Agent 1 to find relevant policies

## 📖 Documentation

| File | Purpose |
|------|---------|
| `AGENT_2_GUIDE.md` | Complete guide for Agent 2 (Compliance Auditor) |
| `HOW_TO_TEST_AGENT_1.md` | Testing and troubleshooting for Agent 1 |
| `policies_vff/README.md` | Vector database documentation |
| `policies_vff/ARCA_QUICK_START.md` | Integration guide |

## 🔧 Requirements

- Python 3.10+
- Gemini API key (free tier available)
- ~500MB disk space (for embeddings model)
- Internet connection (for API calls)

## 📦 Dependencies

See `arca_system/requirements.txt`:
- crewai
- langchain
- langchain-community
- langchain-google-genai
- chromadb
- sentence-transformers

## 🎯 Current Status

- ✅ Agent 1: Policy Researcher (Complete)
- ⏭️ Agent 2: Compliance Auditor (Planned)
- ⏭️ Agent 3: Report Generator (Planned)

## 📄 License

[Add your license here]

## 👥 Contributors

[Add contributors here]
