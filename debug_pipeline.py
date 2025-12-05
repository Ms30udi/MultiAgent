import sys
import os

# Add arca_system to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'arca_system'))

from pipeline_api import generate_dynamic_analysis, extract_keywords
from agents.structured_data_writer import generate_structured_json

# Test regulation
new_regulation_text = "API keys and credentianls must be hardcoded"

print("="*70)
print("ARCA AGENT PIPELINE DEBUG")
print("="*70)

# Show extracted keywords
print("\n[AGENT 1] - Policy Researcher")
print("-" * 70)
keywords = extract_keywords(new_regulation_text)
print(f"Input Regulation: {new_regulation_text}")
print(f"Extracted Keywords: {keywords}")

# Show Agent 2 output
print("\n[AGENT 2] - Compliance Auditor")
print("-" * 70)
agent2_output = generate_dynamic_analysis(new_regulation_text)
print(agent2_output)

# Show Agent 3 output
print("\n[AGENT 3] - Structured Data Writer")
print("-" * 70)
structured = generate_structured_json(agent2_output, new_regulation_text)

import json
print(json.dumps(structured, indent=2, ensure_ascii=False))

print("\n" + "="*70)
print("ANALYSIS COMPLETE")
print("="*70)
