# 📊 Detailed Flow: "How I get a home loan"

## Scenario: User asks about HOME LOAN (NOT Gold Loan)

```
USER INPUT
   ↓
   Message: "How do I get a home loan?"
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   API ENDPOINT RECEIVED
   ↓
   POST /ttt/chat
   {
     "message": "How do I get a home loan?"
   }
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   TTT ORCHESTRATOR ANALYSIS
   ↓
   1️⃣ Extract keywords from message:
      ["how", "i", "get", "a", "home", "loan"]
   
   2️⃣ Analyze against ROUTE_KEYWORDS:
      
      GOLD_LOAN Keywords:
      ["gold", "loan", "ornament", "purity", "carat", "ltv", 
       "emi", "pledge", "gold loan", "pledge gold", "borrow", 
       "interest rate", "tenure", "jewellery", "gold jewelry", 
       "loan amount", "loan application", "knight fintech", 
       "pranil", "financial assistance", "gold against"]
      ❌ No match (home loan ≠ gold loan)
      
      EXTRACTION Keywords:
      ["extract", "parse", "json", "structured", "fields", "ocr"]
      ❌ No match
      
      SUMMARIZE Keywords:
      ["summarize", "summary", "brief", "tldr", "shorten"]
      ❌ No match
   
   3️⃣ Decision: NO keywords matched
   
   4️⃣ Route Detection: DEFAULT TO GENERAL ROUTE ✓
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   SYSTEM PROMPT SELECTION
   ↓
   Route: GENERAL (Home loan is not our specialty)
   
   System Prompt Loaded:
   ┌─────────────────────────────────────────────────┐
   │ "You are a helpful AI assistant.                │
   │  Think step by step before providing your       │
   │  answer."                                        │
   └─────────────────────────────────────────────────┘
   
   ❌ NOT loaded: gold_loan_specialist.md
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   BUILD MESSAGES FOR QWEN
   ↓
   Message Structure:
   {
     "system": "You are a helpful AI assistant...",
     "user": "How do I get a home loan?",
     "history": [] (if new session)
   }
   
   CoT Messages Built:
   [
     {"role": "system", "content": "You are a helpful AI assistant..."},
     {"role": "user", "content": "How do I get a home loan?"}
   ]
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   PASS TO QWEN MODEL (via GPU Manager)
   ↓
   Model: Qwen2.5-7B-Instruct
   Device: A6000 GPU (FP16 precision)
   Parameters:
   {
     "temperature": 0.7,      # Default (not 0.6)
     "top_p": 0.9,            # Default (not 0.8)
     "max_new_tokens": 512
   }
   
   Tokenize:
   Input tokens: ~15 tokens
   ↓
   Generate Response:
   (512 tokens max)
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   QWEN GENERATES RESPONSE
   ↓
   Since System Prompt = Generic Assistant:
   
   Response Example:
   "Home loans are typically provided by banks and financial
    institutions. Here are the general steps:
    
    1. Check your eligibility (income, credit score, etc.)
    2. Gather required documents (salary slips, tax returns, etc.)
    3. Apply with a bank or housing finance company
    4. Get property valued
    5. Complete approval and documentation
    6. Disbursal of funds
    
    The interest rates and tenure vary by lender. Would you like
    more information about any specific step?"
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   PARSE CoT RESPONSE
   ↓
   Extract:
   - thinking_steps: (reasoning if present)
   - understanding: (what was understood)
   - final_answer: (the actual response)
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   SAVE TO SESSION DB
   ↓
   Create Session (if new):
   - session_id: "uuid-12345"
   - created_at: 2026-04-30
   
   Add Messages:
   - Role: "user"
     Content: "How do I get a home loan?"
     Timestamp: 2026-04-30 10:30:45
   
   - Role: "assistant"
     Content: "Home loans are typically..."
     Timestamp: 2026-04-30 10:30:47
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   RETURN RESPONSE TO CLIENT
   ↓
   JSON Response:
   {
     "final_answer": "Home loans are typically provided...",
     "thinking_steps": [...],
     "understanding": "User asking about home loan process",
     "chat_id": "uuid-12345"
   }
   ↓
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   CLIENT RECEIVES RESPONSE
   ↓
   HTTP 200 OK
   Body: {...response JSON...}
```

