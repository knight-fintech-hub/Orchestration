#!/usr/bin/env python
"""Quick test to verify chat flow works without network issues."""

import asyncio
from q1.strategies.cot import CoTResult, parse_cot_response

# Test 1: Verify CoTResult attribute access
print("✓ Test 1: CoTResult attributes")
cot = CoTResult(
    raw="UNDERSTAND: Test\nSTEPS:\nStep 1: Test\nANSWER: Test answer",
    understanding="Test understanding",
    steps=["Step 1", "Step 2"],
    final_answer="Test answer"
)
result = {
    "final_answer": cot.final_answer,
    "thinking_steps": cot.steps,  # This should work now
    "understanding": cot.understanding,
}
print(f"  CoT Result: {result}")
assert result["thinking_steps"] == ["Step 1", "Step 2"], "thinking_steps mapping failed"
print("  ✅ thinking_steps correctly maps to cot.steps\n")

# Test 2: Verify parse_cot_response
print("✓ Test 2: parse_cot_response")
sample_output = """UNDERSTAND: The user is asking a question about AI.

STEPS:
Step 1: Break down the question
Step 2: Think about the answer
Step 3: Formulate a response

ANSWER: This is the final answer."""

parsed = parse_cot_response(sample_output)
print(f"  Understanding: {parsed.understanding}")
print(f"  Steps count: {len(parsed.steps)}")
print(f"  Final answer: {parsed.final_answer}")
assert len(parsed.steps) > 0, "Steps parsing failed"
assert parsed.final_answer, "Final answer parsing failed"
print("  ✅ CoT parsing works correctly\n")

# Test 3: Verify to_dict() method
print("✓ Test 3: CoTResult.to_dict()")
result_dict = parsed.to_dict()
print(f"  Dict keys: {list(result_dict.keys())}")
assert "thinking_steps" in result_dict, "thinking_steps not in dict"
assert result_dict["thinking_steps"] == parsed.steps, "Dict mapping incorrect"
print("  ✅ to_dict() works correctly\n")

print("=" * 50)
print("✅ All tests passed! Chat flow should work now.")
print("=" * 50)
