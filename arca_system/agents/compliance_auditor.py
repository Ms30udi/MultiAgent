"""
Agent 2: Compliance Auditor
Analyzes conflicts and divergences between new regulations and existing internal policies.

This module uses:
- CrewAI: Multi-agent orchestration
- Langchain: LLM integration
- Google Gemini 1.5 Pro: Advanced reasoning for compliance analysis
"""

import logging
import os
from typing import Dict, List, Any, Optional
from crewai import Agent, Task
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, validator

# Configure logging
logger = logging.getLogger(__name__)


class ComplianceConfig(BaseModel):
    """Configuration for Compliance Auditor agent."""
    model: str = "gemini-1.5-pro"
    temperature: float = 0.1
    max_iterations: int = 3
    api_key: Optional[str] = None
    
    @validator('temperature')
    def temperature_in_range(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('temperature must be between 0 and 1')
        return v
    
    @validator('max_iterations')
    def max_iter_positive(cls, v):
        if v < 1:
            raise ValueError('max_iterations must be at least 1')
        return v


def create_compliance_auditor(llm: Optional[ChatGoogleGenerativeAI] = None, 
                              config: Optional[ComplianceConfig] = None) -> Agent:
    """
    Create the Compliance Auditor agent with enhanced error handling.
    
    This agent:
    1. Receives key points from new regulation (from Agent 1)
    2. Receives top 5 relevant internal policies (from Agent 1)
    3. Performs deep comparison analysis
    4. Identifies conflicts and divergences
    5. Assesses severity level (HIGH, MEDIUM, LOW)
    
    Args:
        llm: Optional LLM instance (defaults to Gemini Pro for better reasoning)
        config: Optional ComplianceConfig for customization
        
    Returns:
        CrewAI Agent configured as Compliance Auditor
        
    Raises:
        ValueError: If required API key is not found
    """
    
    # Use provided config or create default
    if config is None:
        config = ComplianceConfig()
    
    # Get API key from config or environment
    api_key = config.api_key or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not found. Please set it in environment or pass via config."
        )
    
    # Set API key and create LLM instance
    os.environ["GOOGLE_API_KEY"] = api_key
    logger.info(f"✓ Initialized Gemini {config.model} for Compliance Auditor")
    
    # Create ChatGoogleGenerativeAI
    llm_instance = ChatGoogleGenerativeAI(
        model="gemini-1.5-pro",
        temperature=config.temperature,
        google_api_key=api_key,
        convert_system_message_to_human=True
    )
    
    agent = Agent(
        role='Senior Compliance Auditor',
        goal='Identify conflicts, gaps, and divergences between new regulations and existing company policies with precise severity assessment',
        backstory="""You are a senior compliance auditor with 15+ years of experience in regulatory analysis.
        Your expertise lies in identifying subtle conflicts, contradictions, and gaps between regulatory 
        requirements and internal policies.
        
        You have a keen eye for detail and can spot even minor divergences that could lead to compliance risks.
        You are known for your systematic approach to compliance analysis and your ability to assess the 
        severity of conflicts accurately.
        
        Your analysis methodology:
        - Compare each key point from the new regulation against ALL relevant policy excerpts
        - Identify direct contradictions (policy says X, regulation says Y)
        - Identify gaps (regulation requires X, policy doesn't mention it)
        - Identify stricter requirements (regulation requires X within 24h, policy allows 48h)
        - Quote EXACT excerpts - never paraphrase
        - Assess severity based on legal risk and business impact
        
        Severity Classification:
        - HIGH: Direct contradiction, immediate legal risk, could result in penalties/fines
        - MEDIUM: Partial conflict, ambiguity, or gap that needs clarification
        - LOW: Minor divergence, best practice improvement, no immediate legal risk
        
        You provide clear, actionable analysis that legal teams can immediately act upon.""",
        
        llm=llm_instance,  # Pass ChatGoogleGenerativeAI directly
        verbose=True,
        allow_delegation=False,  # Agent 2 works independently
        max_iter=config.max_iterations
    )
    
    logger.info(f"✓ Compliance Auditor agent created successfully")
    return agent


