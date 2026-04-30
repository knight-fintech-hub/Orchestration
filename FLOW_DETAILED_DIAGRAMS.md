# 🎨 Visual Flow Diagrams

## Scenario 1: Gold Loan Query ✅

```
┌─────────────────────────────────────────────────────────────────┐
│  USER ASKS: "I need a gold loan"                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  API: POST /ttt/chat                                            │
│  {                                                              │
│    "message": "I need a gold loan"                             │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  KEYWORD ANALYSIS                                               │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│  Message (lowercased):                                         │
│  "i need a gold loan"                                          │
│                                                                 │
│  Check against GOLD_LOAN keywords:                             │
│  ✅ "gold" FOUND!                                              │
│                                                                 │
│  Result: GOLD_LOAN Route Detected                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  LOAD SYSTEM PROMPT                                             │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  📄 gold_loan_specialist.md loaded (Full 2000+ lines)          │
│                                                                 │
│  Key behaviors:                                                │
│  • Warm, respectful tone                                       │
│  • 1-2 sentences max                                           │
│  • One question at a time                                      │
│  • Follow 9-node call flow                                     │
│  • Track customer requirements                                 │
│  • Record call outcomes                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  BUILD MESSAGES FOR QWEN                                        │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  [                                                              │
│    {                                                            │
│      "role": "system",                                         │
│      "content": "You are Pranil, a Financial Assistance...    │
│                 [FULL SPECIALIST PROMPT - 2000+ lines]"       │
│    },                                                           │
│    {                                                            │
│      "role": "user",                                           │
│      "content": "I need a gold loan"                          │
│    }                                                            │
│  ]                                                              │
│                                                                 │
│  Parameters:                                                    │
│  • temperature: 0.6  (consistent responses)                    │
│  • top_p: 0.8        (focused sampling)                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  🤖 QWEN MODEL GENERATION                                       │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  Qwen2.5-7B-Instruct (FP16, A6000 GPU)                        │
│                                                                 │
│  Given system prompt about specialist role,                    │
│  Generates response following guidelines:                      │
│                                                                 │
│  ✅ Following Node 1 (Greeting & Permission)                  │
│  ✅ Warm tone                                                  │
│  ✅ 1-2 sentences only                                         │
│  ✅ Professional manner                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  RESPONSE GENERATED                                             │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  🗣️  "Hello! I'm Pranil, a Financial Assistance Specialist    │
│       at Knight Fintech AI. I'm here to help you understand   │
│       if a Gold Loan can be the right solution for your       │
│       financial needs. May I ask your name?"                  │
│                                                                 │
│  ✅ Warm and professional                                      │
│  ✅ Identifies as specialist                                   │
│  ✅ Asks one question (name)                                   │
│  ✅ Following call flow                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  RESPONSE SAVED & RETURNED                                      │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  Session created: uuid-12345                                   │
│  Messages saved to database                                    │
│                                                                 │
│  HTTP 200 OK                                                    │
│  {                                                              │
│    "final_answer": "Hello! I'm Pranil...",                    │
│    "chat_id": "uuid-12345",                                    │
│    "thinking_steps": [...],                                    │
│    "understanding": "Customer asking about gold loan"          │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ✅ FLOW COMPLETE                                               │
│                                                                 │
│  Result: GOLD LOAN SPECIALIST ENGAGED                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Scenario 2: Home Loan Query ❌ (Does NOT trigger Gold Loan)

```
┌─────────────────────────────────────────────────────────────────┐
│  USER ASKS: "How do I get a home loan?"                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  API: POST /ttt/chat                                            │
│  {                                                              │
│    "message": "How do I get a home loan?"                      │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  KEYWORD ANALYSIS                                               │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│  Message (lowercased):                                         │
│  "how do i get a home loan?"                                   │
│                                                                 │
│  Check against GOLD_LOAN keywords:                             │
│  ❌ "gold"? NO                                                 │
│  ❌ "ornament"? NO                                             │
│  ❌ "jewellery"? NO                                            │
│  ❌ "pledge"? NO                                               │
│  ❌ "carat"? NO                                                │
│  ❌ "gold loan"? NO                                            │
│  ❌ "gold against"? NO                                         │
│  [... other gold keywords ... all NO ...]                      │
│                                                                 │
│  Check against EXTRACTION keywords:                            │
│  ❌ "extract"? NO                                              │
│  [... etc ...]                                                 │
│                                                                 │
│  Check against SUMMARIZE keywords:                             │
│  ❌ "summarize"? NO                                            │
│  [... etc ...]                                                 │
│                                                                 │
│  Result: ✅ NO KEYWORDS MATCHED → DEFAULT TO GENERAL           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  LOAD SYSTEM PROMPT                                             │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  📄 GENERAL route selected                                     │
│                                                                 │
│  System Prompt:                                                │
│  "You are a helpful AI assistant. Think step by step          │
│   before providing your answer."                               │
│                                                                 │
│  ❌ gold_loan_specialist.md NOT loaded                         │
│  ❌ No specialist guidelines                                   │
│  ❌ Generic behavior instead                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  BUILD MESSAGES FOR QWEN                                        │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  [                                                              │
│    {                                                            │
│      "role": "system",                                         │
│      "content": "You are a helpful AI assistant..."           │
│    },                                                           │
│    {                                                            │
│      "role": "user",                                           │
│      "content": "How do I get a home loan?"                   │
│    }                                                            │
│  ]                                                              │
│                                                                 │
│  Parameters:                                                    │
│  • temperature: 0.7  (default)                                 │
│  • top_p: 0.9        (default)                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  🤖 QWEN MODEL GENERATION                                       │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  Given generic assistant system prompt,                        │
│  Generates general response about home loans:                  │
│                                                                 │
│  ✅ Generic helpful tone                                       │
│  ❌ NOT following specialist call flow                         │
│  ❌ Longer response (no 1-2 sentence limit)                    │
│  ❌ Multiple questions/points (not one at a time)              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  RESPONSE GENERATED                                             │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  🗣️  "Home loans are typically provided by banks and          │
│       financial institutions. Here are the general steps:      │
│       1. Check your eligibility (income, credit score, etc.)  │
│       2. Gather required documents (salary slips, tax...)     │
│       3. Apply with a bank or housing finance company         │
│       4. Get property valued                                   │
│       5. Complete approval and documentation                  │
│       6. Disbursal of funds                                    │
│       The interest rates and tenure vary by lender. Would     │
│       you like more information about any specific step?"     │
│                                                                 │
│  ❌ NOT following specialist guidelines                        │
│  ✅ Generic helpful response                                   │
│  ❌ Multiple paragraphs (not 1-2 sentences)                    │
│  ❌ Informational, not call flow                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  RESPONSE SAVED & RETURNED                                      │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│                                                                 │
│  Session created: uuid-67890                                   │
│  Messages saved to database                                    │
│                                                                 │
│  HTTP 200 OK                                                    │
│  {                                                              │
│    "final_answer": "Home loans are typically provided by...",  │
│    "chat_id": "uuid-67890",                                    │
│    "thinking_steps": [...],                                    │
│    "understanding": "Customer asking about home loan process"  │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ✅ FLOW COMPLETE                                               │
│                                                                 │
│  Result: GENERIC ASSISTANT ENGAGED (NOT Gold Loan Specialist)  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📊 Side-by-Side Comparison

```
╔════════════════════════════════╦════════════════════════════════╗
║   GOLD LOAN QUERY              ║   HOME LOAN QUERY              ║
╠════════════════════════════════╬════════════════════════════════╣
║ Input:                         ║ Input:                         ║
║ "I need a gold loan"           ║ "How do I get a home loan?"    ║
╠════════════════════════════════╬════════════════════════════════╣
║ Keywords Found:                ║ Keywords Found:                ║
║ ✅ "gold"                       ║ ❌ NONE                        ║
╠════════════════════════════════╬════════════════════════════════╣
║ Route Detected:                ║ Route Detected:                ║
║ GOLD_LOAN                      ║ GENERAL (default)              ║
╠════════════════════════════════╬════════════════════════════════╣
║ System Prompt:                 ║ System Prompt:                 ║
║ gold_loan_specialist.md        ║ "You are a helpful AI..."      ║
║ (2000+ lines)                  ║ (generic)                      ║
╠════════════════════════════════╬════════════════════════════════╣
║ Tone:                          ║ Tone:                          ║
║ Warm, professional specialist  ║ Helpful, neutral assistant     ║
╠════════════════════════════════╬════════════════════════════════╣
║ Response Format:               ║ Response Format:               ║
║ 1-2 sentences max              ║ Normal (multiple paragraphs)   ║
║ One question at a time         ║ Multiple points/questions      ║
║ Call flow (Node 1, 2, 3...)    ║ Informational                  ║
╠════════════════════════════════╬════════════════════════════════╣
║ Example Response:              ║ Example Response:              ║
║ "Hello! I'm Pranil, a          ║ "Home loans are typically      ║
║  Financial Assistance          ║  provided by banks and...      ║
║  Specialist at Knight Fintech  ║  [6 numbered steps]            ║
║  AI. Are you available for a   ║  Would you like more info?"    ║
║  quick discussion?"            ║                                ║
╠════════════════════════════════╬════════════════════════════════╣
║ Temperature:                   ║ Temperature:                   ║
║ 0.6 (consistent)               ║ 0.7 (default)                  ║
║ Top-P: 0.8 (focused)           ║ Top-P: 0.9 (diverse)           ║
╠════════════════════════════════╬════════════════════════════════╣
║ Call Tracking:                 ║ Call Tracking:                 ║
║ ✅ Tracks requirements         ║ ❌ No tracking                 ║
║ ✅ Records outcomes            ║ ❌ No outcomes                 ║
║ ✅ Follows nodes/branches      ║ ❌ No branches                 ║
╠════════════════════════════════╬════════════════════════════════╣
║ Result:                        ║ Result:                        ║
║ 🏦 SPECIALIST ACTIVATED        ║ 🤖 GENERIC ASSISTANT           ║
╚════════════════════════════════╩════════════════════════════════╝
```

---

## 🎯 Key Decision Points

```
MESSAGE ARRIVES
    ↓
    ┌──────────────────────────────────────────────────┐
    │ KEYWORD DETECTION LOGIC                          │
    │                                                  │
    │ For each keyword in message:                    │
    │   Check against GOLD_LOAN keywords              │
    │   Check against EXTRACTION keywords             │
    │   Check against SUMMARIZE keywords              │
    │                                                  │
    │ Result: Find FIRST matching route               │
    └──────────────────────────────────────────────────┘
    ↓
    ┌─────────────────┬──────────────────────────────┐
    │                 │                              │
    │ GOLD_LOAN       │ OTHER / NO MATCH             │
    │ keyword found?  │                              │
    │                 │                              │
    ├─ YES ────→ Route: GOLD_LOAN                   │
    │            Load: Specialist Prompt             │
    │            Behavior: 1-2 sentences             │
    │            Call Flow: Follow nodes             │
    │                                                │
    └─ NO ────────────→ Default: GENERAL            │
                       Load: Generic Prompt          │
                       Behavior: Normal              │
                       Call Flow: None               │
```

---

## 🔐 Keyword Safety Check

Updated keywords to prevent false positives:

```python
# GOLD_LOAN keywords (ONLY gold-specific)
gold_keywords = [
    "gold",           # 🔑 Direct mention of gold
    "ornament",       # 🔑 Gold ornament
    "jewellery",      # 🔑 Jewelry
    "pledge",         # 🔑 Pledging gold
    "carat",          # 🔑 Gold purity measure
    "gold loan",      # 🔑 Explicit phrase
    "gold against",   # 🔑 Explicit phrase
]

# NO longer includes bare "loan"
# This prevents: "home loan", "personal loan", "business loan"
# from triggering Gold Loan specialist

# Examples that WON'T trigger anymore:
❌ "How to get a home loan?"
❌ "Personal loan options?"
❌ "What about business loans?"

# Examples that WILL trigger:
✅ "I need a gold loan"
✅ "Pledge my ornaments"
✅ "What is the carat requirement?"
✅ "Gold mortgage options?"
```

---

## ✅ Conclusion

```
User: "How do I get a home loan?"
    ↓
System: "No gold keywords found"
    ↓
Route: GENERAL (not GOLD_LOAN)
    ↓
Prompt: Generic assistant
    ↓
Response: "Home loans are typically provided by banks..."
    ↓
Result: ✅ Correct! Not activating Gold Loan specialist
```
