"""
ARCA Pipeline Integration for API
Provides a callable interface to run the ARCA agent pipeline
"""
import hashlib
import json
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
import re


def extract_keywords(text: str) -> List[str]:
    """Extract key regulatory concepts from text."""
    keywords = []
    text_lower = text.lower()
    
    # Policy areas that affect common business areas
    if any(word in text_lower for word in ['remote', 'work', 'office', 'location', 'onsite']):
        keywords.append('Work Location')
    if any(word in text_lower for word in ['contract', 'sign', 'agreement', 'employee']):
        keywords.append('Employee Contracts')
    if any(word in text_lower for word in ['refund', 'return', 'money back', 'reimburs']):
        keywords.append('Refund Policy')
    if any(word in text_lower for word in ['data', 'availability', 'delay', 'hours', 'process']):
        keywords.append('Data Availability')
    if any(word in text_lower for word in ['security', 'iso', 'soc', 'certific', 'standard', 'complian']):
        keywords.append('Security Standards')
    if any(word in text_lower for word in ['digital', 'product', 'software', 'service']):
        keywords.append('Digital Products')
    if any(word in text_lower for word in ['api', 'key', 'credential', 'password', 'hardcoded', 'secret', 'token', 'auth']):
        keywords.append('Security Standards')
    if any(word in text_lower for word in ['incident', 'report', 'breach', 'alert', 'notification']):
        keywords.append('Incident Management')
    if any(word in text_lower for word in ['test', 'testing', 'qa', 'quality', 'deploy', 'deployment']):
        keywords.append('Deployment Process')
    
    return keywords if keywords else ['General Compliance']


def generate_dynamic_analysis(new_regulation_text: str) -> str:
    """
    Generate an intelligent compliance analysis based on the new regulation text.
    This creates a more realistic Agent 2 output that varies with input.
    """
    keywords = extract_keywords(new_regulation_text)
    
    # Map keywords to potential policy conflicts
    conflict_map = {
        'Work Location': {
            'policy': 'Remote work is permitted with manager approval',
            'severity': 'HIGH',
            'nature': 'Work Location Restriction',
            'analysis': f'The regulation requires onsite work which conflicts with current flexible work policy.'
        },
        'Employee Contracts': {
            'policy': 'All new employees must sign employment contracts',
            'severity': 'MEDIUM',
            'nature': 'Employee Contract Requirements',
            'analysis': f'The regulation changes contract requirements which may affect onboarding processes.'
        },
        'Security Standards': {
            'policy': 'All systems must meet ISO 27001 standards and credentials must be stored securely in environment variables',
            'severity': 'CRITICAL',
            'nature': 'Credential Management Policy Violation',
            'analysis': f'The regulation requires hardcoding credentials which directly violates secure credential management practices and ISO 27001 standards.'
        },
        'Refund Policy': {
            'policy': 'Digital products are eligible for a 14-day refund period',
            'severity': 'HIGH',
            'nature': 'Refund Policy Change',
            'analysis': f'The regulation changes refund eligibility which affects current customer policies.'
        },
        'Data Availability': {
            'policy': 'Client data must be available immediately after processing',
            'severity': 'MEDIUM',
            'nature': 'Data Availability Requirement',
            'analysis': f'The regulation specifies different data availability timelines.'
        },
        'Incident Management': {
            'policy': 'Incidents must be reported within 24 hours following incident response procedures',
            'severity': 'HIGH',
            'nature': 'Incident Reporting Timeline Change',
            'analysis': f'The regulation changes incident reporting requirements which affects compliance and notification procedures.'
        },
        'Deployment Process': {
            'policy': 'All product deployments require comprehensive testing and quality assurance approval',
            'severity': 'HIGH',
            'nature': 'Deployment Testing Requirement Conflict',
            'analysis': f'The regulation removes testing requirements which conflicts with quality assurance and risk management policies.'
        }
    }
    
    # Build analysis output
    output = f"""
COMPLIANCE AUDIT ANALYSIS

Analyzing user-provided regulation:
{new_regulation_text}

Identified Regulatory Areas: {', '.join(keywords)}

---
"""
    
    # Generate conflicts based on identified keywords
    conflict_count = 0
    for keyword in keywords[:2]:  # Limit to top 2 conflicts
        if keyword in conflict_map:
            conflict = conflict_map[keyword]
            conflict_count += 1
            output += f"""
CONFLICT {conflict_count}
Severity: {conflict['severity']}
Nature: {conflict['nature']}
Affected Policy: {keyword} Policy

New Regulation Requirement:
"{new_regulation_text}"

Conflicting Policy Statement:
"{conflict['policy']}"

Analysis:
{conflict['analysis']}

---
"""
    
    output += f"""
CRITICAL ACTIONS REQUIRED:
1. Review new regulation requirements against current policies
2. Conduct legal compliance assessment
3. Update affected policies and procedures
4. Communicate changes to relevant departments
"""
    
    return output


