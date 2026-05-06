"""
Chain of Thought (CoT) Engine
------------------------------
Structures the model's reasoning into:
  1. Problem understanding
  2. Step-by-step breakdown
  3. Final answer

The CoT prompt forces the model to reason explicitly before answering.
The parser then extracts steps and final answer from the raw output.
"""

import re
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__) 




# ---------------------------------------------------------------------------
# CoT system prompt — injected for every request
# ---------------------------------------------------------------------------

COT_SYSTEM_PROMPT = """You are a precise, step-by-step reasoning assistant.

When answering ANY question, you MUST follow this exact format:

UNDERSTAND:
[Restate the problem in your own words in 1-2 sentences]

STEPS:
Step 1: [First reasoning step]
Step 2: [Second reasoning step]
Step 3: [Continue as needed...]

ANSWER:
[Your final, concise answer based on the steps above]

Rules:
- Never skip the UNDERSTAND, STEPS, or ANSWER sections.
- Each step must build on the previous one.
- The ANSWER must directly follow from the STEPS.
- Think carefully before each step.
- Do not repeat the question in the ANSWER section.
"""


# ---------------------------------------------------------------------------
# CoT prompt builder
# ---------------------------------------------------------------------------

def build_cot_messages(
    user_text: str,
    chat_history: Optional[List[Dict[str, str]]] = None,
    domain_system_prompt: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Build messages list with CoT system prompt.
    Optionally prepends a domain-specific system prompt before CoT instructions.
    """
    system_content = ""
    if domain_system_prompt:
        system_content = f"{domain_system_prompt}\n\n"
    system_content += COT_SYSTEM_PROMPT

    messages = [{"role": "system", "content": system_content}]

    if chat_history:
        messages.extend(chat_history)

    messages.append({"role": "user", "content": user_text})
    return messages


# ---------------------------------------------------------------------------
# CoT response parser
# ---------------------------------------------------------------------------



class CoTResult:
    def __init__(
        self,
        raw: str,
        understanding: str,
        steps: List[str],
        final_answer: str,
    ):
        self.raw = raw
        self.understanding = understanding
        self.steps = steps
        self.final_answer = final_answer
        self.step_count = len(steps)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "understanding": self.understanding,
            "thinking_steps": self.steps,
            "final_answer": self.final_answer,
            "step_count": len(self.steps),
        }


def parse_cot_response(raw: str) -> CoTResult:
    """
    Parse the model output into structured CoT components.
    Falls back gracefully if the model doesn't follow the format exactly.
    """
    # Strip <think> tags (DeepSeek-style internal reasoning)
    cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()

    # Extract UNDERSTAND section
    understanding = ""
    understand_match = re.search(
        r"UNDERSTAND:\s*(.*?)(?=STEPS:|ANSWER:|$)", cleaned, re.DOTALL | re.IGNORECASE
    )
    if understand_match:
        understanding = understand_match.group(1).strip()

    # Extract STEPS section
    steps: List[str] = []
    steps_match = re.search(
        r"STEPS:\s*(.*?)(?=ANSWER:|$)", cleaned, re.DOTALL | re.IGNORECASE
    )
    if steps_match:
        steps_block = steps_match.group(1).strip()
        # Match "Step N: ..." lines
        step_lines = re.findall(r"Step\s*\d+\s*:\s*(.+?)(?=Step\s*\d+\s*:|$)", steps_block, re.DOTALL | re.IGNORECASE)
        steps = [s.strip() for s in step_lines if s.strip()]
        # Fallback: split by newline if no Step N: pattern found
        if not steps:
            steps = [line.strip() for line in steps_block.split("\n") if line.strip()]

    # Extract ANSWER section
    final_answer = ""
    answer_match = re.search(
        r"ANSWER:\s*(.*?)$", cleaned, re.DOTALL | re.IGNORECASE
    )
    if answer_match:
        final_answer = answer_match.group(1).strip()

    # Fallback: if parsing failed entirely, use full cleaned text as answer
    if not final_answer and not steps:
        logger.warning("CoT parsing failed — using raw response as final answer")
        final_answer = cleaned

    return CoTResult(
        raw=raw,
        understanding=understanding,
        steps=steps,
        final_answer=final_answer,
    )
