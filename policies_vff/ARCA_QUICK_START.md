# 🤖 ARCA Integration - Quick Reference

## What You Have

A **ready-to-use** vector database containing 12 company policy documents, optimized for regulatory compliance checking.

---

## 📁 Files Analysis

### Core Database Files
| File | Purpose | Size | Required |
|------|---------|------|----------|
| `chroma.sqlite3` | Vector database | 770 KB | ✅ YES |
| `e93ddd63-.../` | Chroma index data | - | ✅ YES |

### Integration Files
| File | Purpose | Use When |
|------|---------|----------|
| `arca_db_interface.py` | **Simple Python API** | ✅ **Use this for ARCA** |
| `rag_example.py` | Standalone example | Testing/learning |
| `rag_advanced.py` | Advanced RAG with LLM | Complex workflows |
| `api_server.py` | REST API server | Microservices architecture |

### Documentation Files
| File | Content |
|------|---------|
| `ARCA_INTEGRATION_GUIDE.md` | **Framework integration examples** |
| `README.md` | General usage |
| `DEPLOYMENT_GUIDE.md` | Production deployment |
| `SUMMARY.md` | Overview |

---

## 🚀 Quick Start for ARCA

### Option 1: Use the Simple Interface (Recommended)

```python
from arca_db_interface import ARCADatabase

# Initialize
db = ARCADatabase()

# Agent 1: Retrieve relevant policies
regulation = "Data must be deleted after 2 years"
policies = db.retrieve(regulation, k=5)

# Agent 2: Format for LLM analysis
context = db.format_for_llm(policies)

# Agent 3: Use context in your compliance checker
# ... your gap analysis logic
```

### Option 2: Direct Integration

```python
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Query
docs = vectorstore.similarity_search("regulation text", k=5)
```

---

## 🎯 ARCA Workflow Integration

### Agent 1: Policy Retriever
```python
def agent_1_retrieve_policies(regulation_text: str):
    from arca_db_interface import ARCADatabase
    
    db = ARCADatabase("./policies_vff")
    policies = db.retrieve_with_scores(regulation_text, k=5)
    
    return {
        "regulation": regulation_text,
        "retrieved_policies": policies,
        "retrieval_count": len(policies)
    }
```

### Agent 2: Gap Analyzer
```python
def agent_2_analyze_gaps(state: dict):
    from arca_db_interface import ARCADatabase
    
    db = ARCADatabase("./policies_vff")
    
    # Get formatted context
    context = db.format_for_llm(state["retrieved_policies"])
    
    # Send to LLM for gap analysis
    prompt = f"""
    New Regulation:
    {state["regulation"]}
    
    Current Policies:
    {context}
    
    Identify compliance gaps and recommendations.
    """
    
    # Your LLM call here
    gaps = your_llm.invoke(prompt)
    
    return {
        **state,
        "compliance_gaps": gaps
    }
```

### Agent 3: Report Generator
```python
def agent_3_generate_report(state: dict):
    report = f"""
    COMPLIANCE ANALYSIS REPORT
    
    Regulation: {state["regulation"]}
    
    Policies Reviewed: {state["retrieval_count"]}
    
    Compliance Gaps:
    {state["compliance_gaps"]}
    
    Recommendations:
    ...
    """
    
    return {
        **state,
        "final_report": report
    }
```

---

## 🔧 Framework-Specific Integration

### LangGraph (Recommended)
```python
from langgraph.graph import StateGraph
from arca_db_interface import ARCADatabase

db = ARCADatabase("./policies_vff")

def retriever_node(state):
    state["policies"] = db.retrieve(state["regulation"], k=5)
    return state

workflow = StateGraph(YourState)
workflow.add_node("retriever", retriever_node)
# ... add other nodes
```

### CrewAI
```python
from crewai import Agent, Task
from langchain.tools import Tool
from arca_db_interface import quick_retrieve

policy_tool = Tool(
    name="PolicyRetriever",
    func=lambda q: quick_retrieve(q, k=5),
    description="Retrieves company policies"
)

agent = Agent(
    role='Policy Analyst',
    tools=[policy_tool]
)
```

### AutoGen
```python
from arca_db_interface import ARCADatabase

db = ARCADatabase("./policies_vff")

def retrieve_policies(regulation: str) -> dict:
    return {"policies": db.retrieve(regulation, k=5)}

# Register as function for AutoGen agent
agent.register_function(
    function_map={"retrieve_policies": retrieve_policies}
)
```

### Custom Framework
```python
# Just use the simple interface
from arca_db_interface import quick_retrieve, quick_format

# One-liner retrieval
policies = quick_retrieve("regulation text")

# One-liner formatting
context = quick_format("regulation text")
```

---

## 📊 Database Capabilities

