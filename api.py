from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
import hashlib
import sys
import os
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Add arca_system to path
arca_system_path = os.path.join(os.path.dirname(__file__), 'arca_system')
sys.path.insert(0, arca_system_path)

# Import ARCA simulation functions
try:
    from test_agents_sequence import simulate_agent1_output, simulate_agent2_analysis
    from agents.structured_data_writer import generate_structured_json
    logger.info("Successfully imported ARCA agents")
except Exception as e:
    logger.error(f"Failed to import ARCA agents: {e}")
    # Continue anyway - we'll try to import dynamically in the endpoint

# Initialize FastAPI app
app = FastAPI()

# Input model
class RegulationInput(BaseModel):
    new_regulation_text: str = Field(..., max_length=12000, description="Texte intégral de la nouvelle réglementation")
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

# Helper function to generate regulation ID
def generate_regulation_id(text: str, date: str | None) -> str:
    hash_input = text + (date or "")
    return hashlib.sha256(hash_input.encode()).hexdigest()

# Endpoint: POST /analyze_regulation
@app.post("/analyze_regulation", response_model=RegulationOutput)
def analyze_regulation(input: RegulationInput):
    # Validate and process input
    if len(input.new_regulation_text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Le texte de la réglementation est obligatoire.")

    # Generate regulation ID
    regulation_id = generate_regulation_id(input.new_regulation_text, input.date_of_law)

    # Call ARCA pipeline (Agents 1 → 2 → 3)
    try:
        # Dynamically import the pipeline function
        from pipeline_api import analyze_regulation_pipeline
        
        logger.info(f"Processing regulation: {input.new_regulation_text[:100]}...")
        
        # Call the complete ARCA pipeline
        structured_output = analyze_regulation_pipeline(input.new_regulation_text, input.date_of_law)
        logger.info("ARCA pipeline completed successfully")
        
        # Validate output
        if structured_output["total_risks_flagged"] != len(structured_output["risks"]):
            raise HTTPException(status_code=500, detail="Incohérence dans le nombre de risques signalés.")

        return structured_output

    except Exception as e:
        logger.error(f"Error processing regulation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erreur lors du traitement : {str(e)}")