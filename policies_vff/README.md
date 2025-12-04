# Policies Vector Database (VFF)

This folder contains a ready-to-use Chroma vector database with embedded policy documents.

## 📋 Contents

- **Chroma Vector Database**: Pre-computed embeddings of 12 policy documents
- **Total Vectors**: 56 chunks (sentence-aware splitting)
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- **Chunk Size**: 800 characters with 100 character overlap
- **Chunking Strategy**: Sentence-aware (respects phrase boundaries)

## 📚 Source Documents

1. `01_MA_Data_Retention_Policy.pdf`
2. `02_MA_Data_Classification_and_Confidentiality_Policy.pdf`
3. `03_MA_Access_Control_and_Authentication_Policy.pdf`
4. `04_MA_Backup_and_Archiving_Policy.pdf`
5. `05_MA_Incident_Response_and_Data_Breach_Policy.pdf`
6. `06_MA_Onboarding_Offboarding_Procedure.pdf`
7. `07_MA_Change_Management_and_Deployment_Policy.pdf`
8. `08_MA_Internal_Audit_and_Compliance_Procedure.pdf`
9. `09_MA_Software_Development_and_Secure_Coding_Guidelines.pdf`
10. `10_MA_Vendor_and_Third_Party_Data_Sharing_Policy.pdf`
11. `11_MA_Privacy_Consent_and_User_Data_Handling_Policy.pdf`
12. `12_MA_Policy_Review_and_Governance_Procedure.pdf`

## 🚀 Quick Start

### Basic Usage

```python
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Load embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Load vector database
vectorstore = Chroma(
    persist_directory="./policies_vff",
    embedding_function=embedding_model
)

# Query the database
docs = vectorstore.similarity_search("new employees onboarding", k=5)

for doc in docs:
    print(f"Source: {doc.metadata['source']}")
    print(f"Content: {doc.page_content}\n")
```

### Using the RAG Example Scripts

#### Simple RAG Example

```bash
python rag_example.py "What is the data retention policy?"
```

Or import in your code:

```python
from rag_example import query_rag, generate_context

# Query the system
results = query_rag("How to onboard new employees?", k=5)

# Generate context for LLM
context = generate_context(results)
```

#### Advanced RAG with LLM

```python
from rag_advanced import PolicyRAG
from langchain_community.llms import Ollama

# Initialize RAG system
rag = PolicyRAG("./policies_vff")

# Option 1: Just retrieve documents
docs = rag.retrieve("your question", k=5)

# Option 2: Get context for your LLM
context = rag.format_context(docs)

# Option 3: Full RAG with LLM (requires LLM setup)
llm = Ollama(model="llama2")  # or any other LLM
result = rag.answer_question("your question", llm=llm)
print(result["answer"])
```

## 🔧 Integration Examples

### With OpenAI

```python
from rag_advanced import PolicyRAG
from langchain_openai import ChatOpenAI

rag = PolicyRAG("./policies_vff")
llm = ChatOpenAI(model="gpt-4", temperature=0, api_key="your-api-key")

result = rag.answer_question("What are the backup procedures?", llm=llm)
print(result["answer"])
```

### With Google Gemini

```python
from rag_advanced import PolicyRAG
from langchain_google_genai import ChatGoogleGenerativeAI

rag = PolicyRAG("./policies_vff")
llm = ChatGoogleGenerativeAI(
    model="gemini-pro", 
    temperature=0,
    google_api_key="your-api-key"
)

result = rag.answer_question("How to handle security incidents?", llm=llm)
print(result["answer"])
```

### With Ollama (Local LLM)

```python
from rag_advanced import PolicyRAG
from langchain_community.llms import Ollama

rag = PolicyRAG("./policies_vff")
llm = Ollama(model="llama2")  # or mistral, codellama, etc.

result = rag.answer_question("What is the access control policy?", llm=llm)
print(result["answer"])
```

