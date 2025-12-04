"""
Vector Database Search Tool for ARCA Agent 1
This tool allows the Policy Researcher agent to search the policies_vff vector database.
"""

import os
import sys
from typing import List, Dict, Optional, Any
from crewai.tools import tool
import logging

logger = logging.getLogger(__name__)

# Add parent directory to path to import arca_db_interface
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'policies_vff'))

try:
    from arca_db_interface import ARCADatabase
except ImportError:
    # Fallback: direct import
    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import HuggingFaceEmbeddings
    ARCADatabase = None


class VectorDBSearchTool:
    """
    Custom tool for searching the policy vector database.
    Only Agent 1 (Policy Researcher) should use this tool.
    
    This class provides the database interface and search functionality.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the vector DB search tool."""
        if db_path is None:
            # Default path relative to this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(current_dir, '..', '..', 'policies_vff')
            db_path = os.path.normpath(db_path)
        
        self.db_path = db_path
        self.db = None
        self.name = "vector_db_search"
        self.description = """
        Search the company's internal policy database for relevant policies.
        
        Input: A regulation text or compliance question (string)
        Output: Top 5 most relevant internal policies with their content and metadata
        
        Use this tool when you need to find company policies related to a new regulation.
        The tool returns policies ranked by relevance with their source documents.
        """
        
        # Initialize database
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize the vector database connection."""
        try:
            if ARCADatabase:
                self.db = ARCADatabase(self.db_path)
                print(f"✓ Vector DB loaded from: {self.db_path}")
            else:
                # Fallback to direct ChromaDB
                print("Using fallback ChromaDB connection...")
                embedding_model = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2"
                )
                from langchain_community.vectorstores import Chroma
                self.db = Chroma(
                    persist_directory=self.db_path,
                    embedding_function=embedding_model
                )
                print(f"✓ Vector DB loaded (fallback) from: {self.db_path}")
        except Exception as e:
            print(f"⚠️ Error loading vector database: {e}")
            self.db = None
    
    def _run(self, query: str) -> str:
        """
        Execute the search query against the vector database.
        
        Args:
            query: The regulation text or search query
            
        Returns:
            Formatted string with top 5 relevant policies
        """
        if not self.db:
            return "Error: Vector database not initialized. Please check the database path."
        
        try:
            # Search for top 5 relevant policies
            if hasattr(self.db, 'retrieve_with_scores'):
                # Using ARCADatabase interface
                policies = self.db.retrieve_with_scores(query, k=5)
            else:
                # Using direct ChromaDB
                docs = self.db.similarity_search_with_score(query, k=5)
                policies = [
                    {
                        "content": doc.page_content,
                        "source": doc.metadata.get("source", "Unknown"),
                        "chunk_index": doc.metadata.get("chunk_index", 0),
                        "total_chunks": doc.metadata.get("total_chunks", 0),
                        "similarity_score": float(score)
                    }
                    for doc, score in docs
                ]
            
            # Format results for the agent
            result = self._format_results(policies)
            return result
            
        except Exception as e:
            return f"Error searching vector database: {str(e)}"
    
    async def _arun(self, query: str) -> str:
        """Async version of _run (not implemented, falls back to sync)."""
        return self._run(query)
    
    def _format_results(self, policies: List[Dict]) -> str:
        """
        Format the search results for the agent.
        
        Args:
            policies: List of policy dictionaries
            
        Returns:
            Formatted string with all policy information
        """
        if not policies:
            return "No relevant policies found in the database."
        
        result = f"Found {len(policies)} relevant internal policies:\n\n"
        result += "=" * 80 + "\n\n"
        
        for i, policy in enumerate(policies, 1):
            result += f"POLICY {i}\n"
            result += "-" * 80 + "\n"
            result += f"Source Document: {policy['source']}\n"
            result += f"Section: {policy['chunk_index'] + 1} of {policy['total_chunks']}\n"
            
            if 'similarity_score' in policy:
                relevance = "High" if policy['similarity_score'] < 0.3 else "Medium" if policy['similarity_score'] < 0.6 else "Low"
                result += f"Relevance: {relevance} (score: {policy['similarity_score']:.4f})\n"
            
            result += f"\nPolicy Content:\n"
            result += policy['content']
            result += "\n\n" + "=" * 80 + "\n\n"
        
        return result


# Convenience function for testing
def test_vector_db_tool():
    """Test the vector DB search tool."""
    print("Testing Vector DB Search Tool")
    print("=" * 80)
    
    tool = VectorDBSearchTool()
    
    test_query = "Data must be encrypted and retained for maximum 2 years"
    print(f"\nTest Query: {test_query}\n")
    
    result = tool._run(test_query)
    print(result)


if __name__ == "__main__":
    test_vector_db_tool()
