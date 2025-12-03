# Vector Database: Internal Policies

This directory contains a Chroma Vector Database (`chroma_db`) indexing 12 internal policy PDF documents.

## Dataset
*   **Source**: `/content/embedding/corpus` (Local mirror)
*   **Content**: 12 Internal Policy PDFs (Data Retention, Access Control, Incident Response, etc.)
*   **Total Chunks**: ~1500 (approx, based on typical policy length)

## Configuration

### Embedding Model
*   **Model**: `sentence-transformers/all-MiniLM-L6-v2`
*   **Dimension**: 384
*   **Library**: `sentence-transformers` / `HuggingFaceEmbeddings`

### Chunking Strategy
*   **Splitter**: `RecursiveCharacterTextSplitter`
*   **Chunk Size**: 400 characters
*   **Chunk Overlap**: 50 characters

## Environment & Dependencies
This database was generated using **Python 3.11**.
**Critical Note**: The embedding and vector storage libraries may not be compatible with Python 3.14+. Please use Python 3.10-3.12.

### Key Versions
*   `chromadb==1.3.5`
*   `langchain==1.1.0` (and `langchain-community`)
*   `sentence-transformers==5.1.2`
*   `pypdf==6.4.0`

## How to Load & Query
To use this vector database in another agent or script, ensure you have the dependencies installed and use the following code:

```python
import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Path to the chroma_db directory
db_path = os.path.join(os.path.dirname(__file__), "chroma_db")

# 1. Initialize Embedding Model (Must match the one used for ingestion)
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 2. Load the VectorDB
vectorstore = Chroma(
    persist_directory=db_path,
    embedding_function=embedding_model
)

# 3. Query
query = "What is the policy on data retention?"
docs = vectorstore.similarity_search(query, k=3)

for doc in docs:
    print(f"--- Source: {doc.metadata.get('source', 'Unknown')} ---")
    print(doc.page_content)
    print("\n")
```

## Re-running Ingestion
If you need to rebuild the database:
1.  Ensure Python 3.11 is installed.
2.  Install dependencies: `pip install -r requirements.txt` (or use `uv`).
3.  Run: `python ingest_pdfs.py`