def create_compliance_audit_task(agent: Agent, agent1_output: str) -> Task:
    """
    Create a task for the Compliance Auditor agent.
    
    Args:
        agent: The Compliance Auditor agent
        agent1_output: The complete output from Agent 1 (Policy Researcher)
        
    Returns:
        CrewAI Task configured for compliance auditing
        
    Raises:
        ValueError: If agent1_output is empty or invalid
    """
    
    if not agent1_output or not isinstance(agent1_output, str):
        raise ValueError("agent1_output must be a non-empty string")
    
    if len(agent1_output.strip()) < 50:
        logger.warning("agent1_output appears to be very short - may not contain valid policy data")
    
    task = Task(
        description=f"""You are receiving the output from the Policy Researcher agent. Your task is to 
perform a comprehensive compliance audit by comparing the new regulation requirements against the 
existing internal policies.

POLICY RESEARCHER OUTPUT:
{agent1_output}

YOUR ANALYSIS TASK:

1. EXTRACT THE DATA:
   - Identify the key points from the new regulation
   - Identify the internal policy excerpts provided

2. SYSTEMATIC COMPARISON:
   For EACH key point from the new regulation:
   - Compare it against ALL internal policy excerpts
   - Look for contradictions, gaps, or stricter requirements
   - Quote the EXACT text from both the regulation and the policy (no paraphrasing)

3. CONFLICT IDENTIFICATION:
   For each conflict found, determine:
   - The nature of the divergence (contradiction, gap, stricter requirement, ambiguity)
   - The severity level (HIGH, MEDIUM, or LOW)
   - The specific policy source affected

4. OUTPUT FORMAT:
   Structure your analysis as follows:

---
COMPLIANCE AUDIT ANALYSIS

CONFLICT 1:
Severity: [HIGH/MEDIUM/LOW]
Nature: [Brief description of conflict type]
Affected Policy: [Source document name]

New Regulation Requirement:
"[EXACT quote from regulation]"

Conflicting Policy Statement:
"[EXACT quote from internal policy]"

Analysis:
[Detailed explanation of why this is a conflict and its implications]

---

CONFLICT 2:
[Same structure as above]

---

[Continue for all conflicts found]

---

SUMMARY:
Total Conflicts Found: [number]
- HIGH severity: [number]
- MEDIUM severity: [number]
- LOW severity: [number]

Critical Actions Required:
[List the most urgent actions needed]

---

IMPORTANT GUIDELINES:
- Use EXACT quotes - do not paraphrase or summarize
- Be thorough - check every key point against every policy
- If no conflict exists for a key point, you don't need to report it
- Focus on actual conflicts, not theoretical possibilities
- Assess severity objectively based on legal risk
- If a policy is MORE strict than the regulation, mention it as "compliant - exceeds requirements"
- If there are NO conflicts found, clearly state "NO CONFLICTS IDENTIFIED" and explain why
""",
        
        agent=agent,
        
        expected_output="""A structured compliance audit report containing:
1. Individual conflict analyses (or "NO CONFLICTS IDENTIFIED" if applicable) with:
   - Severity level (HIGH/MEDIUM/LOW)
   - Nature of conflict
   - Affected policy source
   - Exact quotes from both regulation and policy
   - Detailed analysis of implications

2. Summary section with:
   - Total number of conflicts
   - Breakdown by severity
   - Critical actions required (if any)

The report should be clear, actionable, and ready for legal team review.""",
        
        context=None  # Will be populated by CrewAI from previous task output
    )
    
    logger.info("✓ Compliance audit task created successfully")
    return task


class ConflictData(BaseModel):
    """Structured data model for a single conflict."""
    severity: str  # HIGH, MEDIUM, LOW
    nature: str
    affected_policy: str
    regulation_excerpt: str
    policy_excerpt: str
    analysis: str
    
    @validator('severity')
    def severity_valid(cls, v):
        if v.upper() not in ['HIGH', 'MEDIUM', 'LOW']:
            raise ValueError('severity must be HIGH, MEDIUM, or LOW')
        return v.upper()


class AuditResult(BaseModel):
    """Structured audit result."""
    conflicts: List[ConflictData] = Field(default_factory=list)
    summary: Dict[str, int] = Field(default_factory=lambda: {
        'total': 0,
        'high': 0,
        'medium': 0,
        'low': 0
    })
    critical_actions: List[str] = Field(default_factory=list)
    raw_output: str
    success: bool
    parsing_errors: List[str] = Field(default_factory=list)


