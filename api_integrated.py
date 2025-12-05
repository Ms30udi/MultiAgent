from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
import hashlib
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
# Try loading from multiple locations
script_dir = os.path.dirname(os.path.abspath(__file__))
env_paths = [
    os.path.join(script_dir, '.env'),  # MultiAgent/.env
    os.path.join(script_dir, 'arca_system', '.env'),  # MultiAgent/arca_system/.env
    os.path.join(os.getcwd(), '.env'),  # Current working directory
    os.path.join(os.getcwd(), 'arca_system', '.env'),  # Current working directory/arca_system/.env
    '.env'  # Current working directory (relative)
]
loaded = False
for env_path in env_paths:
    abs_path = os.path.abspath(env_path)
    if os.path.exists(abs_path):
        load_dotenv(dotenv_path=abs_path, override=True)
        logger.info(f"Loaded environment from: {abs_path}")
        loaded = True
        break
if not loaded:
    # Fallback: try default load_dotenv()
    load_dotenv()
    logger.warning("Using default load_dotenv() - .env file may not be found")

# Add arca_system to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arca_system'))

from crewai import Crew
from agents.policy_researcher import (
    create_policy_researcher,
    create_policy_research_task,
    parse_researcher_output
)
from agents.compliance_auditor import (
    create_compliance_auditor,
    create_compliance_audit_task,
    parse_auditor_output
)
from agents.structured_data_writer import (
    generate_structured_json
)
from tools.vector_db_tool import VectorDBSearchTool

# Initialize FastAPI app
app = FastAPI(
    title="ARCA System API",
    description="Multi-Agent Regulatory Compliance Analysis System",
    version="1.0.0"
)

# Input model
class RegulationInput(BaseModel):
    new_regulation_text: str = Field(..., max_length=50000, description="Texte intégral de la nouvelle réglementation")
    date_of_law: str | None = Field(None, pattern="^\\d{4}-\\d{2}-\\d{2}$", description="Date de la loi au format YYYY-MM-DD")

# Output model
class Risk(BaseModel):
    policy_id: str
    severity: str
    divergence_summary: str
    conflicting_policy_excerpt: str
    new_rule_excerpt: str
    recommendation: str

class RegulationOutput(BaseModel):
    regulation_id: str
    date_processed: str
    total_risks_flagged: int
    risks: list[Risk]

# Helper function to generate a unique regulation ID
def generate_regulation_id(text: str, date: str | None) -> str:
    hash_input = text + (date or "")
    return hashlib.sha256(hash_input.encode()).hexdigest()


