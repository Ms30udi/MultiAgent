# ARCA Multi-Agent System

**ARCA** (Agent de Conformité Réglementaire Agile) is a multi-agent system for regulatory compliance analysis using CrewAI, LangChain, and Gemini LLM.

## 🏗️ Project Structure

```
.
├── arca_system/           # Agent code
│   ├── agents/           # Agent definitions
│   ├── tools/            # Custom tools (Vector DB search)
│   ├── test_regulations/ # Sample test data
│   └── requirements.txt  # Python dependencies
│
└── policies_vff/         # Vector database (ChromaDB)
    ├── chroma.sqlite3    # Database file
    ├── e93ddd63-.../     # Vector embeddings
    └── *.md              # Documentation
```

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd corpus_pdf
```

### 2. Install Dependencies

```bash
cd arca_system
pip install -r requirements.txt
```

### 3. Set Up API Key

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

## 🧪 Testing in Antigravity

Your coworkers can clone this repo and test in Antigravity:

1. Open Antigravity
2. Clone this repository
3. Follow the Quick Start steps above
4. Run `test_agent_1.py`

## 📖 Documentation

- `arca_system/HOW_TO_TEST_AGENT_1.md` - Detailed testing guide
- `policies_vff/README.md` - Vector database documentation
- `policies_vff/ARCA_QUICK_START.md` - Integration guide

## 🔧 Requirements

- Python 3.10+
- Gemini API key (free tier available)
- ~500MB disk space (for embeddings model)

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
