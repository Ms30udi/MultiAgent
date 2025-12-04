"""
Agent 1: Policy Researcher
Searches the vector database for relevant internal policies and extracts key points from new regulations.
"""

from crewai import Agent, Task
from crewai.tools import tool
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
    
    # Get API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable not set")
    
    # Create ChatGoogleGenerativeAI directly
    try:
        llm_instance = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.3,
            google_api_key=api_key,
            convert_system_message_to_human=True
        )
    except Exception as e:
        raise ValueError(f"Failed to initialize LLM: {e}")
    
    # Create a CrewAI-compatible tool from the VectorDBSearchTool
    @tool("Search Policy Database")
    def search_policies(query: str) -> str:
        """
        Search the company's internal policy database for relevant policies.
        Input: A regulation text or compliance question
        Output: Top 5 most relevant internal policies with their content and metadata
        """
        return vector_db_tool._run(query)
    
    agent = Agent(
        role='Policy Researcher',
        goal='Find the most relevant internal company policies related to new regulations and extract key compliance points',
        backstory="""You are an expert policy researcher with deep knowledge of regulatory compliance.
        Your specialty is quickly identifying which internal company policies are affected by new regulations.
        
        You have access to a comprehensive database of company policies and can efficiently search through them.
        You are meticulous in extracting the exact key points from new regulations that need to be checked
        against existing policies.
        
        Your analysis is the foundation for the compliance audit process, so accuracy is critical.""",
        llm=llm_instance,  # Pass ChatGoogleGenerativeAI directly
        tools=[search_policies],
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
        regulation_text: The new regulation to analyze
        
    Returns:
        CrewAI Task for policy research
        
    Raises:
        ValueError: If regulation_text is empty
    """
    
    if not regulation_text or not isinstance(regulation_text, str):
        raise ValueError("regulation_text must be a non-empty string")
    
    # Validate minimum length
    if len(regulation_text.strip()) < 100:
        print("WARNING: regulation_text appears very short - may not contain enough content")
    
    task = Task(
        description=f"""Analyze the following new regulation and find the most relevant internal company policies.

NEW REGULATION:
{regulation_text}

YOUR TASK:

1. EXTRACT KEY REQUIREMENTS:
   Read through the regulation and identify the main requirements, rules, and constraints.
   List the key points that any company policy should address.
   
2. SEARCH THE POLICY DATABASE:
   Use the search tool to find the top 5 most relevant internal policies for this regulation.
   Search for policies related to:
   - Data protection
   - Retention periods  
   - Compliance procedures
   - Audit requirements
   - Employee training and awareness
   - Any other relevant policy areas mentioned in the regulation
   
3. ANALYSIS AND OUTPUT:
   For each regulation key point, note which company policies it relates to.
   List the top 5 most relevant policies with:
   - Policy name/document
   - Relevant excerpts
   - How it relates to the new regulation

Return your analysis in a clear, structured format that the Compliance Auditor agent can easily parse.""",
        
        agent=agent,
        
        expected_output="""A structured analysis containing:
1. Key points extracted from the new regulation
2. Top 5 most relevant internal policies found
3. For each policy:
   - Policy name/document title
   - Key relevant excerpts
   - How it relates to the regulation requirements
   
Format should be clear and ready for compliance auditing.""",
    )
    
    return task


def parse_researcher_output(output: str) -> Dict[str, any]:
    """
    Parse the Policy Researcher agent's output into structured format.
    
    Args:
        output: Raw output from the researcher agent
        
    Returns:
        Dictionary with extracted keypoints and policies
    """
    if not output or not isinstance(output, str):
        return {
            'keypoints': [],
            'policies': [],
            'raw_output': str(output),
            'success': False
        }
    
    result = {
        'keypoints': [],
        'policies': [],
        'raw_output': output,
        'success': True
    }
    
    try:
        # Extract keypoints (simple heuristic: numbered or bulleted lists)
        lines = output.split('\n')
        in_keypoints = False
        in_policies = False
        current_policy = {}
        
        for line in lines:
            line_lower = line.lower()
            
            # Detect sections
            if 'key point' in line_lower or 'requirement' in line_lower:
                in_keypoints = True
                in_policies = False
                continue
            elif 'relevant polic' in line_lower or 'policy' in line_lower:
                in_policies = True
                in_keypoints = False
                continue
            
            # Collect keypoints
            if in_keypoints and line.strip() and (line.strip()[0] in '-•*123456789'):
                result['keypoints'].append(line.strip().lstrip('-•*0123456789. '))
            
            # Collect policies
            if in_policies and line.strip():
                if ':' in line and len(line.split(':')[0]) < 50:
                    # Likely a policy name
                    if current_policy:
                        result['policies'].append(current_policy)
                    current_policy = {'name': line.split(':')[0].strip(), 'excerpt': ''}
                elif current_policy and line.strip():
                    current_policy['excerpt'] += ' ' + line.strip()
        
        if current_policy:
            result['policies'].append(current_policy)
        
        return result
        
    except Exception as e:
        result['success'] = False
        result['error'] = str(e)
        return result