### What It Can Do
✅ Retrieve top 5 most relevant policies for any regulation  
✅ Return similarity scores for relevance filtering  
✅ Provide source document attribution  
✅ Track chunk positions within documents  
✅ Format results for LLM consumption  
✅ Search within specific policy documents  

### What It Cannot Do
❌ Filter by policy category (no category metadata)  
❌ Filter by compliance framework (GDPR, ISO, etc.)  
❌ Distinguish policy types (procedure vs. principle)  
❌ Version tracking (no version metadata)  
❌ Date-based filtering (no date metadata)  

### Workarounds
- **Category filtering**: Use source filename (e.g., "Onboarding" in filename)
- **Framework filtering**: Post-process with LLM
- **Version tracking**: Filenames include version info
- **Type distinction**: Use chunk position (first chunks = overview)

---

## 🎨 Database Structure

```
policies_vff/
│
├── chroma.sqlite3              # Main database
├── e93ddd63-.../               # Index files
│
├── arca_db_interface.py        # ⭐ USE THIS for ARCA
├── ARCA_INTEGRATION_GUIDE.md   # ⭐ READ THIS for frameworks
│
├── rag_example.py              # Standalone examples
├── rag_advanced.py             # Advanced features
├── api_server.py               # REST API option
│
└── requirements.txt            # Dependencies
```

---

## 📦 Dependencies

```bash
pip install langchain-community chromadb sentence-transformers
```

**That's it!** No other dependencies required for basic usage.

---

## 🔍 Data Format

### Input (to database)
```python
regulation_text = "Data must be encrypted at rest and in transit"
```

### Output (from database)
```python
[
    {
        "content": "...policy text...",
        "source": "03_MA_Access_Control_and_Authentication_Policy.pdf",
        "chunk_index": 2,
        "total_chunks": 5,
        "similarity_score": 0.234  # if using retrieve_with_scores()
    },
    # ... 4 more policies
]
```

### Formatted for LLM
```
=== CURRENT COMPANY POLICIES ===

--- Policy 1 ---
Source: 03_MA_Access_Control_and_Authentication_Policy.pdf
Section: 3 of 5
Relevance: 0.2340

Content:
...policy text...

--- Policy 2 ---
...
```

---

## 🚦 Usage Checklist

### For ARCA Integration:

- [ ] Copy `policies_vff` folder to your project
- [ ] Install dependencies: `pip install langchain-community chromadb sentence-transformers`
- [ ] Import: `from arca_db_interface import ARCADatabase`
- [ ] Initialize: `db = ARCADatabase("./policies_vff")`
- [ ] Use in Agent 1: `policies = db.retrieve(regulation, k=5)`
- [ ] Use in Agent 2: `context = db.format_for_llm(policies)`
- [ ] Done! ✅

---

## 💡 Best Practices for ARCA

### 1. Retrieval Strategy
```python
# Start with k=5 (top 5 policies)
policies = db.retrieve(regulation, k=5)

# Use scores to filter if needed
policies_scored = db.retrieve_with_scores(regulation, k=10)
relevant = [p for p in policies_scored if p['similarity_score'] < 0.5]
```

### 2. Context Management
```python
# Don't overload LLM context
# 5 policies × 800 chars = ~4000 chars = good
policies = db.retrieve(regulation, k=5)

# If you need more, do multiple passes
high_priority = db.retrieve(regulation, k=3)
additional = db.retrieve(regulation, k=10)[3:7]
```

### 3. Source Attribution
```python
# Always track which policy the gap came from
for policy in policies:
    gap = analyze_gap(regulation, policy['content'])
    if gap:
        report_gap(gap, source=policy['source'])
```

### 4. Error Handling
```python
try:
    db = ARCADatabase("./policies_vff")
    policies = db.retrieve(regulation, k=5)
except Exception as e:
    # Fallback: manual policy review
    logger.error(f"Database error: {e}")
    policies = []
```

---

## 🎯 Summary

### For Your ARCA Project:

**What to use:**
- `arca_db_interface.py` - Simple Python API
- `ARCA_INTEGRATION_GUIDE.md` - Framework examples

**How to use:**
1. Copy `policies_vff` folder
2. Import `ARCADatabase`
3. Call `db.retrieve(regulation, k=5)`
4. Pass to next agent

**Database is:**
✅ Ready to use  
✅ Framework-agnostic  
✅ Portable (just copy folder)  
✅ Fast (~100-500ms per query)  
✅ Optimized for compliance checking  

**Just integrate and go!** 🚀

---

**Created for:** ARCA (Agent de Conformité Réglementaire Agile)  
**Database:** ChromaDB with sentence-transformers/all-MiniLM-L6-v2  
**Total Policies:** 12 documents, 56 chunks  
**Status:** ✅ Production Ready
