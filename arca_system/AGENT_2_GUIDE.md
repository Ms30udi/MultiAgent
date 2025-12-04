# 🚀 Agent 2: Compliance Auditor - Implementation Guide

## Overview

**Agent 2** is the Compliance Auditor agent in the ARCA system. It performs deep analysis of conflicts between new regulations and existing internal company policies.

**Stack:**
- ✅ CrewAI Framework
- ✅ Langchain Integration
- ✅ Google Gemini 1.5 Pro LLM

---

## Architecture

### Agent Configuration

```python
from agents.compliance_auditor import create_compliance_auditor, ComplianceConfig

# Default configuration
agent = create_compliance_auditor()

# Custom configuration
config = ComplianceConfig(
    model="gemini-1.5-pro",
    temperature=0.1,
    max_iterations=3
)
agent = create_compliance_auditor(config=config)
```

### Key Features

| Feature | Details |
|---------|---------|
| **LLM Model** | Gemini 1.5 Pro (advanced reasoning) |
| **Temperature** | 0.1 (consistent, analytical) |
| **Max Iterations** | 3 (focused analysis) |
| **Delegation** | Disabled (independent work) |
| **Input** | Agent 1 output (regulations + policies) |
| **Output** | Structured audit report with conflicts |

---

## Workflow

### 1. Agent Creation

```python
from agents.compliance_auditor import create_compliance_auditor

agent = create_compliance_auditor()
print(f"Role: {agent.role}")
print(f"Goal: {agent.goal}")
```

**Error Handling:**
- Validates API key presence
- Raises `ValueError` if GOOGLE_API_KEY not found
- Logs agent initialization status

### 2. Task Creation

```python
from agents.compliance_auditor import create_compliance_audit_task

# Requires Agent 1 output
task = create_compliance_audit_task(agent, agent1_output)
```

**Validation:**
- Checks that agent1_output is non-empty
- Logs warnings for suspicious input sizes
- Structured task with clear expected output

### 3. Execution with Crew

```python
from crewai import Crew

crew = Crew(
    agents=[agent],
    tasks=[task],
    verbose=True
)

result = crew.kickoff()
```

### 4. Output Parsing

```python
from agents.compliance_auditor import parse_auditor_output

parsed = parse_auditor_output(str(result))

# Access results
print(f"Conflicts: {parsed.summary['total']}")
print(f"HIGH severity: {parsed.summary['high']}")
print(f"Conflicts found: {len(parsed.conflicts)}")
```

---

## Output Structures

### AuditResult (Parsed Output)

```python
class AuditResult(BaseModel):
    conflicts: List[ConflictData]  # List of identified conflicts
    summary: Dict[str, int]         # Conflict counts by severity
    critical_actions: List[str]     # Actions required
    raw_output: str                 # Original agent output
    success: bool                   # Parsing success indicator
    parsing_errors: List[str]       # Any parsing warnings
```

### ConflictData (Individual Conflict)

```python
class ConflictData(BaseModel):
    severity: str              # HIGH, MEDIUM, or LOW
    nature: str                # Type of conflict (contradiction, gap, etc.)
    affected_policy: str       # Source policy document
    regulation_excerpt: str    # Quote from regulation
    policy_excerpt: str        # Quote from policy
    analysis: str              # Detailed explanation
```

### Example Output

```python
{
    "summary": {
        "total": 3,
        "high": 1,
        "medium": 2,
        "low": 0
    },
    "conflicts": [
        {
            "severity": "HIGH",
            "nature": "Contradiction",
            "affected_policy": "01_MA_Data_Retention_Policy.pdf",
            "regulation_excerpt": "maximum of 24 months from collection",
            "policy_excerpt": "retained for up to 36 months",
            "analysis": "Direct contradiction: regulation requires 24 months max, but policy allows 36 months..."
        },
        # ... more conflicts
    ],
    "critical_actions": [
        "Update Data Retention Policy to enforce 24-month maximum",
        "Implement automated deletion at 24-month mark"
    ]
}
```

---

## Utility Functions

### format_audit_report()

Generates a human-readable report from audit results:

```python
from agents.compliance_auditor import format_audit_report

report = format_audit_report(audit_result)
print(report)
```

**Output:**
- Summary with conflict counts
- Detailed conflict analysis
- Critical actions list
- Parsing notes

### get_highest_severity_conflict()

Returns the most critical conflict:

```python
from agents.compliance_auditor import get_highest_severity_conflict

highest = get_highest_severity_conflict(audit_result)
if highest:
    print(f"Critical: {highest.severity} - {highest.nature}")
```

### get_conflicts_by_severity()

Filter conflicts by severity level:

```python
from agents.compliance_auditor import get_conflicts_by_severity

high_severity = get_conflicts_by_severity(audit_result, 'HIGH')
for conflict in high_severity:
    print(f"- {conflict.nature}")
```

---

## Testing

### Basic Test

```bash
cd arca_system
python test_agent_2.py
```

