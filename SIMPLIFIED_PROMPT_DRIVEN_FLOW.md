# 📋 SIMPLIFIED FLOW - LLM-Driven Behavior

## New Approach

Instead of keyword-based routing, **ALL user input goes through the comprehensive prompt**. The LLM intelligently decides how to respond based on the prompt guidance.

---

## 🔄 Simplified Flow

```
ANY USER INPUT
    ↓
┌──────────────────────────────────────────────────┐
│  POST /ttt/chat                                  │
│  POST /tts/speak                                 │
│  POST /pipeline/voice                            │
│  POST /extract/text                              │
│  (Any TTT endpoint)                              │
└──────────────────────────────────────────────────┘
    ↓
┌──────────────────────────────────────────────────┐
│  TTT ORCHESTRATOR                                │
│  ├─ Minimal keyword check:                       │
│  │  └─ Only for EXTRACTION/SUMMARIZE routes     │
│  │                                               │
│  ├─ Route decision:                              │
│  │  ├─ "extract"/"parse" keywords? → EXTRACTION │
│  │  ├─ "summarize"/"brief" keywords? → SUMMARIZE│
│  │  └─ Everything else? → GENERAL               │
│  │                                               │
│  └─ Load system prompt:                          │
│     └─ GENERAL route uses:                       │
│        → Comprehensive specialist prompt        │
│        → From q1/prompts/gold_loan_specialist.md │
└──────────────────────────────────────────────────┘
    ↓
┌──────────────────────────────────────────────────┐
│  SYSTEM PROMPT SENT TO QWEN                      │
│  ────────────────────────────────────────────────│
│  Content: Complete specialist prompt (2000+ lines)│
│                                                  │
│  The prompt contains:                            │
│  ✅ Handling for loan questions                  │
│  ✅ Guidance on what to respond to               │
│  ✅ Call flow for interested customers           │
│  ✅ How to deflect non-relevant questions        │
│  ✅ Tone and style guidelines                    │
│  ✅ Outcome tracking                             │
│                                                  │
│  LLM reads prompt and UNDERSTANDS:               │
│  • What it should focus on                       │
│  • How to handle different requests              │
│  • When to ask clarifying questions              │
│  • How to respond professionally                 │
└──────────────────────────────────────────────────┘
    ↓
┌──────────────────────────────────────────────────┐
│  BUILD MESSAGES FOR QWEN                         │
│  ────────────────────────────────────────────────│
│  [                                               │
│    {                                             │
│      "role": "system",                           │
│      "content": "You are Pranil, a Financial... │
│                [FULL SPECIALIST PROMPT]          │
│    },                                            │
│    {                                             │
│      "role": "user",                             │
│      "content": "[USER INPUT - ANY TOPIC]"      │
│    },                                            │
│    ... [chat history if session exists] ...      │
│  ]                                               │
└──────────────────────────────────────────────────┘
    ↓
┌──────────────────────────────────────────────────┐
│  QWEN PROCESSES                                  │
│  ────────────────────────────────────────────────│
│  Temperature: 0.7                                │
│  Top-P: 0.9                                      │
│                                                  │
│  LLM intelligently decides:                      │
│                                                  │
│  If user asks about loans:                       │
│  → Respond as specialist                         │
│  → Follow call flow from prompt                  │
│  → Ask relevant questions                        │
│                                                  │
│  If user asks about home loans:                  │
│  → Prompt guides to acknowledge but refocus      │
│  → Or respond helpfully with caveat              │
│  → Decide based on prompt content                │
│                                                  │
│  If user asks unrelated topic:                   │
│  → Prompt tells how to handle                    │
│  → Redirect or respond appropriately             │
│                                                  │
│  LLM DECIDES INTELLIGENTLY, not by keywords ✅   │
└──────────────────────────────────────────────────┘
    ↓
┌──────────────────────────────────────────────────┐
│  RESPONSE GENERATED                              │
│  ────────────────────────────────────────────────│
│  Response is guided by the comprehensive prompt, │
│  not by keyword matching                         │
│                                                  │
│  Examples based on PROMPT GUIDANCE (not keywords)│
│                                                  │
│  User: "I need a gold loan"                     │
│  → Prompt guides: Respond as specialist        │
│  → Response: "Hello! I'm Pranil..."             │
│                                                  │
│  User: "How do I get a home loan?"              │
│  → Prompt guides: Can acknowledge but refocus   │
│  → Response: "That's outside my specialty, but..│
│            I can help with secured loans..."    │
│                                                  │
│  User: "What is 2+2?"                           │
│  → Prompt guides: Redirect professionally       │
│  → Response: "I'm here to help with financial   │
│            assistance questions..."             │
└──────────────────────────────────────────────────┘
    ↓
┌──────────────────────────────────────────────────┐
│  SAVE & RETURN                                   │
│  ────────────────────────────────────────────────│
│  Save to session database                        │
│  Return response (JSON or streaming)             │
│  ────────────────────────────────────────────────│
│  {                                               │
│    "final_answer": "[LLM Response]",             │
│    "chat_id": "uuid-xyz",                        │
│    "thinking_steps": [...]                       │
│  }                                               │
└──────────────────────────────────────────────────┘
```

