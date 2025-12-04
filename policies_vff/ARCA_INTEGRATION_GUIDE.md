# ARCA Integration Guide
## Using policies_vff Database in Multi-Agent Frameworks

---

## 📋 Database Analysis

### Current Structure
```
policies_vff/
├── chroma.sqlite3              # Main vector database (770 KB)
├── e93ddd63-.../               # Chroma embeddings & index
├── rag_example.py              # Standalone retrieval example
├── rag_advanced.py             # Advanced RAG with LLM
├── api_server.py               # REST API server
└── requirements.txt            # Dependencies
```

### Database Specifications
| Property | Value |
|----------|-------|
| **Type** | ChromaDB (SQLite-based) |
| **Embeddings** | sentence-transformers/all-MiniLM-L6-v2 (384 dim) |
| **Total Vectors** | 56 chunks |
| **Chunk Size** | 800 characters |
| **Metadata** | source, chunk_index, total_chunks |
| **Format** | Portable (can copy folder) |

---

## 🤖 ARCA Use Case: Regulatory Compliance Agent

### Agent Workflow
```
New Regulation Text
        ↓
    Agent 1 (Analyzer)
        ↓
Query Vector DB → Retrieve Top 5 Relevant Policies
        ↓
    Agent 2 (Comparator)
        ↓
Identify Compliance Gaps
        ↓
    Agent 3 (Reporter)
        ↓
Generate Compliance Report
```

---

## 🔧 Integration Methods by Framework

### 1️⃣ **LangGraph (Recommended for ARCA)**

#### Why LangGraph?
- ✅ Built for multi-agent workflows
- ✅ Native LangChain integration
- ✅ State management between agents
- ✅ Easy tool/retriever integration

#### Integration Code
```python
from langgraph.graph import StateGraph, END
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from typing import TypedDict, List

# Define state
class ARCAState(TypedDict):
    regulation_text: str
    retrieved_policies: List[dict]
    compliance_gaps: List[str]
    report: str

# Load vector database
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Agent 1: Retrieve relevant policies
def agent_retriever(state: ARCAState) -> ARCAState:
    regulation = state["regulation_text"]
    
    # Query vector database
    docs = vectorstore.similarity_search(regulation, k=5)
    
    # Format results
    policies = [
        {
            "content": doc.page_content,
            "source": doc.metadata.get("source"),
            "chunk_index": doc.metadata.get("chunk_index")
        }
        for doc in docs
    ]
    
    state["retrieved_policies"] = policies
    return state

# Agent 2: Compare and find gaps
def agent_comparator(state: ARCAState) -> ARCAState:
    # Your comparison logic here
    # Compare regulation_text with retrieved_policies
    state["compliance_gaps"] = []  # Populate with gaps
    return state

# Agent 3: Generate report
def agent_reporter(state: ARCAState) -> ARCAState:
    # Generate compliance report
    state["report"] = "..."
    return state

# Build graph
workflow = StateGraph(ARCAState)
workflow.add_node("retriever", agent_retriever)
workflow.add_node("comparator", agent_comparator)
workflow.add_node("reporter", agent_reporter)

workflow.set_entry_point("retriever")
workflow.add_edge("retriever", "comparator")
workflow.add_edge("comparator", "reporter")
workflow.add_edge("reporter", END)

app = workflow.compile()

# Run
result = app.invoke({
    "regulation_text": "New GDPR requirement: Data must be deleted after 2 years..."
})
```

---

### 2️⃣ **CrewAI**

#### Integration Code
```python
from crewai import Agent, Task, Crew
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Load vector database
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Create retriever tool
from langchain.tools import Tool

def retrieve_policies(query: str) -> str:
    docs = vectorstore.similarity_search(query, k=5)
    results = []
    for i, doc in enumerate(docs, 1):
        results.append(f"Policy {i} ({doc.metadata['source']}):\n{doc.page_content}\n")
    return "\n".join(results)

policy_retriever_tool = Tool(
    name="PolicyRetriever",
    func=retrieve_policies,
    description="Retrieves relevant company policies from the vector database. Input should be a regulation text or compliance question."
)

# Define agents
policy_analyst = Agent(
    role='Policy Analyst',
    goal='Retrieve and analyze relevant company policies',
    backstory='Expert in finding relevant policies from the database',
    tools=[policy_retriever_tool],
    verbose=True
)

compliance_checker = Agent(
    role='Compliance Officer',
    goal='Identify gaps between regulations and current policies',
    backstory='Specialized in regulatory compliance analysis',
    verbose=True
)

report_writer = Agent(
    role='Report Writer',
    goal='Generate clear compliance reports',
    backstory='Expert in creating actionable compliance documentation',
    verbose=True
)

# Define tasks
task1 = Task(
    description='Retrieve the top 5 most relevant policies for this regulation: {regulation_text}',
    agent=policy_analyst,
    expected_output='List of 5 relevant policies with sources'
)

task2 = Task(
    description='Compare the regulation with retrieved policies and identify compliance gaps',
    agent=compliance_checker,
    expected_output='List of compliance gaps and recommendations'
)

task3 = Task(
    description='Generate a compliance report with findings and action items',
    agent=report_writer,
    expected_output='Formatted compliance report'
)

# Create crew
crew = Crew(
    agents=[policy_analyst, compliance_checker, report_writer],
    tasks=[task1, task2, task3],
    verbose=True
)

# Run
result = crew.kickoff(inputs={
    'regulation_text': 'New data retention requirement...'
})
```

