"""
Agent 1: Policy Researcher
Searches the vector database for relevant internal policies and extracts key points from new regulations.
"""

from crewai import Agent, Task
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from typing import Dict, List


def create_policy_researcher(vector_db_tool, llm=None) -> Agent:
    """
    Create the Policy Researcher agent.
    
    This agent:
    1. Receives a new regulation text
    2. Extracts key points from the regulation
    3. Searches the vector database for top 5 relevant policies
    4. Returns structured output with keypoints and policies
    
    Args:
        vector_db_tool: The VectorDBSearchTool instance
        llm: Optional LLM instance (defaults to Gemini Flash)
        
    Returns:
        CrewAI Agent configured as Policy Researcher
    """
    
    # Use provided LLM or default to Gemini Flash
    if llm is None:
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.3,  # Lower temperature for more focused analysis
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
    
    agent = Agent(
        role='Policy Researcher',
        goal='Find the most relevant internal company policies related to new regulations and extract key compliance points',
        backstory="""You are an expert policy researcher with deep knowledge of regulatory compliance.
        Your specialty is quickly identifying which internal company policies are affected by new regulations.
        
        You have access to a comprehensive database of company policies and can efficiently search through them.
        You are meticulous in extracting the exact key points from new regulations that need to be checked
        against existing policies.
        
        Your analysis is the foundation for the compliance audit process, so accuracy is critical.""",
        
        tools=[vector_db_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,  # Agent 1 works independently
        max_iter=5  # Limit iterations to prevent loops
    )
    
    return agent


def create_policy_research_task(agent: Agent, regulation_text: str) -> Task:
    """
    Create a task for the Policy Researcher agent.
    
    Args:
        agent: The Policy Researcher agent
        regulation_text: The new regulation text to analyze
        
    Returns:
        CrewAI Task configured for policy research
    """
    
    task = Task(
        description=f"""Analyze the following new regulation and find relevant internal policies:

NEW REGULATION:
{regulation_text}

Your task:
1. EXTRACT KEY POINTS: Carefully read the regulation and extract 3-5 key compliance requirements.
   Focus on specific, actionable requirements (e.g., "Data retention: maximum 24 months", 
   "Encryption: AES-256 required", etc.)

2. SEARCH POLICIES: Use the vector_db_search tool to find the top 5 most relevant internal 
   company policies related to these requirements.

3. OUTPUT FORMAT: Provide your findings in the following structured format:

---
KEY POINTS FROM NEW REGULATION:
- [Key point 1]
- [Key point 2]
- [Key point 3]
...

RELEVANT INTERNAL POLICIES:
[Paste the complete output from the vector_db_search tool here]
---

Important:
- Be precise and specific when extracting key points
- Use the vector_db_search tool with a clear query that captures the regulation's main topics
- Include ALL information returned by the vector_db_search tool
- Do not summarize or modify the policy content from the database
""",
        
        agent=agent,
        
        expected_output="""A structured report containing:
1. A bulleted list of 3-5 key compliance points from the new regulation
2. The complete search results showing the top 5 relevant internal policies with their:
   - Source document names
   - Relevance scores
   - Full policy content
   
The output should clearly separate the key points section from the policies section."""
    )
    
    return task


# Helper function to parse the agent's output
def parse_researcher_output(output: str) -> Dict[str, any]:
    """
    Parse the Policy Researcher's output into a structured format.
    
    Args:
        output: Raw output string from the agent
        
    Returns:
        Dictionary with 'keypoints' and 'policies' sections
    """
    result = {
        "keypoints": [],
        "policies_raw": "",
        "success": False
    }
    
    try:
        # Split by sections
        if "KEY POINTS FROM NEW REGULATION:" in output:
            parts = output.split("RELEVANT INTERNAL POLICIES:")
            
            if len(parts) >= 2:
                # Extract keypoints
                keypoints_section = parts[0].split("KEY POINTS FROM NEW REGULATION:")[1]
                keypoints = [
                    line.strip().lstrip('-').strip() 
                    for line in keypoints_section.split('\n') 
                    if line.strip() and line.strip().startswith('-')
                ]
                result["keypoints"] = keypoints
                
                # Extract policies
                result["policies_raw"] = parts[1].strip()
                result["success"] = True
        
        return result
        
    except Exception as e:
        print(f"Warning: Could not parse researcher output: {e}")
        result["policies_raw"] = output
        return result


# Test function
def test_policy_researcher():
    """Test the Policy Researcher agent."""
    from tools.vector_db_tool import VectorDBSearchTool
    
    print("=" * 80)
    print("Testing Policy Researcher Agent")
    print("=" * 80)
    
    # Create tool
    tool = VectorDBSearchTool()
    
    # Create agent
    agent = create_policy_researcher(tool)
    
    # Test regulation
    test_regulation = """
    New Data Protection Regulation 2025:
    
    1. All personal data must be encrypted using AES-256 encryption at rest and in transit.
    2. Data retention period must not exceed 24 months from the date of collection.
    3. Access logs must be maintained for a minimum of 12 months.
    4. All employees handling personal data must complete security training within 7 days of onboarding.
    5. Data breach incidents must be reported to authorities within 24 hours of detection.
    """
    
    # Create task
    task = create_policy_research_task(agent, test_regulation)
    
    print("\nAgent created successfully!")
    print(f"Role: {agent.role}")
    print(f"Goal: {agent.goal}")
    print(f"Tools: {[tool.name for tool in agent.tools]}")
    print("\nTask created successfully!")
    print(f"Expected output: {task.expected_output[:100]}...")
    
    return agent, task


if __name__ == "__main__":
    test_policy_researcher()