def run_arca_pipeline(regulation_text: str, regulation_date: str | None = None) -> dict:
    """Run the complete ARCA multi-agent pipeline."""
    
    logger.info("=" * 60)
    logger.info("ARCA SYSTEM - Starting Multi-Agent Analysis")
    logger.info("=" * 60)
    
    # ===== AGENT 1: Policy Researcher =====
    logger.info("PHASE 1: Policy Researcher Agent")
    logger.info("-" * 40)
    
    try:
        # Initialize Vector DB tool
        vector_db_tool = VectorDBSearchTool()
        logger.info("✓ Vector DB tool initialized")
        
        # Create Agent 1
        agent1 = create_policy_researcher(vector_db_tool)
        task1 = create_policy_research_task(agent1, regulation_text)
        
        crew1 = Crew(
            agents=[agent1],
            tasks=[task1],
            verbose=False
        )
        
        agent1_output = crew1.kickoff()
        logger.info("✓ Agent 1 (Policy Researcher) completed")
        
        # Parse Agent 1 output
        parsed_agent1 = parse_researcher_output(str(agent1_output))
        logger.info(f"  Extracted {len(parsed_agent1['keypoints'])} key points")
        
    except Exception as e:
        logger.error(f"Agent 1 failed: {e}")
        raise
    
    # ===== AGENT 2: Compliance Auditor =====
    logger.info("")
    logger.info("PHASE 2: Compliance Auditor Agent")
    logger.info("-" * 40)
    
    try:
        agent2 = create_compliance_auditor()
        task2 = create_compliance_audit_task(agent2, str(agent1_output))
        
        crew2 = Crew(
            agents=[agent2],
            tasks=[task2],
            verbose=False
        )
        
        agent2_output = crew2.kickoff()
        logger.info("✓ Agent 2 (Compliance Auditor) completed")
        
        # Parse Agent 2 output
        parsed_agent2 = parse_auditor_output(str(agent2_output))
        logger.info(f"  Conflicts found: {parsed_agent2.summary['total']}")
        logger.info(f"    HIGH: {parsed_agent2.summary['high']}")
        logger.info(f"    MEDIUM: {parsed_agent2.summary['medium']}")
        logger.info(f"    LOW: {parsed_agent2.summary['low']}")
        
    except Exception as e:
        logger.error(f"Agent 2 failed: {e}")
        raise
    
    # ===== AGENT 3: Structured Data Writer =====
    logger.info("")
    logger.info("PHASE 3: Structured Data Writer")
    logger.info("-" * 40)
    
    try:
        # Use generate_structured_json to transform Agent 2 output into structured format
        structured_output = generate_structured_json(
            str(agent2_output),
            regulation_text=regulation_text
        )
        logger.info("✓ Structured data generation completed")
        logger.info(f"  Generated {structured_output['total_risks_flagged']} risks")
        
    except Exception as e:
        logger.error(f"Structured data generation failed: {e}")
        # Fallback: Build output from parsed Agent 2 results
        logger.warning("Falling back to manual risk construction from Agent 2 output")
        risks = []
        for conflict in parsed_agent2.conflicts:
            risk = {
                "policy_id": hashlib.sha256(conflict.affected_policy.encode()).hexdigest(),
                "severity": conflict.severity,
                "divergence_summary": conflict.nature,
                "conflicting_policy_excerpt": conflict.current_policy_statement[:200] if conflict.current_policy_statement else "N/A",
                "new_rule_excerpt": conflict.new_regulation_text[:200] if conflict.new_regulation_text else "N/A",
                "recommendation": conflict.analysis[:300] if conflict.analysis else "Review required"
            }
            risks.append(risk)
        
        structured_output = {
            "risks": risks,
            "total_risks_flagged": len(risks)
        }
    
    logger.info("")
    logger.info("=" * 60)
    logger.info("ARCA SYSTEM - Analysis Complete")
    logger.info(f"Total risks identified: {structured_output['total_risks_flagged']}")
    logger.info("=" * 60)
    
    return {
        "risks": structured_output["risks"],
        "total": structured_output["total_risks_flagged"],
        "raw_agent2_output": str(agent2_output)
    }


# Endpoint: POST /analyze_regulation
@app.post("/analyze_regulation", response_model=RegulationOutput)
def analyze_regulation(input: RegulationInput):
    """Analyze a new regulation against existing company policies using multi-agent system."""
    
    # Validate input
    if len(input.new_regulation_text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Le texte de la réglementation est obligatoire.")

    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY not configured. Please set up the environment.")

    # Generate regulation ID
    regulation_id = generate_regulation_id(input.new_regulation_text, input.date_of_law)

    try:
        # Run the ARCA multi-agent pipeline
        logger.info(f"Processing regulation (ID: {regulation_id[:16]}...)")
        logger.info(f"Regulation length: {len(input.new_regulation_text)} characters")
        
        result = run_arca_pipeline(input.new_regulation_text)
        
        # Build response
        output = {
            "regulation_id": regulation_id,
            "date_processed": datetime.now().strftime("%Y-%m-%d"),
            "total_risks_flagged": result["total"],
            "risks": result["risks"]
        }

        # Validate output consistency
        if output["total_risks_flagged"] != len(output["risks"]):
            raise HTTPException(status_code=500, detail="Incohérence dans le nombre de risques signalés.")

        return output

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erreur lors du traitement : {str(e)}")


# Health check endpoint
@app.get("/health")
def health_check():
    """Check if API and dependencies are healthy."""
    return {
        "status": "healthy",
        "api_key_configured": bool(os.getenv("GOOGLE_API_KEY")),
        "timestamp": datetime.now().isoformat()
    }