---

### 3️⃣ **AutoGen**

#### Integration Code
```python
import autogen
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Load vector database
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Configuration
config_list = [
    {
        "model": "gpt-4",
        "api_key": "your-api-key"
    }
]

# Create retrieval function
def retrieve_policies(regulation_text: str) -> dict:
    docs = vectorstore.similarity_search(regulation_text, k=5)
    return {
        "policies": [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source"),
                "chunk": doc.metadata.get("chunk_index")
            }
            for doc in docs
        ]
    }

# Define agents
policy_retriever = autogen.AssistantAgent(
    name="PolicyRetriever",
    system_message="""You are a policy retrieval specialist. 
    When given a regulation text, you retrieve the top 5 most relevant company policies.
    Use the retrieve_policies function.""",
    llm_config={"config_list": config_list},
    function_map={"retrieve_policies": retrieve_policies}
)

compliance_analyst = autogen.AssistantAgent(
    name="ComplianceAnalyst",
    system_message="""You are a compliance expert. 
    Compare regulations with company policies and identify gaps.""",
    llm_config={"config_list": config_list}
)

user_proxy = autogen.UserProxyAgent(
    name="User",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=10,
    code_execution_config={"work_dir": "arca_workspace"}
)

# Run conversation
user_proxy.initiate_chat(
    policy_retriever,
    message="""New regulation: Data must be encrypted at rest and in transit.
    Please retrieve relevant policies and analyze compliance."""
)
```

---

### 4️⃣ **LlamaIndex Agents**

#### Integration Code
```python
from llama_index.core import VectorStoreIndex
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.core.agent import ReActAgent
from llama_index.core.tools import QueryEngineTool
import chromadb

# Load Chroma database
chroma_client = chromadb.PersistentClient(path="./policies_vff")
chroma_collection = chroma_client.get_or_create_collection("langchain")

# Create vector store
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)

# Create index
index = VectorStoreIndex.from_vector_store(vector_store)

# Create query engine
query_engine = index.as_query_engine(similarity_top_k=5)

# Create tool
policy_tool = QueryEngineTool.from_defaults(
    query_engine=query_engine,
    name="policy_retriever",
    description="Retrieves relevant company policies. Input should be a regulation text or compliance question."
)

# Create agent
agent = ReActAgent.from_tools(
    [policy_tool],
    verbose=True
)

# Query
response = agent.chat(
    "New regulation requires data deletion after 2 years. What are our current policies?"
)
```

---

### 5️⃣ **Haystack Agents**

#### Integration Code
```python
from haystack import Pipeline
from haystack.components.retrievers import InMemoryEmbeddingRetriever
from haystack.document_stores.in_memory import InMemoryDocumentStore
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Load from Chroma
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Convert to Haystack format
def chroma_to_haystack():
    collection = vectorstore._collection
    results = collection.get(include=['documents', 'metadatas'])
    
    from haystack import Document
    documents = []
    for doc, meta in zip(results['documents'], results['metadatas']):
        documents.append(Document(
            content=doc,
            meta=meta
        ))
    return documents

# Create Haystack pipeline
from haystack.components.builders import PromptBuilder

template = """
Given these company policies:
{% for doc in documents %}
Policy {{ loop.index }} ({{ doc.meta.source }}):
{{ doc.content }}
{% endfor %}

Regulation: {{ regulation }}

Identify compliance gaps.
"""

pipe = Pipeline()
# Add components and connect them
# ... (Haystack-specific setup)
```

---

### 6️⃣ **Custom Python Framework**

#### Minimal Integration
```python
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

class ARCAAgent:
    def __init__(self, db_path="./policies_vff"):
        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vectorstore = Chroma(
            persist_directory=db_path,
            embedding_function=self.embedding_model
        )
    
    def retrieve_policies(self, regulation_text: str, k: int = 5):
        """Retrieve top k relevant policies"""
        docs = self.vectorstore.similarity_search(regulation_text, k=k)
        return [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source"),
                "chunk_index": doc.metadata.get("chunk_index"),
                "total_chunks": doc.metadata.get("total_chunks")
            }
            for doc in docs
        ]
    
    def retrieve_with_scores(self, regulation_text: str, k: int = 5):
        """Retrieve with similarity scores"""
        docs_scores = self.vectorstore.similarity_search_with_score(
            regulation_text, k=k
        )
        return [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source"),
                "score": float(score)
            }
            for doc, score in docs_scores
        ]

# Usage
agent = ARCAAgent()
policies = agent.retrieve_policies("New GDPR requirement...")
```

