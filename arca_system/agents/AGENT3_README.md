Agent 3 - Structured Data Writer

Purpose
-------
Agent 3 (`agents/structured_data_writer.py`) transforms the unstructured analysis output produced by Agent 2 (Compliance Auditor) into a strict, machine-readable JSON schema.

Location
--------
- Implementation: `agents/structured_data_writer.py`
- Test runner: `test_agent_3.py`
- Example output saved: `outputs/structured_audit_2025-12-04.json`

Usage
-----
From the `arca_system` folder run:

```powershell
# Run the unit test that uses the simulated Agent 2 output and prints the JSON
python test_agent_3.py
```

Or import the function from your Python code:

```python
from agents.structured_data_writer import generate_structured_json, to_json_string

raw = "..."  # raw Agent 2 text
obj = generate_structured_json(raw)
print(to_json_string(obj))
```

Notes
-----
- `regulation_id` is a deterministic SHA-256 hash of the `date_processed` + normalized regulation text.
- `policy_id` is derived deterministically from the combined policy excerpt and policy name (SHA-256) when no explicit `policy_id` is available from Agent 2.
- The generated JSON is strictly validated to match the schema you specified. If validation fails, the generator raises an error.

Customization
-------------
- If you prefer `policy_id` to remain empty when Agent 2 doesn't supply an ID, modify `_make_policy_id` accordingly.
- If you want the JSON written automatically to disk by the generator, I can add a `write_to_file(path)` helper.

Contact
-------
If you want further changes (formatting, additional metadata, or file output behavior), tell me which option you prefer and I will update the code.
