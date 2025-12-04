# RAG Deployment Guide - Policy Vector Database

## 📦 Package Overview

The `policies_vff` folder is a **ready-to-deploy** RAG (Retrieval-Augmented Generation) system containing:

- ✅ Pre-computed vector embeddings of 12 policy documents
- ✅ 56 semantically meaningful chunks (sentence-aware splitting)
- ✅ Complete metadata for source tracking
- ✅ Multiple deployment examples (CLI, API, Python library)
- ✅ Production-ready code

## 🎯 What's Included

```
policies_vff/
├── chroma.sqlite3              # Vector database file
├── e93ddd63-.../               # Chroma internal data
├── README.md                   # Comprehensive documentation
├── requirements.txt            # Python dependencies
├── rag_example.py             # Simple RAG usage example
├── rag_advanced.py            # Advanced RAG with LLM support
├── api_server.py              # FastAPI REST API server
└── test_api.py                # API test client
```

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies

```bash
cd policies_vff
pip install -r requirements.txt
```

### Step 2: Test the System

```bash
python rag_example.py "new employees onboarding"
```

### Step 3: Deploy (Choose One)

**Option A: Python Library**
```python
from rag_advanced import PolicyRAG

rag = PolicyRAG("./policies_vff")
docs = rag.retrieve("your question", k=5)
```

**Option B: REST API**
```bash
pip install fastapi uvicorn
uvicorn api_server:app --reload
```

**Option C: Custom Integration**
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

docs = vectorstore.similarity_search("query", k=5)
```

## 📊 Improved Chunking Strategy

### What Changed

**Before:**
- Chunk size: 400 characters
- Overlap: 50 characters
- Strategy: Simple character splitting
- Result: 104 chunks (often cut mid-sentence)

**After:**
- Chunk size: 800 characters
- Overlap: 100 characters
- Strategy: Sentence-aware with phrase boundary respect
- Separators: `["\n\n", "\n", ". ", "! ", "? ", "; ", ", ", " ", ""]`
- Result: 56 chunks (complete, meaningful sentences)

### Benefits

✅ **Better Context**: Larger chunks preserve more context  
✅ **Complete Sentences**: No mid-sentence cuts  
✅ **Improved Retrieval**: More semantically meaningful units  
✅ **Fewer Chunks**: Reduced from 104 to 56 (more efficient)  
✅ **Metadata Tracking**: Each chunk knows its source document

## 🔧 Deployment Scenarios

### 1. Local Python Application

```python
from rag_advanced import PolicyRAG

# Initialize
rag = PolicyRAG("./policies_vff")

# Simple retrieval
docs = rag.retrieve("How to onboard employees?", k=5)
for doc in docs:
    print(f"Source: {doc.metadata['source']}")
    print(f"Content: {doc.page_content}\n")

# Get formatted context for your LLM
context = rag.format_context(docs)
# Now send 'context' to your LLM with the user's question
```

### 2. REST API Deployment

```bash
# Install API dependencies
pip install fastapi uvicorn

# Start server
cd policies_vff
uvicorn api_server:app --host 0.0.0.0 --port 8000

# Test with curl
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "new employees onboarding", "k": 5}'
```

### 3. Integration with LLM Providers

#### OpenAI GPT-4

```python
from rag_advanced import PolicyRAG
from langchain_openai import ChatOpenAI

rag = PolicyRAG("./policies_vff")
llm = ChatOpenAI(model="gpt-4", temperature=0)

result = rag.answer_question("What is the onboarding process?", llm=llm)
print(result["answer"])
```

#### Google Gemini

```python
from rag_advanced import PolicyRAG
from langchain_google_genai import ChatGoogleGenerativeAI

rag = PolicyRAG("./policies_vff")
llm = ChatGoogleGenerativeAI(model="gemini-pro", temperature=0)

result = rag.answer_question("Explain the data retention policy", llm=llm)
print(result["answer"])
```

#### Ollama (Local)

```python
from rag_advanced import PolicyRAG
from langchain_community.llms import Ollama

rag = PolicyRAG("./policies_vff")
llm = Ollama(model="llama2")  # or mistral, codellama, etc.

result = rag.answer_question("Security incident procedures?", llm=llm)
print(result["answer"])
```

#### Anthropic Claude

```python
from rag_advanced import PolicyRAG
from langchain_anthropic import ChatAnthropic

rag = PolicyRAG("./policies_vff")
llm = ChatAnthropic(model="claude-3-opus-20240229", temperature=0)

result = rag.answer_question("Access control requirements?", llm=llm)
print(result["answer"])
```

### 4. Streamlit Web App

```python
import streamlit as st
from rag_advanced import PolicyRAG

st.title("Policy Q&A System")

# Initialize RAG (cached)
@st.cache_resource
def load_rag():
    return PolicyRAG("./policies_vff")

rag = load_rag()

# User input
question = st.text_input("Ask a question about our policies:")

if question:
    with st.spinner("Searching..."):
        docs = rag.retrieve(question, k=5)
    
    st.subheader("Relevant Information:")
    for i, doc in enumerate(docs, 1):
        with st.expander(f"Result {i} - {doc.metadata['source']}"):
            st.write(doc.page_content)