---

## 📊 Comparison: Old vs New

| Aspect | Old Approach | New Approach |
|--------|-------------|--------------|
| **Routing** | Keyword-based (gold/ornament/pledge) | Minimal (only EXTRACT/SUMMARIZE) |
| **Gold Loan Activation** | If keywords found | Always loaded (GENERAL route) |
| **Intelligence** | Rule-based keywords | LLM-driven context understanding |
| **Flexibility** | Limited to predefined keywords | Fully flexible via prompt |
| **False Positives** | Possible (e.g., "home loan") | No - LLM understands context |
| **Prompt Guidance** | Only for matched route | Always for all queries |
| **Responsibility** | System decides what's relevant | LLM reads prompt and decides |
| **Terminology** | Must say "gold loan" specifically | Can say any loan type naturally |

---

## 🎯 Examples: How LLM Uses Prompt

### Example 1: Gold Loan Query

```
User: "I need money for business, have gold"
                  ↓
System Prompt Loaded: Comprehensive specialist prompt
                  ↓
LLM reads prompt and understands:
• Purpose: Help with gold loans
• Tone: Warm, professional
• Approach: Ask about needs, then position solution
                  ↓
LLM Response (guided by prompt):
"Hello! I'm here to help with your financial needs.
 You mentioned you have gold - excellent! 
 Could you tell me more about how much capital 
 you're looking to secure?"
                  ↓
✅ Appropriate response via PROMPT, not keywords
```

---

### Example 2: Home Loan Query

```
User: "How do I get a home loan?"
                  ↓
System Prompt Loaded: Comprehensive specialist prompt
                  ↓
LLM reads prompt and understands:
• Purpose: Financial assistance specialist (broad)
• Guidance: Help with relevant queries
• Tone: Professional
                  ↓
LLM Response (guided by prompt):
"I appreciate your question. My specialty is 
 secured loans, particularly gold-backed options. 
 For home loans, you might want to check with 
 housing finance specialists. That said, if you 
 have gold and need funds for any purpose, 
 I can definitely help with that!"
                  ↓
✅ Intelligent response via PROMPT understanding
```

---

### Example 3: Unrelated Query

```
User: "What is the weather today?"
                  ↓
System Prompt Loaded: Comprehensive specialist prompt
                  ↓
LLM reads prompt and understands:
• Purpose: Financial specialist, not general assistant
• Guidance: Redirect non-relevant questions
                  ↓
LLM Response (guided by prompt):
"I'm a Financial Assistance Specialist here to help 
 with your financial needs and solutions. 
 For weather information, you might want to check 
 a weather service. Is there anything financial 
 I can help you with?"
                  ↓
✅ Professional redirect via PROMPT understanding
```

---

## ✨ Key Differences

### ❌ OLD APPROACH (Keyword-based)
```
User Query
    ↓
System checks: Contains "gold"? Contains "pledge"?
    ↓
IF YES → Activate Gold Loan specialist
IF NO → Use generic prompt
    ↓
Limited intelligence, rule-based
```

