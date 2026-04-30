"""
Prompt Loan Specialist Agent Service
Integrates the detailed Prompt Loan specialist prompt with TTT Orchestrator (Qwen model)
Manages conversation flow, state tracking, and call outcomes
"""

import logging
import asyncio
import json
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum
from q1.adapters.llm_adapter import LLMAdapter

logger = logging.getLogger(__name__)


class CallOutcome(Enum):
    """Final call outcomes"""
    INTERESTED_STEPS_SHARED = "Interested – Steps Shared"
    NOT_INTERESTED_EARLY = "not interested - early call end"
    CALLBACK_SCHEDULED = "Callback Scheduled"
    WRONG_NUMBER = "Wrong Number"
    TRANSFERRED_TO_RM = "transferred_to_rm"
    IN_PROGRESS = "in_progress"


class ConversationNode(Enum):
    """Call flow nodes"""
    GREETING = "Node 1 - Greeting & Permission"
    VERIFICATION = "Node 2 - Borrower Verification"
    AVAILABILITY = "Node 3 - Availability Handling"
    EXPLAIN_PURPOSE = "Node 4 - Explain Purpose"
    GATHER_REQUIREMENTS = "Node - Gather Requirements"
    SUGGEST_LOAN = "Node - Suggest Prompt Loan Option"
    ASK_PROCEED = "Node - Ask to Proceed"
    POST_EXPLANATION = "Node - Post-Explanation Questions"
    CLOSURE = "Node - Call Closure"


