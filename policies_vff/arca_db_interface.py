"""
ARCA Policy Database Interface
Simple, framework-agnostic interface for the policies_vff vector database.

Usage:
    from arca_db_interface import ARCADatabase
    
    db = ARCADatabase()
    policies = db.retrieve("new regulation text", k=5)
"""

import os
import sys
from typing import List, Dict, Optional, Tuple

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

try:
    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import HuggingFaceEmbeddings
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("Warning: langchain-community not installed. Install with: pip install langchain-community sentence-transformers")


class ARCADatabase:
    """
    Simple interface for ARCA multi-agent system to query the policy database.
    
    This class provides a clean API for retrieving relevant policies
    given a regulation text or compliance question.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the ARCA database interface.
        
        Args:
            db_path: Path to the policies_vff directory. 
                    If None, uses the current directory.
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "Required packages not installed. "
                "Run: pip install langchain-community chromadb sentence-transformers"
            )
        
        self.db_path = db_path or os.path.dirname(os.path.abspath(__file__))
        self.embedding_model = None
        self.vectorstore = None
        self._load_database()
    
    def _load_database(self):
        """Load the vector database and embedding model."""
        print(f"Loading ARCA Policy Database from: {self.db_path}")
        
        # Load embedding model (must match the one used during ingestion)
        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Load vector database
        self.vectorstore = Chroma(
            persist_directory=self.db_path,
            embedding_function=self.embedding_model
        )
        
        print("✓ Database loaded successfully")
    
    def retrieve(
        self, 
        regulation_text: str, 
        k: int = 5
    ) -> List[Dict[str, any]]:
        """
        Retrieve the top k most relevant policies for a given regulation.
        
        This is the main method for Agent 1 in the ARCA system.
        
        Args:
            regulation_text: The new regulation text to analyze
            k: Number of relevant policies to retrieve (default: 5)
        
        Returns:
            List of dictionaries containing:
                - content: The policy text
                - source: Source document name
                - chunk_index: Position of this chunk in the source
                - total_chunks: Total chunks from this source
        
        Example:
            >>> db = ARCADatabase()
            >>> policies = db.retrieve("Data must be deleted after 2 years", k=5)
            >>> for policy in policies:
            ...     print(f"Source: {policy['source']}")
            ...     print(f"Content: {policy['content'][:100]}...")
        """
        docs = self.vectorstore.similarity_search(regulation_text, k=k)
        
        return [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source", "Unknown"),
                "chunk_index": doc.metadata.get("chunk_index", 0),
                "total_chunks": doc.metadata.get("total_chunks", 0)
            }
            for doc in docs
        ]
    
    def retrieve_with_scores(
        self, 
        regulation_text: str, 
        k: int = 5
    ) -> List[Dict[str, any]]:
        """
        Retrieve policies with similarity scores.
        
        Useful for filtering by relevance threshold or ranking policies.
        
        Args:
            regulation_text: The new regulation text to analyze
            k: Number of relevant policies to retrieve
        
        Returns:
            List of dictionaries containing policy data + similarity_score
            Lower scores = more similar (distance metric)
        
        Example:
            >>> db = ARCADatabase()
            >>> policies = db.retrieve_with_scores("GDPR compliance", k=5)
            >>> for policy in policies:
            ...     if policy['similarity_score'] < 0.5:  # Very relevant
            ...         print(f"High relevance: {policy['source']}")
        """
        docs_with_scores = self.vectorstore.similarity_search_with_score(
            regulation_text, k=k
        )
        
        return [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source", "Unknown"),
                "chunk_index": doc.metadata.get("chunk_index", 0),
                "total_chunks": doc.metadata.get("total_chunks", 0),
                "similarity_score": float(score)
            }
            for doc, score in docs_with_scores
        ]
    
    def format_for_llm(
        self, 
        policies: List[Dict[str, any]]
    ) -> str:
        """
        Format retrieved policies for LLM consumption.
        
        Useful for Agent 2 (Gap Analyzer) to send to LLM.
        
        Args:
            policies: List of policies from retrieve() or retrieve_with_scores()
        
        Returns:
            Formatted string ready for LLM prompt
        
        Example:
            >>> db = ARCADatabase()
            >>> policies = db.retrieve("data retention", k=3)
            >>> context = db.format_for_llm(policies)
            >>> prompt = f"Regulation: {{reg}}\\n\\nPolicies:\\n{context}\\n\\nGaps:"
        """
        formatted = "=== CURRENT COMPANY POLICIES ===\n\n"
        
        for i, policy in enumerate(policies, 1):
            formatted += f"--- Policy {i} ---\n"
            formatted += f"Source: {policy['source']}\n"
            formatted += f"Section: {policy['chunk_index'] + 1} of {policy['total_chunks']}\n"
            
            if 'similarity_score' in policy:
                formatted += f"Relevance: {policy['similarity_score']:.4f}\n"
            
            formatted += f"\nContent:\n{policy['content']}\n\n"
        
        return formatted
    
    def get_database_stats(self) -> Dict[str, any]:
        """
        Get statistics about the database.
        
        Returns:
            Dictionary with database statistics
        """
        collection = self.vectorstore._collection
        total_chunks = collection.count()
        
        # Get unique sources
        results = collection.get(include=['metadatas'])
        sources = set(meta.get('source', 'Unknown') for meta in results['metadatas'])
        
        return {
            "total_chunks": total_chunks,
            "total_sources": len(sources),
            "sources": sorted(list(sources)),
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "embedding_dimension": 384,
            "database_path": self.db_path
        }
    
    def search_by_source(
        self, 
        source_name: str, 
        regulation_text: str, 
        k: int = 3
    ) -> List[Dict[str, any]]:
        """
        Search for relevant chunks from a specific policy document.
        
        Useful when you want to check a specific policy against a regulation.
        
        Args:
            source_name: Name of the policy document (e.g., "06_MA_Onboarding_Offboarding_Procedure.pdf")
            regulation_text: The regulation text
            k: Number of chunks to retrieve
        
        Returns:
            List of relevant chunks from the specified source only
        """
        # First, get all chunks from this source
        collection = self.vectorstore._collection
        all_results = collection.get(include=['documents', 'metadatas'])
        
        # Filter by source
        source_docs = [
            (doc, meta) 
            for doc, meta in zip(all_results['documents'], all_results['metadatas'])
            if meta.get('source') == source_name
        ]
        
        if not source_docs:
            return []
        
        # Now search within these documents
        docs = self.vectorstore.similarity_search(regulation_text, k=len(source_docs))
        
        # Filter to only include the specified source
        filtered = [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source"),
                "chunk_index": doc.metadata.get("chunk_index"),
                "total_chunks": doc.metadata.get("total_chunks")
            }
            for doc in docs
            if doc.metadata.get("source") == source_name
        ]
        
        return filtered[:k]


# Convenience functions for quick usage

def quick_retrieve(regulation_text: str, k: int = 5, db_path: Optional[str] = None) -> List[Dict]:
    """
    Quick one-liner to retrieve policies.
    
    Example:
        >>> from arca_db_interface import quick_retrieve
        >>> policies = quick_retrieve("data retention requirements")
    """
    db = ARCADatabase(db_path)
    return db.retrieve(regulation_text, k)


def quick_format(regulation_text: str, k: int = 5, db_path: Optional[str] = None) -> str:
    """
    Quick one-liner to get formatted context for LLM.
    
    Example:
        >>> from arca_db_interface import quick_format
        >>> context = quick_format("GDPR compliance")
        >>> # Send context to your LLM
    """
    db = ARCADatabase(db_path)
    policies = db.retrieve(regulation_text, k)
    return db.format_for_llm(policies)


# Example usage
if __name__ == "__main__":
    print("=" * 80)
    print("ARCA Policy Database Interface - Demo")
    print("=" * 80)
    print()
    
    # Initialize database
    db = ARCADatabase()
    
    # Get stats
    print("Database Statistics:")
    stats = db.get_database_stats()
    for key, value in stats.items():
        if key != "sources":
            print(f"  {key}: {value}")
    print()
    
    # Example query
    regulation = "New employees must complete security training within 7 days of onboarding"
    
    print(f"Example Query: '{regulation}'")
    print()
    
    # Retrieve policies
    policies = db.retrieve_with_scores(regulation, k=3)
    
    print(f"Retrieved {len(policies)} relevant policies:")
    print()
    
    for i, policy in enumerate(policies, 1):
        print(f"--- Policy {i} ---")
        print(f"Source: {policy['source']}")
        print(f"Relevance Score: {policy['similarity_score']:.4f}")
        print(f"Content Preview: {policy['content'][:150]}...")
        print()
    
    # Format for LLM
    print("=" * 80)
    print("Formatted for LLM:")
    print("=" * 80)
    context = db.format_for_llm(policies)
    print(context[:500] + "...")
