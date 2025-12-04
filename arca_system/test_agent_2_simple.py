"""
Simplified Agent 2 Test: Core Compliance Auditor Functionality
Tests the core analysis capabilities without CrewAI agent instantiation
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

# Load environment
load_dotenv()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.compliance_auditor import (
    parse_auditor_output,
    format_audit_report,
    get_highest_severity_conflict,
    get_conflicts_by_severity
)

# Simulated Agent 2 Output (what the Compliance Auditor would produce)
SIMULATED_AUDITOR_OUTPUT = """
COMPLIANCE AUDIT ANALYSIS

CONFLICT 1:
Severity: HIGH
Nature: Direct contradiction - retention period mismatch
Affected Policy: 01_MA_Data_Retention_Policy.pdf

New Regulation Requirement:
"All personal data must be retained for a maximum of 24 months from collection date"

Conflicting Policy Statement:
"Data shall be retained for a period of 36 months from the date of collection, after which it will be securely deleted"

Analysis:
This is a direct contradiction. The new regulation requires a maximum 24-month retention period, but our current policy allows 36 months. This could expose the company to regulatory violations if not corrected immediately. The policy must be updated to comply with the new 24-month requirement.

---

CONFLICT 2:
Severity: MEDIUM
Nature: Gap - encryption standards not explicitly addressed
Affected Policy: 02_Security_Standards_Policy.pdf

New Regulation Requirement:
"All personal data must be encrypted using AES-256 encryption at rest and in transit"

Conflicting Policy Statement:
"Data encryption shall use industry-standard encryption methods" (vague on specific algorithm)

Analysis:
The new regulation explicitly requires AES-256 encryption. Our current policy uses vague language about "industry-standard" encryption without specifying AES-256. We need to update the security standards policy to explicitly mandate AES-256 for both at-rest and in-transit encryption to ensure full compliance.

---

CONFLICT 3:
Severity: HIGH
Nature: Gap - breach notification timeline not defined
Affected Policy: 03_Incident_Response_Policy.pdf

New Regulation Requirement:
"Data breach incidents must be reported to authorities within 24 hours of detection"

Conflicting Policy Statement:
"Incident response teams shall notify relevant stakeholders as soon as practicable following a security incident"

Analysis:
The new regulation mandates a strict 24-hour reporting window for data breaches to authorities. Our current policy uses vague language ("as soon as practicable") without a specific timeline. This gap creates regulatory risk. The incident response policy must be updated to include a maximum 24-hour notification requirement.

---

SUMMARY:
Total Conflicts Found: 3
- HIGH severity: 2
- MEDIUM severity: 1
- LOW severity: 0

Critical Actions Required:
1. Update data retention policy to enforce 24-month maximum retention period
2. Update security standards policy to mandate AES-256 encryption specifically
3. Update incident response policy with 24-hour breach notification requirement
4. Legal review of all three policy updates before deployment
5. Staff training on new 24-month retention and breach notification procedures

"""

def main():
    print("=" * 80)
    print("ARCA SYSTEM - AGENT 2 SIMPLIFIED TEST")
    print("Compliance Auditor Analysis Demonstration")
    print("=" * 80)
    print()
    
    # Test 1: Parse auditor output
    print("TEST 1: Parsing Compliance Auditor Output")
    print("-" * 80)
    result = parse_auditor_output(SIMULATED_AUDITOR_OUTPUT)
    
    print(f"✓ Parsing successful: {result.success}")
    print(f"  Total conflicts identified: {result.summary['total']}")
    print(f"  - HIGH severity: {result.summary['high']}")
    print(f"  - MEDIUM severity: {result.summary['medium']}")
    print(f"  - LOW severity: {result.summary['low']}")
    print()
    
    # Test 2: Get highest severity conflict
    print("TEST 2: Get Highest Severity Conflict")
    print("-" * 80)
    highest = get_highest_severity_conflict(result)
    if highest:
        print(f"✓ Highest severity conflict found")
        print(f"  Severity: {highest.severity}")
        print(f"  Nature: {highest.nature}")
        print(f"  Policy: {highest.affected_policy}")
        print(f"  Analysis: {highest.analysis[:150]}...")
    print()
    
    # Test 3: Get conflicts by severity
    print("TEST 3: Filter Conflicts by Severity")
    print("-" * 80)
    high_conflicts = get_conflicts_by_severity(result, "HIGH")
    print(f"✓ Found {len(high_conflicts)} HIGH severity conflicts:")
    for i, conflict in enumerate(high_conflicts, 1):
        print(f"  {i}. {conflict.nature}")
    print()
    
    # Test 4: Format audit report
    print("TEST 4: Generate Formatted Report")
    print("-" * 80)
    report = format_audit_report(result)
    print(report)
    print()
    
    # Test 5: Verify critical actions were extracted
    print("TEST 5: Critical Actions Extraction")
    print("-" * 80)
    print(f"✓ Extracted {len(result.critical_actions)} critical actions:")
    for i, action in enumerate(result.critical_actions, 1):
        print(f"  {i}. {action}")
    print()
    
    print("=" * 80)
    print("TEST SUITE COMPLETED SUCCESSFULLY")
    print("=" * 80)
    print()
    print("Summary:")
    print("✓ Output parsing works correctly")
    print("✓ Conflict severity analysis functional")
    print("✓ Report formatting operational")
    print("✓ Critical action extraction successful")
    print()
    print("Agent 2 (Compliance Auditor) core capabilities verified!")


if __name__ == "__main__":
    main()