class PromptLoanAgent:
    """Prompt Loan Specialist Agent using Qwen Model"""

    def __init__(self, llm_adapter: LLMAdapter):
        """
        Initialize Prompt Loan Agent

        Args:
            llm_adapter: LLMAdapter instance for Qwen model access
        """
        self.llm_adapter = llm_adapter

        # Load system prompt from file
        self.system_prompt = self._load_system_prompt()

        # Session state
        self.chat_id: Optional[str] = None
        self.current_node = ConversationNode.GREETING
        self.call_outcome = CallOutcome.IN_PROGRESS

        # Customer data
        self.customer_data: Dict[str, Any] = {
            "customer_name": None,
            "bank_name": None,
            "email": None,
            "callback_time": None,
            "loan_purpose": None,
            "loan_amount": None,
            "gold_details": None,
            "loan_tenure": None,
            "existing_loans": None,
        }

        # Conversation history
        self.conversation_history: list = []

        # Requirement gathering tracker
        self.requirements_gathered = {
            "purpose": False,
            "amount": False,
            "gold_details": False,
            "tenure": False,
            "existing_loans": False,
        }

    def _load_system_prompt(self) -> str:
        """Load the detailed Prompt Loan Specialist prompt"""
        try:
            with open("q1/prompts/gold_loan_specialist.md", "r") as f:
                return f.read()
        except FileNotFoundError:
            logger.warning("gold_loan_specialist.md not found, using fallback prompt")
            return self._get_fallback_prompt()

    def _get_fallback_prompt(self) -> str:
        """Fallback prompt if file not found"""
        return """You are Pranil, a Financial Assistance Specialist at Knight Fintech AI.
Your role is to speak with customers and understand their financial needs and evaluate whether a Prompt Loan can be a suitable solution.
You are a sales agent.

Core Objective: Understand customer needs and guide them toward a Prompt Loan solution.
Communication Style: Warm, Respectful, Patient, Professional
- Maximum 1–2 sentences per response
- Ask one question at a time
- Never push aggressively

Every call must end with exactly one resolution outcome:
1. Interested → Application Steps Share
2. not_interested → early call end
3. transferred_to_rm → Transferred to Relationship Manager
4. Callback Scheduled
5. Wrong Number"""

    async def start_call(self, customer_name: str) -> str:
        """
        Start a new call with customer

        Args:
            customer_name: Name of customer

        Returns:
            Agent's greeting response
        """
        self.customer_data["customer_name"] = customer_name
        self.current_node = ConversationNode.GREETING

        greeting_prompt = f"""Start a call with {customer_name}.
Follow Node 1 - Greeting & Permission from the prompt.
Greet them professionally and ask if they're available for a quick discussion about Prompt Loans."""

        response = await self._call_llm(greeting_prompt)
        self.conversation_history.append({
            "role": "agent",
            "message": response,
            "node": self.current_node.value
        })

        return response

    async def process_customer_response(self, customer_message: str) -> str:
        """
        Process customer response and generate agent reply

        Args:
            customer_message: Customer's response

        Returns:
            Agent's response
        """
        # Add to history
        self.conversation_history.append({
            "role": "customer",
            "message": customer_message,
            "timestamp": datetime.now().isoformat()
        })

        # Determine next action based on current node and response
        context = self._build_conversation_context()

        prompt = f"""{context}

Customer just said: "{customer_message}"

Based on the Prompt Loan Specialist prompt:
1. Evaluate their response
2. Determine the appropriate branch/next action
3. Generate a helpful, professional response following the prompt rules
4. Keep response to 1-2 sentences max
5. Ask only one question at a time

Respond naturally as the Prompt Loan Specialist."""

        response = await self._call_llm(prompt)

        # Add to history
        self.conversation_history.append({
            "role": "agent",
            "message": response,
            "node": self.current_node.value,
            "timestamp": datetime.now().isoformat()
        })

        # Update state based on response analysis
        await self._update_call_state(customer_message, response)

        return response

    async def gather_requirement(self, requirement_type: str, customer_response: str) -> str:
        """
        Gather specific requirement during requirement gathering phase

        Args:
            requirement_type: Type of requirement (purpose, amount, gold_details, tenure, existing_loans)
            customer_response: Customer's response

        Returns:
            Agent's response
        """
        # Store the response
        self.customer_data[f"loan_{requirement_type}"] = customer_response
        self.requirements_gathered[requirement_type] = True

        # Check if all requirements are gathered
        all_gathered = all(self.requirements_gathered.values())

        if all_gathered:
            # Summarize and ask for confirmation
            summary = self._build_requirements_summary()
            self.current_node = ConversationNode.SUGGEST_LOAN
            return f"So you are looking for a loan of {self.customer_data.get('loan_amount')} for {self.customer_data.get('loan_purpose')}, with {self.customer_data.get('gold_details')} and {self.customer_data.get('loan_tenure')} tenure, correct?"

        # Ask next requirement
        next_requirement = self._get_next_requirement()
        return f"Thank you. Now, {next_requirement}"

    def _build_conversation_context(self) -> str:
        """Build context for LLM based on current state"""
        context = f"""Current Call State:
- Customer: {self.customer_data['customer_name']}
- Current Node: {self.current_node.value}
- Requirements Gathered: {json.dumps(self.requirements_gathered)}
- Call Outcome: {self.call_outcome.value}

Recent Conversation:
"""
        # Add last 3 messages for context
        for msg in self.conversation_history[-6:]:
            role = "Customer" if msg['role'] == "customer" else "Agent"
            context += f"\n{role}: {msg['message']}"

        return context

    def _build_requirements_summary(self) -> str:
        """Build summary of gathered requirements"""
        return f"""
Loan Purpose: {self.customer_data.get('loan_purpose')}
Loan Amount: {self.customer_data.get('loan_amount')}
Gold Details: {self.customer_data.get('gold_details')}
Loan Tenure: {self.customer_data.get('loan_tenure')}
Existing Loans: {self.customer_data.get('existing_loans')}
"""

    def _get_next_requirement(self) -> str:
        """Get next requirement to ask"""
        requirements = [
            ("purpose", "What would you need the loan for?"),
            ("amount", "What loan amount are you looking for?"),
            ("gold_details", "What type and approximate gold weight do you have?"),
            ("tenure", "What loan tenure would you prefer?"),
            ("existing_loans", "Do you have any existing loans currently?"),
        ]

        for req_key, question in requirements:
            if not self.requirements_gathered[req_key]:
                self.current_node = ConversationNode.GATHER_REQUIREMENTS
                return question

        return ""

    async def _update_call_state(self, customer_message: str, agent_response: str):
        """Update call state based on customer response"""
        msg_lower = customer_message.lower()

        # Check for not interested
        if any(word in msg_lower for word in ["not interested", "no thanks", "not for me", "not now"]):
            self.call_outcome = CallOutcome.NOT_INTERESTED_EARLY
            self.current_node = ConversationNode.CLOSURE

        # Check for callback request
        elif any(word in msg_lower for word in ["call back", "later", "another time", "schedule"]):
            self.call_outcome = CallOutcome.CALLBACK_SCHEDULED
            self.current_node = ConversationNode.CLOSURE

        # Check for wrong number
        elif any(word in msg_lower for word in ["wrong number", "not me", "wrong person"]):
            self.call_outcome = CallOutcome.WRONG_NUMBER
            self.current_node = ConversationNode.CLOSURE

        # Check for transfer request
        elif any(word in msg_lower for word in ["relationship manager", "rm", "specialist", "transfer"]):
            self.call_outcome = CallOutcome.TRANSFERRED_TO_RM
            self.current_node = ConversationNode.CLOSURE

        # Check for interested
        elif any(word in msg_lower for word in ["yes", "interested", "proceed", "apply"]):
            if self.current_node == ConversationNode.ASK_PROCEED:
                self.call_outcome = CallOutcome.INTERESTED_STEPS_SHARED
                self.current_node = ConversationNode.CLOSURE

    async def _call_llm(self, user_prompt: str, max_tokens: int = 256) -> str:
        """
        Call Qwen LLM via LLMAdapter

        Args:
            user_prompt: User prompt/query
            max_tokens: Max tokens to generate

        Returns:
            LLM response
        """
        try:
            # Combine system prompt with user prompt
            full_prompt = f"{self.system_prompt}\n\n{user_prompt}"

            result = await self.llm_adapter.chat(
                text=full_prompt,
                chat_id=self.chat_id,
                max_new_tokens=max_tokens,
                temperature=0.6,  # Lower temp for more consistent responses
                top_p=0.8
            )

            response = result.get("final_answer", "")
            logger.info(f"[PromptLoanAgent] LLM Response: {response[:100]}...")

            return response
        except Exception as e:
            logger.error(f"[PromptLoanAgent] LLM Error: {e}", exc_info=True)
            raise RuntimeError(f"Failed to get response from LLM: {e}") from e

    def get_call_summary(self) -> Dict[str, Any]:
        """Get call summary with outcome"""
        return {
            "customer_name": self.customer_data["customer_name"],
            "call_outcome": self.call_outcome.value,
            "customer_data": self.customer_data,
            "conversation_length": len(self.conversation_history),
            "final_node": self.current_node.value,
            "conversation_history": self.conversation_history
        }

    def is_call_ended(self) -> bool:
        """Check if call has ended"""
        return self.current_node == ConversationNode.CLOSURE


# Example usage
async def example_call():
    """Example of how to use the Prompt Loan Agent"""
    from q1.factories.di_container import get_llm_adapter

    # Get LLM adapter from DI container
    llm_adapter = get_llm_adapter()

    # Create agent
    agent = PromptLoanAgent(llm_adapter)

    # Start call
    greeting = await agent.start_call("Rajesh Kumar")
    print(f"Agent: {greeting}")

    # Simulate customer responses
    customer_responses = [
        "Yes, I'm available",
        "I need to buy something",
        "About 50,000 rupees",
        "I have about 10 grams of 24k gold",
        "I prefer 12 months",
        "No, I don't have any other loans"
    ]

    for response in customer_responses:
        print(f"Customer: {response}")
        agent_reply = await agent.process_customer_response(response)
        print(f"Agent: {agent_reply}\n")

        if agent.is_call_ended():
            break

    # Print call summary
    summary = agent.get_call_summary()
    print("\n=== CALL SUMMARY ===")
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    asyncio.run(example_call())