### ✅ NEW APPROACH (Prompt-driven)
```
User Query (ANY content, ANY terminology)
    ↓
System loads: Comprehensive specialist prompt
    ↓
Prompt sent to LLM
    ↓
LLM reads prompt and UNDERSTANDS:
• What it should help with
• How to handle different scenarios
• How to respond professionally
    ↓
LLM intelligently responds based on:
• Input context
• Prompt guidance
• Conversation history
    ↓
Full intelligence, context-aware
```

---

## 🔧 Implementation Details

### What Changed

**ttt_orchestrator.py:**
```python
# OLD: Had 18+ gold-specific keywords
ROUTE_KEYWORDS[GOLD_LOAN] = ["gold", "ornament", "pledge", ...]

# NEW: Minimal keywords, only for specific routes
ROUTE_KEYWORDS = {
    EXTRACTION: ["extract", "parse", "json", ...],
    SUMMARIZE: ["summarize", "brief", ...],
    # NO GOLD_LOAN route anymore
}

# OLD: detect_route() checked for gold keywords
def detect_route(text):
    if "gold" in text:
        return GOLD_LOAN
    ...

# NEW: Only check for special routes
def detect_route(text):
    # Check only EXTRACTION and SUMMARIZE
    # Everything else → GENERAL (which loads specialist prompt)
    return GENERAL  # Default
```

**api.py:**
```python
# OLD: Had dedicated endpoints
POST /ttt/gold-loan/chat
POST /ttt/gold-loan/chat/stream

# NEW: Removed dedicated endpoints
# All requests go through standard endpoints
POST /ttt/chat           # Loads specialist prompt
POST /ttt/chat/stream    # Loads specialist prompt
```

---

## 🎯 How LLM Behavior is Guided

The comprehensive prompt (2000+ lines) tells LLM:

```
From the prompt:

"Your role is to speak with customers and 
 understand their financial needs..."

"Communication Style:
 - Warm, Respectful, Patient, Professional
 - Maximum 1-2 sentences per response
 - Ask one question at a time"

"Conversation Rules:
 - Never push aggressively
 - Sound helpful, not sales-driven
 - Listen carefully to understand needs"

"Compliance Guardrails:
 - No false promises
 - Be transparent about process"

"If customer asks about something outside
 your scope, help redirect or transfer..."
```

LLM reads this and **UNDERSTANDS how to behave**, regardless of keywords!

---

## ✅ Benefits

✅ **No keyword limitations** - Any terminology works
✅ **Context-aware** - LLM understands situations, not just keywords
✅ **Flexible** - Handles "gold loans", "pledging gold", "securing funds with gold", etc.
✅ **Intelligent** - LLM decides based on prompt understanding
✅ **No false positives** - Doesn't trigger on unrelated "loan" mentions
✅ **Natural conversations** - Users can speak naturally
✅ **Scalable** - Add more scenarios by updating prompt, not code
✅ **Simpler implementation** - Less routing logic needed

---

## 🚀 How to Use

All endpoints work the same way now:

```bash
# Any input, any phrasing
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -d '{"message": "I have gold jewelry"}'
# → Prompt guides LLM response

curl -X POST http://127.0.0.1:1224/ttt/chat \
  -d '{"message": "Can I borrow against my gold?"}'
# → Prompt guides LLM response

curl -X POST http://127.0.0.1:1224/ttt/chat \
  -d '{"message": "How do I get a home loan?"}'
# → Prompt guides LLM response (redirect if needed)

curl -X POST http://127.0.0.1:1224/ttt/chat \
  -d '{"message": "I need secured financing"}'
# → Prompt guides LLM response
```

**No special keywords needed. LLM handles everything intelligently.** ✨

---

## 🎉 Result

```
✅ ANY user input → Goes through specialist prompt
✅ LLM intelligently responds based on PROMPT GUIDANCE
✅ No keyword matching, no routing rules
✅ Full natural language understanding
✅ Professional, context-aware responses
```

This is the **correct approach** for AI systems - let the LLM use the prompt to guide intelligent behavior! 🚀