def parse_auditor_output(output: str) -> AuditResult:
    """
    Parse the Compliance Auditor's output into a structured format.
    
    This function extracts conflicts, summary data, and critical actions
    from the agent's output with comprehensive error handling.
    
    Args:
        output: Raw output string from the auditor agent
        
    Returns:
        AuditResult with parsed conflicts and summary
    """
    
    if not output or not isinstance(output, str):
        logger.error("Invalid output format for parsing")
        return AuditResult(
            raw_output=str(output),
            success=False,
            parsing_errors=["Output is empty or not a string"]
        )
    
    result = AuditResult(raw_output=output, success=False)
    
    try:
        # Check for "NO CONFLICTS IDENTIFIED" case
        if "NO CONFLICTS IDENTIFIED" in output:
            logger.info("✓ No conflicts identified in audit")
            result.success = True
            return result
        
        # Split by conflicts
        if "CONFLICT" in output:
            conflict_sections = output.split("CONFLICT ")[1:]
            
            for section_idx, section in enumerate(conflict_sections):
                try:
                    # Clean up section - remove summary and beyond
                    if "SUMMARY:" in section:
                        section = section.split("SUMMARY:")[0]
                    if "---" in section and section_idx == len(conflict_sections) - 1:
                        section = section.split("---")[0]
                    
                    conflict_data = {}
                    
                    # Extract severity
                    if "Severity:" in section:
                        severity_line = next(
                            (line for line in section.split('\n') if 'Severity:' in line),
                            None
                        )
                        if severity_line:
                            severity = severity_line.split('Severity:')[1].strip().upper()
                            if severity in ['HIGH', 'MEDIUM', 'LOW']:
                                conflict_data['severity'] = severity
                                result.summary['total'] += 1
                                result.summary[severity.lower()] += 1
                    
                    # Extract nature
                    if "Nature:" in section:
                        nature_line = next(
                            (line for line in section.split('\n') if 'Nature:' in line),
                            None
                        )
                        if nature_line:
                            conflict_data['nature'] = nature_line.split('Nature:')[1].strip()
                    
                    # Extract affected policy
                    if "Affected Policy:" in section:
                        policy_line = next(
                            (line for line in section.split('\n') if 'Affected Policy:' in line),
                            None
                        )
                        if policy_line:
                            conflict_data['affected_policy'] = policy_line.split('Affected Policy:')[1].strip()
                    
                    # Extract regulation quote
                    if "New Regulation Requirement:" in section:
                        reg_section = section.split("New Regulation Requirement:")[1]
                        if "Conflicting Policy Statement:" in reg_section:
                            reg_quote = reg_section.split("Conflicting Policy Statement:")[0].strip()
                            conflict_data['regulation_excerpt'] = reg_quote.strip().strip('"\'')
                    
                    # Extract policy quote
                    if "Conflicting Policy Statement:" in section:
                        policy_section = section.split("Conflicting Policy Statement:")[1]
                        if "Analysis:" in policy_section:
                            policy_quote = policy_section.split("Analysis:")[0].strip()
                            conflict_data['policy_excerpt'] = policy_quote.strip().strip('"\'')
                    
                    # Extract analysis
                    if "Analysis:" in section:
                        analysis_section = section.split("Analysis:")[1].strip()
                        # Clean up - remove any trailing summary markers
                        if "---" in analysis_section:
                            analysis_section = analysis_section.split("---")[0].strip()
                        conflict_data['analysis'] = analysis_section
                    
                    # Validate and add conflict if it has required fields
                    if conflict_data and 'severity' in conflict_data and 'nature' in conflict_data:
                        try:
                            conflict_obj = ConflictData(**conflict_data)
                            result.conflicts.append(conflict_obj)
                        except Exception as e:
                            logger.warning(f"Could not create ConflictData for conflict {section_idx + 1}: {e}")
                            result.parsing_errors.append(f"Conflict {section_idx + 1}: {str(e)}")
                
                except Exception as e:
                    logger.warning(f"Error parsing conflict section {section_idx + 1}: {e}")
                    result.parsing_errors.append(f"Section {section_idx + 1}: {str(e)}")
            
            result.success = len(result.conflicts) > 0
        
        # Extract critical actions if present
        if "Critical Actions Required:" in output:
            try:
                actions_section = output.split("Critical Actions Required:")[1]
                if "---" in actions_section:
                    actions_section = actions_section.split("---")[0]
                
                actions = []
                for line in actions_section.split('\n'):
                    line = line.strip()
                    if line and len(line) > 0:
                        # Check if line starts with number+dot (e.g., "1.", "2.") or bullet chars
                        if line[0].isdigit() or line[0] in '-•*':
                            # Remove leading number.space or bullet+space
                            if line[0].isdigit():
                                cleaned = line.split('.', 1)[1].strip() if '.' in line else line
                            else:
                                cleaned = line.lstrip('-•*').strip()
                            if cleaned:
                                actions.append(cleaned)
                
                result.critical_actions = actions
                logger.info(f"✓ Extracted {len(result.critical_actions)} critical actions")
            except Exception as e:
                logger.warning(f"Could not extract critical actions: {e}")
                result.parsing_errors.append(f"Critical actions parsing: {str(e)}")
        
        if result.success or len(result.conflicts) > 0:
            logger.info(f"✓ Successfully parsed audit output: {result.summary['total']} conflicts found")
        
        return result
        
    except Exception as e:
        logger.error(f"Critical error parsing auditor output: {e}")
        result.success = False
        result.parsing_errors.append(f"Critical parsing error: {str(e)}")
        return result


