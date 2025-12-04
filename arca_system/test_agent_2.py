"""
Test Agent 2: Compliance Auditor
Comprehensive test suite for the Compliance Auditor agent.

This module tests:
1. Agent creation with various configurations
2. Task creation and execution
3. Output parsing and validation
4. Error handling and edge cases
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crewai import Crew, Process
from agents.compliance_auditor import (
    create_compliance_auditor, 
    create_compliance_audit_task, 
    parse_auditor_output,
    format_audit_report,
    get_highest_severity_conflict,
    get_conflicts_by_severity,
    ComplianceConfig
)


def test_agent_2_basic():
    """Test Agent 2 with simulated input."""
    
    print("=" * 80)
    print("ARCA SYSTEM - AGENT 2 BASIC TEST")
    print("Compliance Auditor Agent")
    print("=" * 80)
    print()
    
    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        logger.error("⚠️  GOOGLE_API_KEY not found in environment variables")
        logger.info("Set your Gemini API key to run tests:")
        logger.info("  1. Create a .env file in the arca_system directory")
        logger.info("  2. Add: GOOGLE_API_KEY='your-api-key-here'")
        logger.info("  3. Get a free API key from: https://makersuite.google.com/app/apikey")
        return None

    # Simulate Agent 1 Output (Policy Researcher)
    agent1_output = """
KEY POINTS FROM NEW REGULATION:
- Data retention period must not exceed 24 months from the date of collection.
- All personal data must be encrypted using AES-256 encryption at rest and in transit.
- Data breach incidents must be reported to authorities within 24 hours of detection.
- Automated data deletion processes must be implemented.

RELEVANT INTERNAL POLICIES:
Found 3 relevant internal policies:

POLICY 1
Source Document: 01_MA_Data_Retention_Policy.pdf
Section: 4 of 8
Relevance: High (score: 0.6774)

Policy Content:
"Personal data may be retained for up to 36 months from collection date for business purposes.
Data shall be reviewed annually for continued necessity.
Encryption shall be implemented where feasible using standard industry protocols (AES-128 minimum)."

POLICY 2
Source Document: 05_MA_Incident_Response.pdf
Section: 2 of 5
Relevance: Medium (score: 0.55)

Policy Content:
"In the event of a confirmed data breach, the Security Officer must be notified immediately.
External authorities shall be notified within 72 hours of breach confirmation, in accordance with GDPR."

POLICY 3
Source Document: 02_MA_IT_Security_Standards.pdf
Section: 3 of 10
Relevance: Medium (score: 0.45)