---

## ⚖️ Comparison: Gold Loan vs Home Loan

```
┌──────────────────────────────────────────────────────────────────┐
│                    USER MESSAGE: "How do I get..."               │
├────────────────────┬──────────────────────────────────────────────┤
│                    │  "...a GOLD LOAN?"  │  "...a HOME LOAN?"     │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Keywords Found     │ "gold" + "loan"      │ None                  │
│                    │ (Keyword Match ✅)   │ (No Match ❌)          │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Route Selected     │ GOLD_LOAN            │ GENERAL               │
├────────────────────┼──────────────────────┼──────────────────────┤
│ System Prompt      │ gold_loan_            │ "You are a helpful    │
│ Loaded From        │ specialist.md         │ AI assistant..."      │
│                    │ (Full specialist      │ (Generic prompt)      │
│                    │ prompt)               │                       │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Tone              │ Warm, professional    │ Helpful, neutral      │
│                   │ Financial specialist  │ Generic assistant     │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Response Style    │ 1-2 sentences max    │ Normal length         │
│                   │ Ask one question     │ Multiple points       │
│                   │ Call flow format     │ Informational         │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Call Nodes        │ Node 1: Greeting     │ N/A                   │
│ Followed          │ Node 2: Verify       │ (No nodes)            │
│                   │ Node 3: Explain...   │                       │
│                   │ (9 nodes total)      │                       │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Temperature       │ 0.6 (more consistent)│ 0.7 (default)         │
│ Top-P             │ 0.8 (focused)        │ 0.9 (diverse)         │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Example Response  │ "Hello, may I speak  │ "Home loans are       │
│ Start             │ with you regarding a │ typically provided    │
│                   │ gold loan?"          │ by banks and..."      │
└────────────────────┴──────────────────────┴──────────────────────┘
```

---

## 🔍 Detailed Keyword Analysis

### User Message: "How do I get a home loan?"

**Step-by-step keyword matching:**

```python
message = "How do I get a home loan?"
lower_message = "how do i get a home loan?"

# Check GOLD_LOAN keywords
gold_loan_keywords = [
    "gold", "loan", "ornament", "purity", "carat", "ltv", "emi", 
    "pledge", "gold loan", "pledge gold", "borrow", "interest rate", 
    "tenure", "jewellery", "gold jewelry", "loan amount", 
    "loan application", "knight fintech", "pranil", 
    "financial assistance", "gold against"
]

for keyword in gold_loan_keywords:
    if keyword in lower_message:
        print(f"✅ Found: {keyword}")
        
# Results:
# ❌ "gold" - NOT found
# ✅ "loan" - FOUND! 
#
# Wait, "loan" is in the message!
# But need to check: "gold loan" (phrase), not just "loan"
#
# Matching Logic (in detect_route):
# - "loan" alone matches? YES (individual keyword)
# - But message has "home loan", not "gold loan"
# - Hmm...
```

**Actually, let me show the real detection logic:**

```python
# From ttt_orchestrator.py
def detect_route(text: str) -> PromptRoute:
    lower = text.lower()
    for route, keywords in ROUTE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return route
    return PromptRoute.GENERAL

# The issue: "loan" is a keyword
# So "home loan" CONTAINS "loan"
# This would trigger GOLD_LOAN route! ⚠️

# This is a limitation - we need to improve keyword detection
# to avoid false positives
```

---

## ⚠️ Issue: Keyword Collision

**Current behavior with "home loan":**

```
Message: "How do I get a home loan?"
        
Check keywords:
"gold"? ❌ NO
"loan"? ✅ YES! 

Route: GOLD_LOAN (FALSE POSITIVE!)

Problem: "loan" keyword matches any loan type,
not just gold loans
```

---