def format_audit_report(result: AuditResult) -> str:
    """
    Format the audit result into a human-readable report.
    
    Args:
        result: AuditResult from parse_auditor_output
        
    Returns:
        Formatted string report
    """
    report = []
    report.append("=" * 80)
    report.append("COMPLIANCE AUDIT REPORT")
    report.append("=" * 80)
    report.append("")
    
    # Summary
    report.append("SUMMARY")
    report.append("-" * 80)
    report.append(f"Total Conflicts: {result.summary['total']}")
    report.append(f"  - HIGH severity:   {result.summary['high']}")
    report.append(f"  - MEDIUM severity: {result.summary['medium']}")
    report.append(f"  - LOW severity:    {result.summary['low']}")
    report.append("")
    
    # Conflicts
    if result.conflicts:
        report.append("DETAILED CONFLICTS")
        report.append("-" * 80)
        for i, conflict in enumerate(result.conflicts, 1):
            report.append(f"\nConflict {i}:")
            report.append(f"  Severity: {conflict.severity}")
            report.append(f"  Nature: {conflict.nature}")
            report.append(f"  Policy: {conflict.affected_policy}")
            report.append(f"  Regulation Quote: {conflict.regulation_excerpt[:100]}...")
            report.append(f"  Policy Quote: {conflict.policy_excerpt[:100]}...")
        report.append("")
    else:
        report.append("NO CONFLICTS IDENTIFIED")
        report.append("")
    
    # Critical Actions
    if result.critical_actions:
        report.append("CRITICAL ACTIONS REQUIRED")
        report.append("-" * 80)
        for i, action in enumerate(result.critical_actions, 1):
            report.append(f"{i}. {action}")
        report.append("")
    
    # Parsing Errors
    if result.parsing_errors:
        report.append("PARSING NOTES")
        report.append("-" * 80)
        for error in result.parsing_errors:
            report.append(f"⚠️  {error}")
        report.append("")
    
    report.append("=" * 80)
    return "\n".join(report)


def get_highest_severity_conflict(result: AuditResult) -> Optional[ConflictData]:
    """
    Get the highest severity conflict from the audit result.
    
    Args:
        result: AuditResult from parse_auditor_output
        
    Returns:
        Highest severity conflict or None
    """
    severity_order = {'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
    
    if not result.conflicts:
        return None
    
    return max(
        result.conflicts,
        key=lambda c: severity_order.get(c.severity, 0)
    )


def get_conflicts_by_severity(result: AuditResult, severity: str) -> List[ConflictData]:
    """
    Get all conflicts of a specific severity level.
    
    Args:
        result: AuditResult from parse_auditor_output
        severity: Severity level (HIGH, MEDIUM, LOW)
        
    Returns:
        List of conflicts with specified severity
    """
    return [c for c in result.conflicts if c.severity.upper() == severity.upper()]


if __name__ == "__main__":
    # Configure logging for standalone execution
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger.info("Compliance Auditor module loaded successfully")
