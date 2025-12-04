"""
Test Agent 1: Policy Researcher
This script tests the Policy Researcher agent with a sample regulation.
"""

import os
import sys
from dotenv import load_dotenv

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crewai import Crew
from agents.policy_researcher import create_policy_researcher, create_policy_research_task, parse_researcher_output
from tools.vector_db_tool import VectorDBSearchTool


def test_agent_1():
    """Test Agent 1 with a sample regulation."""
    
    print("=" * 80)
    print("ARCA SYSTEM - AGENT 1 TEST")
    print("Policy Researcher Agent")
    print("=" * 80)
    print()
    
    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        print("⚠️  WARNING: GOOGLE_API_KEY not found in environment variables")
        print("Please set your Gemini API key:")
        print("  export GOOGLE_API_KEY='your-api-key-here'")
        print()
        print("Continuing with tool test only...")
        print()
        
        # Test just the tool
        print("Testing Vector DB Search Tool...")
        tool = VectorDBSearchTool()
        test_query = "data encryption and retention requirements"
        result = tool._run(test_query)
        print(result)
        return
    
    # Load test regulation
    regulation_file = os.path.join(
        os.path.dirname(__file__), 
        'test_regulations', 
        'sample_regulation.txt'
    )
    
    if os.path.exists(regulation_file):
        with open(regulation_file, 'r', encoding='utf-8') as f:
            regulation_text = f.read()
        print("✓ Loaded test regulation from file")
    else:
        # Fallback regulation
        regulation_text = """
        New Data Protection Regulation 2025:
        
        1. All personal data must be encrypted using AES-256 encryption at rest and in transit.
        2. Data retention period must not exceed 24 months from the date of collection.
        3. Access logs must be maintained for a minimum of 12 months.
        4. All employees handling personal data must complete security training within 7 days of onboarding.
        5. Data breach incidents must be reported to authorities within 24 hours of detection.
        """
        print("✓ Using fallback test regulation")
    
    print()
    print("Regulation to analyze:")
    print("-" * 80)
    print(regulation_text[:300] + "..." if len(regulation_text) > 300 else regulation_text)
    print("-" * 80)
    print()
    
    # Create the vector DB tool
    print("Initializing Vector DB Search Tool...")
    vector_db_tool = VectorDBSearchTool()
    print()
    
    # Create Agent 1
    print("Creating Policy Researcher Agent...")
    agent = create_policy_researcher(vector_db_tool)
    print(f"✓ Agent created: {agent.role}")
    print(f"  Goal: {agent.goal[:80]}...")
    print(f"  Tools: {[tool.name for tool in agent.tools]}")
    print()
    
    # Create task
    print("Creating research task...")
    task = create_policy_research_task(agent, regulation_text)
    print("✓ Task created")
    print()
    
    # Create crew with just Agent 1
    print("Creating crew...")
    crew = Crew(
        agents=[agent],
        tasks=[task],
        verbose=True
    )
    print("✓ Crew created")
    print()
    
    # Execute
    print("=" * 80)
    print("EXECUTING AGENT 1")
    print("=" * 80)
    print()
    
    try:
        result = crew.kickoff()
        
        print()
        print("=" * 80)
        print("AGENT 1 OUTPUT")
        print("=" * 80)
        print()
        print(result)
        print()
        
        # Parse output
        print("=" * 80)
        print("PARSED OUTPUT")
        print("=" * 80)
        print()
        
        parsed = parse_researcher_output(str(result))
        
        if parsed["success"]:
            print("✓ Output parsed successfully")
            print()
            print("Key Points Extracted:")
            for i, kp in enumerate(parsed["keypoints"], 1):
                print(f"  {i}. {kp}")
            print()
            print(f"Policies Retrieved: {len(parsed['policies_raw'].split('POLICY')) - 1} policies found")
        else:
            print("⚠️  Could not parse output in expected format")
            print("Raw output available in parsed['policies_raw']")
        
        print()
        print("=" * 80)
        print("TEST COMPLETED SUCCESSFULLY")
        print("=" * 80)
        
        return result, parsed
        
    except Exception as e:
        print()
        print("=" * 80)
        print("ERROR DURING EXECUTION")
        print("=" * 80)
        print(f"Error: {str(e)}")
        print()
        import traceback
        traceback.print_exc()
        return None, None


if __name__ == "__main__":
    test_agent_1()