```

Run with: `streamlit run app.py`

### 5. Gradio Interface

```python
import gradio as gr
from rag_advanced import PolicyRAG

rag = PolicyRAG("./policies_vff")

def answer_question(question, num_results):
    docs = rag.retrieve(question, k=num_results)
    context = rag.format_context(docs)
    
    results = []
    for doc in docs:
        results.append(f"**Source:** {doc.metadata['source']}\n\n{doc.page_content}\n\n---\n")
    
    return "\n".join(results)

demo = gr.Interface(
    fn=answer_question,
    inputs=[
        gr.Textbox(label="Question", placeholder="Ask about policies..."),
        gr.Slider(1, 10, value=5, step=1, label="Number of results")
    ],
    outputs=gr.Markdown(label="Results"),
    title="Policy Q&A System",
    description="Ask questions about company policies"
)

demo.launch()
```

### 6. Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Copy vector database and code
COPY policies_vff/ /app/policies_vff/
COPY requirements.txt /app/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install fastapi uvicorn

# Expose port
EXPOSE 8000

# Run API server
CMD ["uvicorn", "policies_vff.api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and run:**
```bash
docker build -t policy-rag .
docker run -p 8000:8000 policy-rag
```

### 7. Cloud Deployment

#### AWS Lambda

```python
# lambda_function.py
import json
from rag_advanced import PolicyRAG

rag = PolicyRAG("/opt/policies_vff")

def lambda_handler(event, context):
    question = event.get('question', '')
    k = event.get('k', 5)
    
    docs = rag.retrieve(question, k=k)
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'results': [
                {
                    'content': doc.page_content,
                    'source': doc.metadata['source']
                }
                for doc in docs
            ]
        })
    }
```

#### Google Cloud Run

```yaml
# app.yaml
runtime: python310

entrypoint: uvicorn api_server:app --host 0.0.0.0 --port $PORT

env_variables:
  PYTHONUNBUFFERED: "1"
```

Deploy: `gcloud run deploy policy-rag --source .`

## 📈 Performance Optimization

### 1. Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_query(question: str, k: int = 5):
    return rag.retrieve(question, k=k)
```

### 2. Batch Processing

```python
questions = ["question1", "question2", "question3"]
results = [rag.retrieve(q, k=3) for q in questions]
```

### 3. Async API

```python
from fastapi import FastAPI
import asyncio

@app.post("/query")
async def query_async(request: QueryRequest):
    loop = asyncio.get_event_loop()
    docs = await loop.run_in_executor(
        None, 
        vectorstore.similarity_search, 
        request.question, 
        request.k
    )
    return format_results(docs)
```

## 🔒 Security Best Practices

1. **API Authentication**
```python
from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-key"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

@app.post("/query")
async def query(request: QueryRequest, api_key: str = Depends(verify_api_key)):
    # Your code here
```

2. **Rate Limiting**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/query")
@limiter.limit("10/minute")
async def query(request: Request, query_request: QueryRequest):
    # Your code here
```

3. **Input Validation**
```python
from pydantic import BaseModel, validator

class QueryRequest(BaseModel):
    question: str
    k: int = 5
    
    @validator('question')
    def question_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Question cannot be empty')
        if len(v) > 500:
            raise ValueError('Question too long')
        return v
    
    @validator('k')
    def k_in_range(cls, v):
        if v < 1 or v > 20:
            raise ValueError('k must be between 1 and 20')
        return v
```

## 📊 Monitoring and Logging

```python
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/query")
async def query(request: QueryRequest):
    start_time = datetime.now()
    
    logger.info(f"Query received: {request.question}")
    
    try:
        docs = vectorstore.similarity_search(request.question, k=request.k)
        duration = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Query completed in {duration}s, found {len(docs)} results")
        
        return format_results(docs)
    except Exception as e:
        logger.error(f"Query failed: {str(e)}")
        raise
```

## 🧪 Testing

```python
import pytest
from rag_advanced import PolicyRAG

@pytest.fixture
def rag():
    return PolicyRAG("./policies_vff")

def test_retrieve(rag):
    docs = rag.retrieve("onboarding", k=5)
    assert len(docs) == 5
    assert all(hasattr(doc, 'page_content') for doc in docs)

def test_metadata(rag):
    docs = rag.retrieve("data retention", k=1)
    assert 'source' in docs[0].metadata
    assert docs[0].metadata['source'].endswith('.pdf')
```

## 📝 Summary

The `policies_vff` folder is a **production-ready** RAG system that:

✅ Uses improved sentence-aware chunking (800 chars, respects phrase boundaries)  
✅ Contains 56 high-quality, semantically meaningful chunks  
✅ Includes complete metadata for source tracking  
✅ Provides multiple deployment options (CLI, API, library)  
✅ Supports all major LLM providers  
✅ Is ready for cloud deployment  
✅ Includes security and monitoring examples  

**You can deploy this immediately** by choosing any of the deployment scenarios above!

---

**Created**: 2025-12-03  
**Vector Database**: ChromaDB  
**Embedding Model**: sentence-transformers/all-MiniLM-L6-v2  
**Total Vectors**: 56  
**Chunk Strategy**: Sentence-aware with phrase boundary respect