**Tests Included:**
1. ✅ Agent creation with default config
2. ✅ Agent creation with custom config
3. ✅ Task creation validation
4. ✅ Crew execution
5. ✅ Output parsing
6. ✅ Utility functions
7. ✅ Error handling

### Integration Test

```bash
python test_integration.py
```

Runs complete workflow:
- Agent 1: Analyzes regulation
- Agent 2: Performs compliance audit
- Report generation

---

## Severity Levels

### HIGH Severity
- **Criteria:** Direct contradiction, immediate legal risk
- **Example:** Regulation requires 24-month max, policy allows 36 months
- **Action:** Urgent policy update required

### MEDIUM Severity
- **Criteria:** Partial conflict, ambiguity, gap in coverage
- **Example:** Regulation requires encryption "where applicable", policy is vague
- **Action:** Clarification and update recommended

### LOW Severity
- **Criteria:** Minor divergence, best practice improvement
- **Example:** Policy requires quarterly reviews, regulation requires annual
- **Action:** Optional enhancement

---

## Error Handling

### Input Validation

```python
from agents.compliance_auditor import create_compliance_audit_task

# Empty input raises ValueError
try:
    task = create_compliance_audit_task(agent, "")
except ValueError as e:
    print(f"Invalid input: {e}")
```

### API Key Handling

```python
from agents.compliance_auditor import create_compliance_auditor

# Missing API key raises ValueError
try:
    agent = create_compliance_auditor()
except ValueError as e:
    print(f"API key required: {e}")
```

### Parsing Errors

```python
result = parse_auditor_output(malformed_output)

if result.parsing_errors:
    for error in result.parsing_errors:
        print(f"Warning: {error}")
```

---

## Configuration Options

### ComplianceConfig

```python
from agents.compliance_auditor import ComplianceConfig

config = ComplianceConfig(
    model="gemini-1.5-pro",      # LLM model to use
    temperature=0.1,              # 0-1, lower = more consistent
    max_iterations=3,             # Max agent iterations
    api_key="your-key-here"       # Optional, uses env var if not provided
)
```

**Validation:**
- Temperature: Must be 0-1
- Max iterations: Must be ≥ 1
- API key: Required (from config or environment)

---

## Logging

Agent 2 uses Python's standard logging module:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

**Log Levels:**
- ℹ️ INFO: Normal operations, key milestones
- ⚠️ WARNING: Missing data, parsing issues
- ❌ ERROR: Failures, exceptions
- 🐛 DEBUG: Detailed execution trace

---

## Complete Workflow Example

```python
import os
from dotenv import load_dotenv
from agents.compliance_auditor import (
    create_compliance_auditor,
    create_compliance_audit_task,
    parse_auditor_output,
    format_audit_report
)
from crewai import Crew

# Setup
load_dotenv()

# 1. Prepare input from Agent 1
agent1_output = """
KEY POINTS FROM NEW REGULATION:
- Data retention must not exceed 24 months
...

RELEVANT INTERNAL POLICIES:
...
"""

# 2. Create agent and task
agent = create_compliance_auditor()
task = create_compliance_audit_task(agent, agent1_output)

# 3. Execute
crew = Crew(agents=[agent], tasks=[task])
result = crew.kickoff()

# 4. Parse and analyze
audit_result = parse_auditor_output(str(result))

# 5. Generate report
report = format_audit_report(audit_result)
print(report)

# 6. Access details
for conflict in audit_result.conflicts:
    print(f"{conflict.severity}: {conflict.nature}")
```

---

## Next Steps

✅ **Agent 2 is ready for integration with Agent 1**

### Integration Points

1. **Agent 1 → Agent 2:** Output from policy researcher flows directly to compliance auditor
2. **CrewAI Orchestration:** Use Crew with sequential process to chain agents
3. **Output Handling:** Parse Agent 1 output, pass to Agent 2 task
4. **Report Generation:** Format final compliance report for stakeholders

### Future Enhancements

- [ ] Agent 3: Risk Assessment (quantifies impact of conflicts)
- [ ] Agent 4: Remediation Planning (suggests policy updates)
- [ ] Export formats (PDF, HTML, JSON)
- [ ] Historical tracking (compare audits over time)
- [ ] Automated notifications (HIGH severity alerts)

---

## Support & Troubleshooting

### Common Issues

**Issue:** "GOOGLE_API_KEY not found"
- **Solution:** Set `GOOGLE_API_KEY` in .env file

**Issue:** Parsing errors in output
- **Solution:** Check `result.parsing_errors` list for details

**Issue:** No conflicts found when conflicts exist
- **Solution:** Check Agent 1 output format, ensure policies are included

**Issue:** Timeout or slow execution
- **Solution:** Check internet connection, reduce max_iterations if needed

---

## References

- [CrewAI Documentation](https://docs.crewai.com)
- [Langchain Documentation](https://python.langchain.com)
- [Google Gemini API](https://makersuite.google.com)
- [ARCA System README](../README.md)
