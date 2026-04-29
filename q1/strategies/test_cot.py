"""
Quick CoT validation — tests prompt building and response parsing
without needing the server or GPU.
"""

from q1.strategies.cot import build_cot_messages, parse_cot_response

# ---------------------------------------------------------------------------
# Test 1: Prompt structure
# ---------------------------------------------------------------------------
print("=" * 60)
print("TEST 1: CoT prompt structure")
print("=" * 60)

messages = build_cot_messages("What is 57 * 43?")
assert messages[0]["role"] == "system"
assert "UNDERSTAND:" in messages[0]["content"]
assert "STEPS:" in messages[0]["content"]
assert "ANSWER:" in messages[0]["content"]
assert messages[-1]["role"] == "user"
assert messages[-1]["content"] == "What is 57 * 43?"
print("✓ System prompt contains UNDERSTAND, STEPS, ANSWER sections")
print("✓ Last message is user question")

# ---------------------------------------------------------------------------
# Test 2: Parse well-formed CoT response
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("TEST 2: Parse well-formed CoT response")
print("=" * 60)

mock_response = """
UNDERSTAND:
The user wants to multiply 57 by 43.

STEPS:
Step 1: Multiply 50 by 43 = 2150
Step 2: Multiply 7 by 43 = 301
Step 3: Add 2150 + 301 = 2451

ANSWER:
57 * 43 = 2451
"""

result = parse_cot_response(mock_response)
assert result.understanding == "The user wants to multiply 57 by 43."
assert len(result.steps) == 3
assert "2150" in result.steps[0]
assert "301" in result.steps[1]
assert "2451" in result.steps[2]
assert result.final_answer == "57 * 43 = 2451"
assert result.step_count == 3

print(f"✓ Understanding: {result.understanding}")
print(f"✓ Steps ({result.step_count}):")
for i, step in enumerate(result.steps, 1):
    print(f"    Step {i}: {step}")
print(f"✓ Final answer: {result.final_answer}")

# ---------------------------------------------------------------------------
# Test 3: Parse logic reasoning
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("TEST 3: Parse logic reasoning response")
print("=" * 60)

mock_logic = """
UNDERSTAND:
The user wants to find the shortest person among John, Sarah, and Tom.

STEPS:
Step 1: John is taller than Sarah → John > Sarah
Step 2: Sarah is taller than Tom → Sarah > Tom
Step 3: Therefore the order is John > Sarah > Tom

ANSWER:
Tom is the shortest.
"""

result2 = parse_cot_response(mock_logic)
assert len(result2.steps) == 3
assert "Tom" in result2.final_answer
print(f"✓ Steps: {result2.step_count}")
print(f"✓ Final answer: {result2.final_answer}")

# ---------------------------------------------------------------------------
# Test 4: Fallback when model doesn't follow format
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("TEST 4: Fallback on unstructured response")
print("=" * 60)

raw_fallback = "The answer is 2451."
result3 = parse_cot_response(raw_fallback)
assert result3.final_answer == "The answer is 2451."
assert result3.steps == []
print(f"✓ Fallback final_answer: {result3.final_answer}")
print(f"✓ Steps gracefully empty: {result3.steps}")

# ---------------------------------------------------------------------------
# Test 5: CoT with domain prompt + chat history
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("TEST 5: Domain prompt + chat history injection")
print("=" * 60)

history = [
    {"role": "user", "content": "What is a gold loan?"},
    {"role": "assistant", "content": "A gold loan is a secured loan against gold."},
]
messages2 = build_cot_messages(
    "What documents do I need?",
    chat_history=history,
    domain_system_prompt="You are a Gold Loan Agent."
)
assert "Gold Loan Agent" in messages2[0]["content"]
assert messages2[1]["role"] == "user"
assert messages2[2]["role"] == "assistant"
assert messages2[-1]["content"] == "What documents do I need?"
print(f"✓ Domain prompt injected into system message")
print(f"✓ Chat history preserved ({len(history)} messages)")
print(f"✓ Latest user message at end")

# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("ALL TESTS PASSED ✓")
print("=" * 60)
