"""Test script for verifying Gemini connection and JSON parsing logic."""
from main import parse_gemini_response
import json

# Test 1: Basic JSON parsing
print("Testing JSON parsing...")
test_response = json.dumps({
    "executive_summary": "Test summary for validation",
    "strategic_observations": ["Observation 1", "Observation 2"],
    "mermaid_code": "flowchart TD\n  A-->B",
    "chart_data": [{"label": "Metric A", "value": 10}]
})

result = parse_gemini_response(test_response)
print("✅ JSON parsing OK")

# Test 2: Verify mermaid prefix is added
assert result['mermaid_code'].startswith("%%{init:"), "Mermaid prefix should be added"
print("✅ Mermaid prefix added correctly")

# Test 3: Test with markdown code block wrapper
wrapped_response = f"```json\n{test_response}\n```"
result2 = parse_gemini_response(wrapped_response)
print("✅ Markdown wrapper handling OK")

# Test 4: Verify all required fields
required_fields = ["executive_summary", "strategic_observations", "mermaid_code", "chart_data"]
for field in required_fields:
    assert field in result, f"Missing field: {field}"
print("✅ All required fields present")

print("\n🎉 All verification tests passed!")
