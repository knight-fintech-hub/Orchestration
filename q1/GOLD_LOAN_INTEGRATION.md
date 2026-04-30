# Gold Loan Agent Integration Guide

## Overview

The **Gold Loan Specialist Agent** is now fully integrated into your Quine API. When users send messages containing gold loan keywords to any TTT endpoint, the system automatically routes to the detailed Gold Loan specialist prompt.

## How It Works

### Flow Diagram

```
User sends message to /ttt/chat or /tts/speak
    ↓
Message text analyzed for keywords
    ↓
Gold loan keywords detected? (gold, loan, pledge, etc.)
    ├─ YES → PromptRoute.GOLD_LOAN triggered
    │         ↓
    │         Load gold_loan_specialist.md prompt
    │         ↓
    │         Qwen generates response following specialist guidelines
    │
    └─ NO → Use other routes (GENERAL, EXTRACTION, SUMMARIZE)
```

## API Endpoints

### 1. Generic Chat (Auto-routes to Gold Loan if keywords detected)

#### POST `/ttt/chat`
```json
{
  "message": "I need a gold loan",
  "chat_id": "optional-session-id"
}
```

**Response:**
```json
{
  "final_answer": "Hello! I'm here to help...",
  "thinking_steps": [...],
  "understanding": "...",
  "chat_id": "uuid"
}
```

**How Gold Loan Prompt is Triggered:**
- Keywords detected: "gold", "loan"
- System automatically switches to `gold_loan_specialist.md` prompt
- Qwen follows specialist guidelines (warm tone, 1-2 sentences, asks one question, etc.)

---

### 2. Streaming Chat (Auto-routes)

#### POST `/ttt/chat/stream`
```json
{
  "message": "I want to pledge my gold ornaments",
  "chat_id": "optional-session-id"
}
```

**Returns:** Server-Sent Events (streaming tokens)

---

### 3. **Dedicated Gold Loan Endpoint** (Recommended for Gold Loan calls)

#### POST `/ttt/gold-loan/chat`
```json
{
  "customer_name": "Rajesh Kumar",
  "message": "I'm interested in a gold loan",
  "chat_id": "optional-session-id",
  "temperature": 0.6,
  "max_new_tokens": 512
}
```

**Response:**
```json
{
  "final_answer": "Hello, may I speak with Rajesh Kumar?...",
  "thinking_steps": [...],
  "understanding": "...",
  "chat_id": "uuid",
  "customer_name": "Rajesh Kumar",
  "agent_type": "gold_loan_specialist"
}
```

**Advantage:** Explicitly routes to Gold Loan specialist, includes customer name tracking

---

### 4. Streaming Gold Loan Chat

#### POST `/ttt/gold-loan/chat/stream`
```json
{
  "customer_name": "Rajesh Kumar",
  "message": "I have some gold jewelry to pledge"
}
```

---

## Keywords That Trigger Gold Loan Prompt

```python
["gold", "loan", "ornament", "purity", "carat", "ltv", "emi", "pledge",
 "gold loan", "pledge gold", "borrow", "interest rate", "tenure", "jewellery",
 "gold jewelry", "loan amount", "loan application", "knight fintech", "pranil",
 "financial assistance", "gold against"]
```

If user message contains ANY of these keywords → Gold Loan specialist prompt is used.

---

## Other Endpoints (Unchanged)

- **POST `/extract/text`** - Text extraction
- **POST `/extract/audio`** - Audio → STT → LLM
- **POST `/tts/speak`** - Text → LLM → TTS
- **POST `/pipeline/voice`** - Audio → STT → LLM → TTS
- **GET `/ttt/sessions`** - List all sessions
- **GET `/ttt/sessions/{chat_id}`** - Get session history
- **DELETE `/ttt/sessions/{chat_id}`** - Delete session

---

## Configuration

### System Prompt Loading

The Gold Loan specialist prompt is loaded from:
```
q1/prompts/gold_loan_specialist.md
```

**Loading Logic in `ttt_orchestrator.py`:**
```python
def _load_gold_loan_prompt() -> str:
    """Load detailed Gold Loan Specialist prompt from file"""
    try:
        with open("q1/prompts/gold_loan_specialist.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        logger.warning("gold_loan_specialist.md not found, using fallback")
        return "You are a professional Gold Loan Agent AI..."
```

If file is missing, a fallback prompt is used.

---

## Prompt Behavior

When Gold Loan keywords are detected, the Qwen model receives:

1. **System Prompt** = Contents of `gold_loan_specialist.md` (complete call flow, rules, branches)
2. **User Message** = Customer's query
3. **Temperature** = 0.6 (lower for consistency)
4. **Top-P** = 0.8 (focused sampling)