Policy Content:
"Manual deletion of data is performed during the annual audit cycle.
Automated deletion scripts are currently in pilot phase and not yet mandatory."
"""

    print("✓ Simulated Input from Agent 1")
    print()

    # Test 1: Agent Creation with default config
    print("-" * 80)
    print("TEST 1: Creating Compliance Auditor Agent (Default Config)")
    print("-" * 80)
    try:
        agent = create_compliance_auditor()
        logger.info(f"✓ Agent created: {agent.role}")
        logger.info(f"  Goal: {agent.goal[:60]}...")
        logger.info(f"  Tools: {len(agent.tools)} available")
        print()
    except Exception as e:
        logger.error(f"✗ Failed to create agent: {e}")
        return None

    # Test 2: Agent Creation with custom config
    print("-" * 80)
    print("TEST 2: Creating Agent with Custom Config")
    print("-" * 80)
    try:
        custom_config = ComplianceConfig(
            temperature=0.2,
            max_iterations=4
        )
        agent_custom = create_compliance_auditor(config=custom_config)
        logger.info(f"✓ Agent created with custom config")
        logger.info(f"  Temperature: {custom_config.temperature}")
        logger.info(f"  Max iterations: {custom_config.max_iterations}")
        print()
    except Exception as e:
        logger.error(f"✗ Failed with custom config: {e}")
        return None

    # Test 3: Task Creation
    print("-" * 80)
    print("TEST 3: Creating Audit Task")
    print("-" * 80)
    try:
        task = create_compliance_audit_task(agent, agent1_output)
        logger.info("✓ Task created successfully")
        logger.info(f"  Expected output length: {len(task.expected_output)} chars")
        print()
    except Exception as e:
        logger.error(f"✗ Failed to create task: {e}")
        return None

    # Test 4: Execute with Crew
    print("-" * 80)
    print("TEST 4: Executing Agent 2 with Crew")
    print("-" * 80)
    try:
        crew = Crew(
            agents=[agent],
            tasks=[task],
            verbose=True,
            process=Process.sequential
        )
        
        logger.info("Executing crew...")
        result = crew.kickoff()
        
        logger.info("✓ Crew execution completed")
        print()
        return result
        
    except Exception as e:
        logger.error(f"✗ Crew execution failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_parsing(agent_output: str):
    """Test output parsing with various scenarios."""
    
    print("=" * 80)
    print("TEST 5: Parsing Agent Output")
    print("=" * 80)
    print()
    
    if not agent_output:
        logger.warning("⚠️  No agent output to parse (agent execution may have failed)")
        return None
    
    try:
        logger.info("Parsing audit output...")
        result = parse_auditor_output(str(agent_output))
        
        logger.info(f"✓ Output parsed successfully")
        logger.info(f"  Success: {result.success}")
        logger.info(f"  Total conflicts: {result.summary['total']}")
        logger.info(f"    - HIGH: {result.summary['high']}")
        logger.info(f"    - MEDIUM: {result.summary['medium']}")
        logger.info(f"    - LOW: {result.summary['low']}")
        
        if result.parsing_errors:
            logger.warning(f"  Parsing notes: {len(result.parsing_errors)} warnings")
            for err in result.parsing_errors:
                logger.warning(f"    - {err}")
        
        print()
        return result
        
    except Exception as e:
        logger.error(f"✗ Parsing failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_utility_functions(audit_result):
    """Test utility functions for result analysis."""
    
    if not audit_result:
        logger.warning("⚠️  No audit result available")
        return
    
    print("=" * 80)
    print("TEST 6: Utility Functions")
    print("=" * 80)
    print()
    
    # Test highest severity conflict
    try:
        highest = get_highest_severity_conflict(audit_result)
        if highest:
            logger.info(f"✓ Highest severity conflict: {highest.severity}")
            logger.info(f"  Nature: {highest.nature}")
        else:
            logger.info("✓ No conflicts found (all compliant)")
        print()
    except Exception as e:
        logger.error(f"✗ Failed to get highest severity: {e}")
    
    # Test get conflicts by severity
    try:
        for severity in ['HIGH', 'MEDIUM', 'LOW']:
            conflicts = get_conflicts_by_severity(audit_result, severity)
            if conflicts:
                logger.info(f"✓ {severity} severity conflicts: {len(conflicts)}")
        print()
    except Exception as e:
        logger.error(f"✗ Failed to filter by severity: {e}")
    
    # Test report formatting
    try:
        report = format_audit_report(audit_result)
        logger.info("✓ Report formatted successfully")
        print()
        print(report)
    except Exception as e:
        logger.error(f"✗ Failed to format report: {e}")


def test_error_handling():
    """Test error handling for invalid inputs."""
    
    print("=" * 80)
    print("TEST 7: Error Handling")
    print("=" * 80)
    print()
    
    # Test empty input
    try:
        logger.info("Testing empty input handling...")
        result = parse_auditor_output("")
        if not result.success:
            logger.info("✓ Empty input handled correctly")
        print()
    except Exception as e:
        logger.error(f"✗ Empty input error: {e}")
    
    # Test invalid task input
    if os.getenv("GOOGLE_API_KEY"):
        try:
            logger.info("Testing invalid task input...")
            agent = create_compliance_auditor()
            task = create_compliance_audit_task(agent, "")
            logger.warning("⚠️  Empty input should have raised an error")
        except ValueError as e:
            logger.info(f"✓ Invalid input rejected: {str(e)[:60]}...")
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
        print()


def main():
    """Run all tests."""
    
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "ARCA SYSTEM - AGENT 2 TEST SUITE" + " " * 26 + "║")
    print("║" + " " * 25 + "Compliance Auditor Agent" + " " * 29 + "║")
    print("╚" + "=" * 78 + "╝")
    print()
    
    # Run tests
    agent_output = test_agent_2_basic()
    
    if agent_output:
        parsed_result = test_parsing(agent_output)
        
        if parsed_result:
            test_utility_functions(parsed_result)
    
    test_error_handling()
    
    print()
    print("=" * 80)
    print("TEST SUITE COMPLETED")
    print("=" * 80)
    print()


if __name__ == "__main__":
    main()