---

## 📊 Database Access Methods

### Method 1: Direct ChromaDB Access (Framework-Agnostic)
```python
import chromadb
from chromadb.config import Settings

# Connect to database
client = chromadb.PersistentClient(
    path="./policies_vff",
    settings=Settings(anonymized_telemetry=False)
)

# Get collection
collection = client.get_or_create_collection("langchain")

# Query directly
results = collection.query(
    query_texts=["data retention policy"],
    n_results=5,
    include=["documents", "metadatas", "distances"]
)

# Access results
for doc, meta, distance in zip(
    results['documents'][0],
    results['metadatas'][0],
    results['distances'][0]
):
    print(f"Source: {meta['source']}")
    print(f"Distance: {distance}")
    print(f"Content: {doc}\n")
```

### Method 2: REST API (Any Language/Framework)
```python
# Start API server
# uvicorn api_server:app --host 0.0.0.0 --port 8000

# Then from any framework:
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={
        "question": "data retention requirements",
        "k": 5
    }
)

policies = response.json()["results"]
```

### Method 3: Export to JSON (One-time)
```python
import json
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Export all data
collection = vectorstore._collection
results = collection.get(include=['documents', 'metadatas', 'embeddings'])

export_data = {
    "documents": results['documents'],
    "metadatas": results['metadatas'],
    "embeddings": results['embeddings']
}

with open('policies_export.json', 'w', encoding='utf-8') as f:
    json.dump(export_data, f, ensure_ascii=False, indent=2)

# Now use in any framework that can load JSON
```

---

## 🎯 ARCA-Specific Recommendations

### For Your Multi-Agent System:

#### 1. **Agent 1: Policy Retriever**
```python
def agent_1_retrieve(regulation_text: str):
    """
    Input: New regulation text
    Output: Top 5 relevant policies
    """
    docs = vectorstore.similarity_search_with_score(regulation_text, k=5)
    
    return [
        {
            "policy_content": doc.page_content,
            "policy_source": doc.metadata['source'],
            "relevance_score": float(score),
            "chunk_position": f"{doc.metadata['chunk_index']}/{doc.metadata['total_chunks']}"
        }
        for doc, score in docs
    ]
```

#### 2. **Agent 2: Gap Analyzer**
```python
def agent_2_analyze(regulation: str, policies: list):
    """
    Input: Regulation + Retrieved policies
    Output: Compliance gaps
    """
    # Use LLM to compare
    context = "\n\n".join([p["policy_content"] for p in policies])
    
    prompt = f"""
    Regulation: {regulation}
    
    Current Policies:
    {context}
    
    Identify compliance gaps.
    """
    
    # Send to LLM
    # Return gaps
```

#### 3. **Agent 3: Report Generator**
```python
def agent_3_report(regulation: str, policies: list, gaps: list):
    """
    Input: All previous data
    Output: Compliance report
    """
    # Generate formatted report
```

---

## 🔄 Database Portability

### Moving to Another System
```bash
# Option 1: Copy entire folder
cp -r policies_vff /path/to/new/project/

# Option 2: Package as zip
zip -r policies_vff.zip policies_vff/

# Option 3: Docker
# See DEPLOYMENT_GUIDE.md
```

### Cross-Platform Compatibility
- ✅ **Windows** → Linux: Direct copy works
- ✅ **Linux** → Windows: Direct copy works
- ✅ **Local** → Cloud: Upload folder
- ✅ **Python 3.8+**: Compatible

---

## 📝 Summary for ARCA Integration

### Quick Start Checklist
- [ ] Choose framework (LangGraph recommended)
- [ ] Copy `policies_vff` folder to project
- [ ] Install: `pip install langchain-community chromadb sentence-transformers`
- [ ] Load database with embedding model `all-MiniLM-L6-v2`
- [ ] Query with `similarity_search(text, k=5)`
- [ ] Pass results to next agent

### Key Integration Points
1. **Database Path**: `./policies_vff`
2. **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2`
3. **Query Method**: `vectorstore.similarity_search(query, k=5)`
4. **Metadata Available**: `source`, `chunk_index`, `total_chunks`
5. **Output Format**: List of documents with content + metadata

### Performance Notes
- **Query Speed**: ~100-500ms per query
- **Memory**: ~200-300 MB (model + DB)
- **Concurrent Queries**: Supported
- **Scalability**: Good for 12 policies, consider reindexing if adding 100+

---

**The database is ready to use in any framework. Just load it and query!**