The model then generates responses following:
- ✅ Warm, respectful, patient tone
- ✅ 1-2 sentences max per response
- ✅ One question at a time
- ✅ Node-based call flow
- ✅ Branch logic for different outcomes
- ✅ Compliance guardrails

---

## Example Conversation Flow

```
1. User: "I need a gold loan"
   ↓ Detects "gold loan" keyword
   ↓ Routes to Gold Loan specialist
   ↓ System prompt loaded

2. Response from Qwen (following prompt):
   "Hello, may I speak with you regarding a gold loan?
    I'm Pranil, a Financial Assistance Specialist at Knight Fintech AI.
    Are you available for a quick discussion?"

3. User: "Yes, I'm available"
   ↓ Continues with next node in call flow

4. Response:
   "Great! This call is to understand your financial needs
    and check if a Gold Loan could be helpful for you.
    Would you be interested in exploring this?"

... (continues through call nodes until outcome is reached)
```

---

## Testing

### Via cURL

```bash
# Generic chat with gold loan keyword
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to get a gold loan for my business",
    "temperature": 0.6
  }'

# Dedicated Gold Loan endpoint
curl -X POST http://127.0.0.1:1224/ttt/gold-loan/chat \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Rajesh Kumar",
    "message": "I have gold jewelry to pledge"
  }'

# Streaming
curl -X POST http://127.0.0.1:1224/ttt/gold-loan/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Rajesh Kumar",
    "message": "Tell me about your gold loan process"
  }' \
  -N
```

### Via Python Requests

```python
import requests
import json

url = "http://127.0.0.1:1224/ttt/gold-loan/chat"
payload = {
    "customer_name": "Rajesh Kumar",
    "message": "I'm interested in getting a gold loan",
    "temperature": 0.6
}

response = requests.post(url, json=payload)
print(json.dumps(response.json(), indent=2))
```

---

## Files Modified/Created

| File | Change |
|------|--------|
| `q1/prompts/gold_loan_specialist.md` | ✨ Created - Detailed specialist prompt |
| `q1/services/ttt_orchestrator.py` | 🔄 Updated - Load prompt from file, enhanced keywords |
| `q1/api.py` | ✨ Added - New Gold Loan endpoints |
| `q1/services/gold_loan_agent.py` | ✨ Created - Standalone agent (optional) |
| `q1/services/gold_loan_api.py` | ✨ Created - Flask wrapper (optional) |

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Server                        │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  /ttt/chat  /ttt/chat/stream  /ttt/gold-loan/*  (etc)  │
│        ↓           ↓                   ↓                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │      TTT Orchestrator (ttt_orchestrator.py)      │    │
│  │                                                   │    │
│  │  1. Analyze message keywords                     │    │
│  │  2. Detect route (GOLD_LOAN, GENERAL, etc)      │    │
│  │  3. Load appropriate system prompt               │    │
│  │  ├─→ GOLD_LOAN: gold_loan_specialist.md        │    │
│  │  ├─→ EXTRACTION: data extraction prompt         │    │
│  │  ├─→ GENERAL: generic assistant prompt          │    │
│  │  └─→ SUMMARIZE: summary prompt                  │    │
│  │  4. Pass to Qwen with CoT messages              │    │
│  │  5. Stream/return response                       │    │
│  └─────────────────────────────────────────────────┘    │
│                      ↓                                    │
│  ┌─────────────────────────────────────────────────┐    │
│  │         Qwen Model (via GPU Manager)             │    │
│  │  - FP16 precision                                │    │
│  │  - A6000 GPU optimization                       │    │
│  │  - Batched inference                            │    │
│  └─────────────────────────────────────────────────┘    │
│                      ↓                                    │
│  ┌─────────────────────────────────────────────────┐    │
│  │       Response (JSON / Streaming Tokens)         │    │
│  └─────────────────────────────────────────────────┘    │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

---

## Summary

✅ **Gold Loan prompt is integrated into your existing API**
✅ **Automatically triggered when gold loan keywords detected**
✅ **Works with all TTT endpoints** (`/ttt/chat`, `/tts/speak`, `/pipeline/voice`, etc.)
✅ **Dedicated endpoints for explicit gold loan calls**
✅ **Maintains conversation history per session**
✅ **Supports both streaming and non-streaming responses**

**To start using:**

1. **Generic approach** - Just send gold loan queries to existing endpoints
2. **Explicit approach** - Use `/ttt/gold-loan/chat` for dedicated Gold Loan calls