### With Hugging Face Models

```python
from rag_advanced import PolicyRAG
from langchain_community.llms import HuggingFaceHub

rag = PolicyRAG("./policies_vff")
llm = HuggingFaceHub(
    repo_id="google/flan-t5-large",
    huggingfacehub_api_token="your-token"
)

result = rag.answer_question("Explain the data classification policy", llm=llm)
print(result["answer"])
```

## 🌐 REST API Deployment

### FastAPI Example

```python
from fastapi import FastAPI
from pydantic import BaseModel
from rag_advanced import PolicyRAG

app = FastAPI()
rag = PolicyRAG("./policies_vff")

class Query(BaseModel):
    question: str
    k: int = 5

@app.post("/query")
async def query_policies(query: Query):
    docs = rag.retrieve(query.question, k=query.k)
    return {
        "question": query.question,
        "results": [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in docs
        ]
    }

@app.post("/answer")
async def answer_question(query: Query):
    # Add your LLM here
    result = rag.answer_question(query.question)
    return result
```

Run with:
```bash
pip install fastapi uvicorn
uvicorn api:app --reload
```

### Flask Example

```python
from flask import Flask, request, jsonify
from rag_advanced import PolicyRAG

app = Flask(__name__)
rag = PolicyRAG("./policies_vff")

@app.route('/query', methods=['POST'])
def query():
    data = request.json
    question = data.get('question')
    k = data.get('k', 5)
    
    docs = rag.retrieve(question, k=k)
    
    return jsonify({
        "question": question,
        "results": [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in docs
        ]
    })

if __name__ == '__main__':
    app.run(debug=True)
```

## 📊 Metadata Structure

Each document chunk includes the following metadata:

```python
{
    "source": "06_MA_Onboarding_Offboarding_Procedure.pdf",
    "chunk_index": 0,
    "total_chunks": 5
}
```

## 🔍 Advanced Search Options

### Similarity Search

```python
docs = vectorstore.similarity_search("query", k=5)
```

### Similarity Search with Scores

```python
docs_with_scores = vectorstore.similarity_search_with_score("query", k=5)
for doc, score in docs_with_scores:
    print(f"Score: {score}, Content: {doc.page_content[:100]}")
```

### MMR (Maximum Marginal Relevance)

```python
docs = vectorstore.max_marginal_relevance_search("query", k=5, fetch_k=20)
```

### As Retriever

```python
retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 5}
)
docs = retriever.get_relevant_documents("query")
```

## 📦 Dependencies

```bash
pip install langchain langchain-community chromadb sentence-transformers
```

Optional (for LLM integration):
```bash
# OpenAI
pip install langchain-openai

# Google Gemini
pip install langchain-google-genai

# Ollama
pip install langchain-community

# Hugging Face
pip install huggingface-hub
```

## 🚢 Deployment Checklist

- [x] Vector database created with sentence-aware chunking
- [x] Metadata included for source tracking
- [x] Example scripts provided
- [x] Ready for production use

## 💡 Tips

1. **Chunk Size**: Current setting (800 chars) balances context and precision
2. **Overlap**: 100 character overlap ensures context continuity
3. **Embedding Model**: all-MiniLM-L6-v2 is fast and accurate for most use cases
4. **Search Type**: Use "similarity" for most cases, "mmr" for diverse results
5. **K Value**: Start with k=5, adjust based on your needs

## 🔒 Security Notes

- This database contains policy documents - ensure appropriate access controls
- When deploying as an API, implement authentication and rate limiting
- Consider encrypting the database at rest for sensitive deployments

## 📝 License

This vector database is created from MarocAgency policy documents.
Ensure compliance with your organization's data handling policies.

---

**Created**: 2025-12-03  
**Embedding Model**: sentence-transformers/all-MiniLM-L6-v2  
**Total Vectors**: 56  
**Chunking**: Sentence-aware with phrase boundary respect
