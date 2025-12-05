"""Quick test for Agent 3: Structured Data Writer

Runs `generate_structured_json` on a sample Agent 2 output and prints the JSON.
"""
import sys
import os

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.structured_data_writer import generate_structured_json, to_json_string
from test_agents_sequence import simulate_agent2_analysis


def main():
    raw = simulate_agent2_analysis(None)
    structured = generate_structured_json(raw)
    print("Generated JSON:")
    print(to_json_string(structured))


if __name__ == '__main__':
    main()
