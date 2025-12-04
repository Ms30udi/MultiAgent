"""
Test Agent 1: Policy Researcher with Data Retention Query
This script tests the Policy Researcher agent with a data retention policy query.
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


def test_data_retention_policy():
    """Test Agent 1 with a data retention policy regulation."""
    
    print("=" * 80)
    print("ARCA SYSTEM - DATA RETENTION POLICY ANALYSIS")
    print("Policy Researcher Agent")
    print("=" * 80)
    print()
    
    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        print("⚠️  WARNING: GOOGLE_API_KEY not found in environment variables")
        print("Please set your Gemini API key:")
        print("  1. Create a .env file in the arca_system directory")
        print("  2. Add: GOOGLE_API_KEY='your-api-key-here'")
        print("  3. Get a free API key from: https://makersuite.google.com/app/apikey")
        print()
        print("Continuing with tool test only...")
        print()
        
        # Test just the tool
        print("Testing Vector DB Search Tool with 'Data retention policy' query...")
        tool = VectorDBSearchTool()
        test_query = "data retention policy"
        result = tool._run(test_query)
        print(result)
        return
    
    # Data retention policy regulation
    regulation_text = """
    New Data Retention Policy Regulation 2025:
    
    1. All personal data must be retained for a minimum of 12 months and maximum of 36 months 
       from the date of collection, unless otherwise required by law.
    
    2. Data retention periods must be clearly documented and communicated to data subjects 
       at the time of collection.
    
    3. Organizations must implement automated data deletion processes to ensure data is 
       removed at the end of the retention period.
    
    4. Backup and archived data must follow the same retention policies as active data.
    
    5. Data retention logs must be maintained for audit purposes for a minimum of 5 years.
    
    6. Special categories of personal data (health, financial) require enhanced retention 
       controls and must be reviewed annually.
    
    7. Data subjects have the right to request early deletion of their data, subject to 
       legal and contractual obligations.
    
    8. Organizations must conduct annual reviews of their data retention policies and 
       update them as necessary to comply with changing regulations.
    """
    
    print("Regulation to analyze:")
    print("-" * 80)
    print(regulation_text)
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
    print("EXECUTING AGENT 1 - DATA RETENTION POLICY ANALYSIS")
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
    test_data_retention_policy()
