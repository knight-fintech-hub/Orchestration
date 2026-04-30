"""
Prompt Loan Agent - Flask API Integration
Provides REST endpoints for Prompt Loan Specialist calls
"""

import asyncio
import json
from flask import Flask, request, jsonify
from q1.services.prompt_loan_agent import PromptLoanAgent, CallOutcome
from q1.adapters.llm_adapter import LLMAdapter
from q1.services.ttt_orchestrator import TTTOrchestrator

app = Flask(__name__)

# Global agent instance (in production, use session management)
agent: PromptLoanAgent = None


@app.before_request
def initialize_agent():
    """Initialize agent before each request"""
    global agent
    if agent is None:
        orchestrator = TTTOrchestrator(model_path="/path/to/Qwen2.5-7B-Instruct")
        llm_adapter = LLMAdapter(orchestrator)
        agent = PromptLoanAgent(llm_adapter)


@app.route("/prompt-loan/start", methods=["POST"])
async def start_call():
    """
    Start a new Prompt Loan call

    Request JSON:
    {
        "customer_name": "Rajesh Kumar"
    }

    Response:
    {
        "agent_message": "Hello, may I speak with Rajesh Kumar?...",
        "chat_id": "uuid",
        "status": "in_progress"
    }
    """
    try:
        data = request.get_json()
        customer_name = data.get("customer_name")

        if not customer_name:
            return jsonify({"error": "customer_name is required"}), 400

        # Start call
        greeting = await agent.start_call(customer_name)

        return jsonify({
            "agent_message": greeting,
            "chat_id": agent.chat_id,
            "status": agent.call_outcome.value,
            "current_node": agent.current_node.value
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/prompt-loan/respond", methods=["POST"])
async def process_response():
    """
    Process customer response

    Request JSON:
    {
        "customer_message": "Yes, I'm available"
    }

    Response:
    {
        "agent_message": "Great! This call is to...",
        "call_ended": false,
        "call_outcome": "in_progress"
    }
    """
    try:
        data = request.get_json()
        customer_message = data.get("customer_message")

        if not customer_message:
            return jsonify({"error": "customer_message is required"}), 400

        # Process response
        agent_reply = await agent.process_customer_response(customer_message)

        return jsonify({
            "agent_message": agent_reply,
            "call_ended": agent.is_call_ended(),
            "call_outcome": agent.call_outcome.value,
            "current_node": agent.current_node.value
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/prompt-loan/summary", methods=["GET"])
def get_summary():
    """
    Get call summary

    Response:
    {
        "customer_name": "Rajesh Kumar",
        "call_outcome": "Interested – Steps Shared",
        "customer_data": {...},
        "conversation_length": 12
    }
    """
    try:
        summary = agent.get_call_summary()
        return jsonify(summary), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/prompt-loan/reset", methods=["POST"])
def reset_call():
    """Reset call state for new customer"""
    global agent
    orchestrator = TTTOrchestrator(model_path="/path/to/Qwen2.5-7B-Instruct")
    llm_adapter = LLMAdapter(orchestrator)
    agent = PromptLoanAgent(llm_adapter)

    return jsonify({"message": "Call reset successfully"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