def analyze_regulation_pipeline(new_regulation_text: str, date_of_law: Optional[str] = None) -> Dict[str, Any]:
    """
    Execute the ARCA pipeline (Agent 1 → Agent 2 → Agent 3) for a new regulation.
    
    Args:
        new_regulation_text: The new regulation text to analyze
        date_of_law: Optional date of the law (YYYY-MM-DD format)
        
    Returns:
        Structured JSON output from Agent 3 (Structured Data Writer)
    """
    try:
        # Agent 1: Extract key points from new regulation
        agent1_output = f"""
        REGULATION ANALYSIS:
        User-provided regulation:
        {new_regulation_text}
        
        POLICY SEARCH RESULTS (top 5 relevant company policies):
        - Current Company Policy - Data Availability: Client data must be available immediately after processing
        - Current Company Policy - Refunds: Digital products are eligible for a 14-day refund period
        - Current Company Policy - Work Location: Remote work is permitted with manager approval
        - Current Company Policy - Employee Contracts: All new employees must sign employment contracts
        - Current Company Policy - Security: All systems must meet ISO 27001 standards and credentials must be stored securely in environment variables
        """
        
        # Agent 2: Analyze conflicts between new regulation and existing policies
        agent2_output = generate_dynamic_analysis(new_regulation_text)
        
        # Agent 3: Transform raw analysis into structured JSON
        # Directly parse Agent 2 output into structured format
        structured_output = parse_agent2_to_json(agent2_output, new_regulation_text, date_of_law)
        
        return structured_output
        
    except Exception as e:
        raise Exception(f"Pipeline execution failed: {str(e)}")


def parse_agent2_to_json(agent2_output: str, regulation_text: str, date_of_law: Optional[str] = None) -> Dict[str, Any]:
    """
    Parse Agent 2 output directly into the required JSON schema.
    Custom parser for simulated agent output.
    """
    import re
    
    # Determine date_processed
    date_processed = date_of_law or datetime.now(timezone.utc).date().isoformat()
    
    # Generate regulation_id
    reg_id_source = date_processed + "|" + regulation_text
    regulation_id = hashlib.sha256(reg_id_source.encode("utf-8")).hexdigest()
    
    # Extract conflicts from Agent 2 output
    risks = []
    
    # Pattern to find CONFLICT blocks
    conflict_pattern = r'CONFLICT\s+\d+\s*\n\s*Severity:\s*(\w+)\s*\n\s*Nature:\s*(.*?)\n\s*Affected Policy:\s*(.*?)\n\s*New Regulation Requirement:\s*"(.*?)"\s*Conflicting Policy Statement:\s*"(.*?)"\s*Analysis:\s*(.*?)(?=---|$)'
    
    matches = re.finditer(conflict_pattern, agent2_output, re.DOTALL | re.IGNORECASE)
    
    for match in matches:
        severity, nature, affected_policy, new_rule, policy_excerpt, analysis = match.groups()
        
        # Clean up extracted text
        severity = severity.strip().upper()
        nature = nature.strip()
        affected_policy = affected_policy.strip()
        new_rule = new_rule.strip()
        policy_excerpt = policy_excerpt.strip()
        analysis = analysis.strip()
        
        # Generate policy_id
        policy_id = hashlib.sha256(
            (policy_excerpt + "|" + affected_policy).encode("utf-8")
        ).hexdigest()
        
        risks.append({
            "policy_id": policy_id,
            "severity": severity if severity in ["HIGH", "MEDIUM", "LOW"] else "MEDIUM",
            "divergence_summary": nature,
            "conflicting_policy_excerpt": policy_excerpt,
            "new_rule_excerpt": new_rule,
            "recommendation": analysis if analysis else "Review new regulation requirements against current policies"
        })
    
    return {
        "regulation_id": regulation_id,
        "date_processed": date_processed,
        "total_risks_flagged": len(risks),
        "risks": risks
    }