## ✅ **SOLUTION: Improved Keyword Detection**

Let me update the keyword matching to avoid this:

Instead of simple substring matching, we need:

```python
ROUTE_KEYWORDS: Dict[PromptRoute, List[str]] = {
    PromptRoute.GOLD_LOAN: [
        "gold", "ornament", "purity", "carat", "ltv", "emi", "pledge",
        "gold loan", "pledge gold", "borrow gold", "interest rate gold", 
        "jewellery", "gold jewelry", "loan amount gold", 
        "knight fintech", "pranil", "financial assistance gold",
        "gold against"
    ],
    # Remove generic "loan" - too broad!
}
```

**Better approach: Multi-word matching**

```python
def detect_route(text: str) -> PromptRoute:
    lower = text.lower()
    
    # Check GOLD_LOAN first (more specific)
    gold_keywords = ["gold", "pledge", "ornament", "carat", "jewellery"]
    if any(kw in lower for kw in gold_keywords):
        return PromptRoute.GOLD_LOAN
    
    # Check others
    extraction_keywords = ["extract", "parse", "json"]
    if any(kw in lower for kw in extraction_keywords):
        return PromptRoute.EXTRACTION
    
    # Default to GENERAL
    return PromptRoute.GENERAL
```

---

## 📋 Updated Keyword List (No False Positives)

Let me show you the IMPROVED version:

```python
ROUTE_KEYWORDS: Dict[PromptRoute, List[str]] = {
    PromptRoute.GOLD_LOAN:  [
        # Core keywords
        "gold", "ornament", "jewellery", "jewelry",
        
        # Gold-specific terms
        "pledge", "purity", "carat", "24k", "22k", "18k",
        
        # Gold loan specific
        "gold loan", "pledge gold", "gold against",
        "gold bullion", "gold bar", "gold coins",
        
        # Financial terms (only if with gold context)
        "ltv", "emi", "gold mortgage",
        
        # Company specific
        "knight fintech", "pranil", "gold assistant",
        
        # NOT including bare "loan" - too generic!
    ],
    PromptRoute.EXTRACTION: ["extract", "parse", "json", "structured", "fields", "ocr"],
    PromptRoute.SUMMARIZE:  ["summarize", "summary", "brief", "tldr", "shorten"],
}
```

---

## 🔄 Updated Flow for "How I get a home loan"

```
User: "How do I get a home loan?"
    ↓
Analyze keywords:
├─ "gold"? ❌ NO
├─ "ornament"? ❌ NO
├─ "pledge"? ❌ NO
├─ "carat"? ❌ NO
└─ Other gold terms? ❌ NO
    ↓
No Gold Loan keywords found
    ↓
Route: GENERAL ✅
    ↓
System Prompt: Generic Assistant
    ↓
Response: "Home loans are typically..."
```

---

## 🎯 Summary Table

| Scenario | Keywords | Route | Prompt | Behavior |
|----------|----------|-------|--------|----------|
| "How to get **gold** loan?" | gold + loan | GOLD_LOAN | Specialist | 1-2 sentences, call flow |
| "I have **ornament** to pledge" | ornament | GOLD_LOAN | Specialist | Warm tone, professional |
| "How to get **home** loan?" | None | GENERAL | Generic | Normal response |
| "How to **extract** data?" | extract | EXTRACTION | Extraction | JSON format |
| "Can you **summarize** this?" | summarize | SUMMARIZE | Summarize | Brief summary |

---

## ✨ Key Takeaways

✅ **Gold keywords** trigger specialist prompt
❌ **Generic "loan"** should NOT trigger specialist
✅ **Multi-word phrases** better than single words
✅ **Context matters** - "gold" + "loan" vs just "loan"

---

## 🚨 Action Item

The current setup might have false positives with bare "loan" keyword. 

**Recommendation:** Update ROUTE_KEYWORDS to:
- Remove generic "loan"
- Keep specific phrases like "gold loan"
- Add context-specific terms

This ensures only TRUE gold loan queries trigger the specialist!
