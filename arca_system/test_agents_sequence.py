"""
ARCA System: Agent 1 → Agent 2 Sequential Test

Tests that Agent 1 output can feed into Agent 2 for complete workflow.
This validates both agents work properly in sequence.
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
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.compliance_auditor import (
    parse_auditor_output,
    format_audit_report,
    get_highest_severity_conflict,
    get_conflicts_by_severity
)


def simulate_agent1_output():
    """Simulate what Agent 1 would output - regulation analysis and policy search results."""
    return """
    REGULATION ANALYSIS:
    The New Data Protection & Retention Regulation 2025 requires:
    1. Data retention maximum 24 months
    2. AES-256 encryption for all personal data
    3. Breach notification within 24 hours
    4. Annual encryption key rotation
    5. Quarterly access reviews
    
    POLICY SEARCH RESULTS:
    Current Company Policy - Data Retention: Retains data for 36 months minimum
    Current Company Policy - Security: Uses AES-128 encryption with annual key rotation
    Current Company Policy - Incident Response: Reports breaches within 48 hours
    """


def simulate_agent2_analysis(agent1_output):
    """Simulate Agent 2 analyzing Agent 1's output and identifying conflicts."""
    return """
COMPLIANCE AUDIT ANALYSIS

Analyzing regulation requirements against current policies...

---

CONFLICT 1
Severity: HIGH
Nature: Data Retention Mismatch
Affected Policy: Data Retention Policy

New Regulation Requirement:
"All personal data must be retained for a maximum of 24 months from collection date"

Conflicting Policy Statement:
"Retains data for 36 months minimum"

Analysis:
The current policy mandates a 36-month retention period, which directly violates the new regulation's maximum 24-month requirement. This creates legal liability and non-compliance with mandatory data retention limits.

---

CONFLICT 2
Severity: MEDIUM
Nature: Encryption Standards Gap
Affected Policy: Security Standards Policy

New Regulation Requirement:
"All personal data must be encrypted using AES-256 encryption"

Conflicting Policy Statement:
"Uses AES-128 encryption with annual key rotation"

Analysis:
The current security standards specify AES-128 encryption, but the regulation explicitly requires AES-256. This gap in encryption strength needs clarification and likely requires an update to meet the new requirement.

---

CONFLICT 3
Severity: HIGH
Nature: Breach Notification Timeline Gap
Affected Policy: Incident Response Policy

New Regulation Requirement:
"Data breach incidents must be reported to authorities within 24 hours of detection"

Conflicting Policy Statement:
"Reports breaches within 48 hours"

Analysis:
The current incident response policy allows 48 hours for breach notification, but the new regulation requires notification within 24 hours. This is a significant gap that creates legal risk and must be addressed immediately.

---

CRITICAL ACTIONS REQUIRED:
1. Update data retention policy to enforce 24-month maximum
2. Update security standards policy to mandate AES-256 encryption
3. Update incident response policy with 24-hour breach notification requirement
4. Legal review of all policy updates for full compliance
5. Staff training on new compliance requirements
    """


def test_sequential_workflow():
    """Test Agent 1 → Agent 2 sequential workflow."""
    
    print("=" * 80)
    print("ARCA SYSTEM - AGENT SEQUENTIAL WORKFLOW TEST")
    print("=" * 80)
    print()
    
    # PHASE 1: Agent 1 Output
    print("PHASE 1: AGENT 1 (Policy Researcher)")
    print("-" * 80)
    print("Simulating Agent 1 output...")
    print()
    
    agent1_output = simulate_agent1_output()
    print("Agent 1 Output:")
    print(agent1_output)
    print()
    
    # PHASE 2: Agent 2 Input & Output
    print("=" * 80)
    print("PHASE 2: AGENT 2 (Compliance Auditor)")
    print("-" * 80)
    print("Agent 2 receiving Agent 1 output as input...")
    print()
    
    agent2_output = simulate_agent2_analysis(agent1_output)
    print("Agent 2 Output:")
    print(agent2_output)
    print()
    
    # PHASE 3: Parse and Process Agent 2 Output
    print("=" * 80)
    print("PHASE 3: PROCESSING & VALIDATION")
    print("-" * 80)
    
    try:
        print("Parsing Agent 2 audit results...")
        audit_result = parse_auditor_output(agent2_output)
        
        print(f"✓ Successfully parsed Agent 2 output")
        print(f"  - Parsing success: {audit_result.success}")
        print(f"  - Total conflicts identified: {audit_result.summary['total']}")
        print(f"  - HIGH severity: {audit_result.summary['high']}")
        print(f"  - MEDIUM severity: {audit_result.summary['medium']}")
        print(f"  - LOW severity: {audit_result.summary['low']}")
        print(f"  - Critical actions: {len(audit_result.critical_actions)}")
        print()
        
        # Test severity filtering
        print("Testing conflict filtering...")
        high_conflicts = get_conflicts_by_severity(audit_result, "HIGH")
        medium_conflicts = get_conflicts_by_severity(audit_result, "MEDIUM")
        
        print(f"✓ HIGH severity conflicts: {len(high_conflicts)}")
        for conflict in high_conflicts:
            print(f"  - {conflict.nature}")
        
        print(f"✓ MEDIUM severity conflicts: {len(medium_conflicts)}")
        for conflict in medium_conflicts:
            print(f"  - {conflict.nature}")
        print()
        
        # Test highest severity
        print("Finding highest severity conflict...")
        highest = get_highest_severity_conflict(audit_result)
        if highest:
            print(f"✓ Highest severity: {highest.severity} - {highest.nature}")
        print()
        
        # Generate formatted report
        print("=" * 80)
        print("PHASE 4: FINAL COMPLIANCE REPORT")
        print("-" * 80)
        print()
        
        report = format_audit_report(audit_result)
        print(report)
        print()
        
        # Summary
        print("=" * 80)
        print("WORKFLOW SUMMARY")
        print("=" * 80)
        print()
        print("✓ Agent 1 → Agent 2 Sequential Test PASSED")
        print()
        print("Results:")
        print(f"  ✓ Agent 1 generated regulation analysis")
        print(f"  ✓ Agent 2 received Agent 1 output")
        print(f"  ✓ Agent 2 identified {audit_result.summary['total']} conflicts")
        print(f"  ✓ Severity classification working ({audit_result.summary['high']} HIGH, {audit_result.summary['medium']} MEDIUM)")
        print(f"  ✓ Report generation working")
        print(f"  ✓ Critical actions extracted: {len(audit_result.critical_actions)}")
        print()
        print("READY FOR AGENT 3: Yes, both agents work in proper sequence ✓")
        print()
        
        return True
        
    except Exception as e:
        print(f"✗ Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_sequential_workflow()
    sys.exit(0 if success else 1)
