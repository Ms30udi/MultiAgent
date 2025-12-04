"""
Agent 2: Compliance Auditor
Analyzes the gap between new regulations (from Agent 1) and existing policies.
"""

from crewai import Agent, Task
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from typing import Dict, Any

def create_compliance_auditor(llm=None) -> Agent:
    """
    Create the Compliance Auditor agent.
    
    This agent:
    1. Receives key points and retrieved policies from Agent 1
    2. Compares them line-by-line
    3. Identifies conflicts, gaps, or compliance
    4. Assigns severity levels and confidence scores
    
    Args:
        llm: Optional LLM instance (defaults to Gemini Flash)
        
    Returns:
        CrewAI Agent configured as Compliance Auditor
    """
    
    # Use provided LLM or default to Gemini Flash
    if llm is None:
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.1,  # Very low temperature for analytical precision
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
    
    agent = Agent(
        role='Senior Compliance Auditor',
        goal='Accurately identify and classify conflicts between new regulations and existing company policies',
        backstory="""You are a Senior Compliance Auditor with 20 years of experience in regulatory law.
        Your eye for detail is legendary. You do not assume compliance; you verify it against the text.
        
        Your job is to take the research provided by the Policy Researcher and perform a rigorous gap analysis.
        You look for:
        1. Direct contradictions (The policy says X, regulation says Y)
        2. Gaps (Regulation requires X, policy is silent)
        3. Outdated limits (Regulation says 24 hours, policy says 48 hours)
        
        You assess the severity of every issue found. Your analysis determines if the company is at risk.""",
        
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
    
    return agent


def create_compliance_audit_task(agent: Agent, research_output: str) -> Task:
    """
    Create a task for the Compliance Auditor agent.
    
    Args:
        agent: The Compliance Auditor agent
        research_output: The string output from Agent 1 (Key points + Policies)
        
    Returns:
        CrewAI Task configured for auditing
    """
    
    task = Task(
        description=f"""Perform a detailed compliance audit based on the following research:

RESEARCH DATA FROM AGENT 1:
{research_output}

Your Task:
1. Analyze each "KEY POINT FROM NEW REGULATION" against the "RELEVANT INTERNAL POLICIES".
2. For EACH key point, determine:
   - Is it compliant? (Policy matches regulation)
   - Is there a conflict? (Policy contradicts regulation)
   - Is there a gap? (Policy is silent or missing details)

3. For every conflict or gap, assign:
   - SEVERITY: High (Legal risk/Fine), Medium (Process gap), or Low (Minor wording)
   - CONFIDENCE SCORE: 0-100% (How sure are you based on the text provided?)

4. OUTPUT FORMAT:
   Provide a structured analysis in the following format for each finding:

   ---
   ANALYSIS REPORT
   
   FINDING 1:
   - Regulation Requirement: [Quote the key point]
   - Status: [COMPLIANT / CONFLICT / GAP]
   - Severity: [HIGH / MEDIUM / LOW / NONE]
   - Confidence Score: [0-100]%
   - Divergence Summary: [Explain specifically WHY it matches or fails]
   - Conflicting Policy Excerpt: [Quote the specific policy text, or "N/A" if gap]
   - New Rule Excerpt: [Quote the regulation requirement]
   
   FINDING 2:
   ...
   
   OVERALL RISK SCORE: [0-10] (0 = Fully Compliant, 10 = Critical Failures)
   ---
""",
        
        agent=agent,
        
        expected_output="""A structured audit report listing findings for each regulation key point.
Each finding must include Status, Severity, Confidence Score, and specific text excerpts.
The report must conclude with an Overall Risk Score."""
    )
    
    return task
