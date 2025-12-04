"""
Integration Test: Complete ARCA Workflow (Agent 1 + Agent 2)
Tests the complete multi-agent compliance analysis system.

This module demonstrates:
1. Agent 1 analyzing new regulation and searching policies
2. Agent 2 performing compliance audit on Agent 1 output
3. Full workflow from regulation to audit report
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
from agents.policy_researcher import (
    create_policy_researcher,
    create_policy_research_task,
    parse_researcher_output
)
from agents.compliance_auditor import (
    create_compliance_auditor,
    create_compliance_audit_task,
    parse_auditor_output,
    format_audit_report
)
from tools.vector_db_tool import VectorDBSearchTool


class ARCAWorkflow:
    """Complete ARCA compliance analysis workflow."""
    
    def __init__(self):
        """Initialize the workflow."""
        self.regulation_text = None
        self.agent1_output = None
        self.agent2_output = None
        self.parsed_agent1 = None
        self.parsed_agent2 = None
    
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are met."""
        logger.info("Checking prerequisites...")
        
        if not os.getenv("GOOGLE_API_KEY"):
            logger.error("❌ GOOGLE_API_KEY not found in environment variables")
            return False
        
        logger.info("✓ GOOGLE_API_KEY found")
        return True
    
    def load_test_regulation(self) -> str:
        """Load a test regulation for analysis."""
        regulation = """
        New Data Protection & Retention Regulation 2025:
        
        1. DATA RETENTION:
           - All personal data must be retained for a maximum of 24 months from collection date
           - Data retention periods must be documented and communicated to data subjects
           - Automated data deletion processes must be implemented
           - Backup and archived data must follow the same retention policies
        
        2. DATA ENCRYPTION:
           - All personal data must be encrypted using AES-256 encryption
           - Encryption required both at rest and in transit
           - Encryption keys must be rotated annually
        
        3. BREACH NOTIFICATION:
           - Data breach incidents must be reported to authorities within 24 hours of detection
           - Affected individuals must be notified within 72 hours
           - Incident records must be maintained for at least 5 years
        
        4. ACCESS CONTROL:
           - All employees handling personal data must complete security training
           - Access to data must be logged and monitored
           - Periodic access reviews (quarterly minimum) are mandatory
        
        5. THIRD-PARTY MANAGEMENT:
           - All third-party vendors must sign data processing agreements
           - Vendors must be assessed annually for compliance
           - Data sharing must be documented and authorized
        """
        
        self.regulation_text = regulation
        logger.info("✓ Test regulation loaded")
        return regulation
    
    def run_agent1(self) -> bool:
        """Run Agent 1 (Policy Researcher)."""
        logger.info("=" * 80)
        logger.info("PHASE 1: POLICY RESEARCHER AGENT")
        logger.info("=" * 80)
        
        try:
            logger.info("Initializing Vector DB tool...")
            vector_db_tool = VectorDBSearchTool()
            logger.info("✓ Vector DB tool initialized")
            
            logger.info("Creating Policy Researcher agent...")
            agent1 = create_policy_researcher(vector_db_tool)
            logger.info("✓ Agent 1 created")
            
            logger.info("Creating research task...")
            task1 = create_policy_research_task(agent1, self.regulation_text)
            logger.info("✓ Task created")
            
            logger.info("Executing Agent 1 with Crew...")
            crew1 = Crew(
                agents=[agent1],
                tasks=[task1],
                verbose=False
            )
            
            self.agent1_output = crew1.kickoff()
            logger.info("✓ Agent 1 execution completed")
            
            # Parse Agent 1 output
            logger.info("Parsing Agent 1 output...")
            self.parsed_agent1 = parse_researcher_output(str(self.agent1_output))
            
            if self.parsed_agent1["success"]:
                logger.info(f"✓ Successfully extracted {len(self.parsed_agent1['keypoints'])} key points")
                logger.info("Key Points Identified:")
                for i, kp in enumerate(self.parsed_agent1["keypoints"], 1):
                    logger.info(f"  {i}. {kp[:70]}...")
            else:
                logger.warning("⚠️  Could not parse Agent 1 output completely")
            
            logger.info("")
            return True
            
        except Exception as e:
            logger.error(f"❌ Agent 1 failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_agent2(self) -> bool:
        """Run Agent 2 (Compliance Auditor)."""
        logger.info("=" * 80)
        logger.info("PHASE 2: COMPLIANCE AUDITOR AGENT")
        logger.info("=" * 80)
        
        if not self.agent1_output:
            logger.error("❌ No Agent 1 output available")
            return False
        
        try:
            logger.info("Creating Compliance Auditor agent...")
            agent2 = create_compliance_auditor()
            logger.info("✓ Agent 2 created")
            
            logger.info("Creating audit task...")
            task2 = create_compliance_audit_task(agent2, str(self.agent1_output))
            logger.info("✓ Task created")
            
            logger.info("Executing Agent 2 with Crew...")
            crew2 = Crew(
                agents=[agent2],
                tasks=[task2],
                verbose=False
            )
            
            self.agent2_output = crew2.kickoff()
            logger.info("✓ Agent 2 execution completed")
            
            # Parse Agent 2 output
            logger.info("Parsing Agent 2 output...")
            self.parsed_agent2 = parse_auditor_output(str(self.agent2_output))
            
            logger.info(f"✓ Audit analysis completed")
            logger.info(f"  Total Conflicts: {self.parsed_agent2.summary['total']}")
            logger.info(f"    - HIGH severity: {self.parsed_agent2.summary['high']}")
            logger.info(f"    - MEDIUM severity: {self.parsed_agent2.summary['medium']}")
            logger.info(f"    - LOW severity: {self.parsed_agent2.summary['low']}")
            
            logger.info("")
            return True
            
        except Exception as e:
            logger.error(f"❌ Agent 2 failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def generate_report(self) -> str:
        """Generate final compliance report."""
        logger.info("=" * 80)
        logger.info("PHASE 3: REPORT GENERATION")
        logger.info("=" * 80)
        
        if not self.parsed_agent2:
            logger.error("❌ No audit results available")
            return None
        
        try:
            report = format_audit_report(self.parsed_agent2)
            logger.info("✓ Report generated successfully")
            logger.info("")
            return report
            
        except Exception as e:
            logger.error(f"❌ Report generation failed: {e}")
            return None
    
    def run_complete_workflow(self):
        """Run the complete ARCA workflow."""
        logger.info("\n")
        logger.info("╔" + "=" * 78 + "╗")
        logger.info("║" + " " * 15 + "ARCA SYSTEM - COMPLETE WORKFLOW TEST" + " " * 28 + "║")
        logger.info("║" + " " * 20 + "Multi-Agent Compliance Analysis" + " " * 28 + "║")
        logger.info("╚" + "=" * 78 + "╝")
        logger.info("")
        
        # Check prerequisites
        if not self.check_prerequisites():
            return False
        
        logger.info("")
        
        # Load regulation
        self.load_test_regulation()
        
        logger.info("")
        logger.info("Regulation Preview:")
        logger.info("-" * 80)
        logger.info(self.regulation_text[:400] + "...")
        logger.info("")
        
        # Run Agent 1
        if not self.run_agent1():
            return False
        
        # Run Agent 2
        if not self.run_agent2():
            return False
        
        # Generate Report
        report = self.generate_report()
        
        if report:
            logger.info("=" * 80)
            logger.info("FINAL COMPLIANCE AUDIT REPORT")
            logger.info("=" * 80)
            print(report)
            logger.info("")
        
        # Summary
        logger.info("=" * 80)
        logger.info("WORKFLOW COMPLETED SUCCESSFULLY")
        logger.info("=" * 80)
        logger.info("")
        logger.info("Summary:")
        logger.info(f"  - Regulation analyzed: {len(self.regulation_text)} characters")
        logger.info(f"  - Key points extracted: {len(self.parsed_agent1['keypoints'])}")
        logger.info(f"  - Conflicts identified: {self.parsed_agent2.summary['total']}")
        logger.info(f"  - Critical actions: {len(self.parsed_agent2.critical_actions)}")
        
        return True


def main():
    """Run the integration test."""
    workflow = ARCAWorkflow()
    success = workflow.run_complete_workflow()
    
    if success:
        logger.info("\n✓ Integration test passed")
        sys.exit(0)
    else:
        logger.info("\n✗ Integration test failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
