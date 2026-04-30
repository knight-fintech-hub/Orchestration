# 🎯 Gold Loan Agent - Quick Reference Card

## Flow Comparison (One Page)

### ✅ GOLD LOAN QUERY: "I need a gold loan"

```
USER MESSAGE
    ↓
Keyword Check: "gold" ✅ FOUND
    ↓
Route: GOLD_LOAN
    ↓
Load: gold_loan_specialist.md
    ↓
System Prompt Injected:
┌─────────────────────────────────────────────┐
│ "You are Pranil, a Financial Assistance    │
│  Specialist at Knight Fintech AI..."       │
│ [2000+ lines of specialist guidelines]     │
└─────────────────────────────────────────────┘
    ↓
Qwen Generates Response Following:
✅ Node 1: Greeting & Permission
✅ Warm, professional tone
✅ 1-2 sentences max
✅ One question at a time
    ↓
RESPONSE:
"Hello! I'm Pranil, Financial Assistance 
 Specialist at Knight Fintech AI..."
    ↓
✅ GOLD LOAN SPECIALIST ENGAGED
```

---

### ❌ HOME LOAN QUERY: "How do I get a home loan?"

```
USER MESSAGE
    ↓
Keyword Check: "gold"? ❌ NO (and other keywords)
    ↓
Route: GENERAL (no gold keywords found)
    ↓
Load: Generic Assistant Prompt
    ↓
System Prompt:
"You are a helpful AI assistant..."
    ↓
Qwen Generates Generic Response:
❌ Not following specialist guidelines
✅ Normal helpful response
❌ Multiple paragraphs
    ↓
RESPONSE:
"Home loans are typically provided by banks..."
    ↓
✅ GENERIC ASSISTANT ENGAGED
```

---

## 🔑 Keywords That Trigger Gold Loan Specialist

```
✅ Will Trigger:
gold, ornament, jewellery, pledge, purity, carat,
gold loan, pledge gold, gold against, gold mortgage,
gold bullion, gold coins, knight fintech, pranil

❌ Won't Trigger:
home loan, personal loan, business loan, education loan
(no gold-specific keywords)
```

---

## 🎯 Step-by-Step Flow: "How do I get a home loan?"

```
1. User Message: "How do I get a home loan?"
   ↓
2. Extract Keywords: ["how", "do", "i", "get", "a", "home", "loan"]
   ↓
3. Keyword Analysis:
   ❌ "gold"? NO
   ❌ "ornament"? NO
   ❌ "pledge"? NO
   ❌ "jewellery"? NO
   ❌ [all other gold keywords]? NO
   ↓
4. Route Decision: NO GOLD_LOAN keywords found
   → DEFAULT: GENERAL Route
   ↓
5. Load System Prompt:
   ❌ NOT: gold_loan_specialist.md
   ✅ YES: Generic assistant prompt
   ↓
6. Parameters:
   temperature: 0.7 (default, not 0.6)
   top_p: 0.9 (default, not 0.8)
   ↓
7. Qwen Generates Response:
   "Home loans are typically provided by banks 
    and financial institutions..."
   ↓
8. Save to Session Database
   ↓
9. Return Response (HTTP 200):
   {
     "final_answer": "Home loans are...",
     "chat_id": "uuid-xyz",
     ...
   }
   ↓
10. ✅ Result: Generic Assistant (NOT Specialist)
```

---

## 📊 Comparison Table

| Aspect | Gold Loan Query | Home Loan Query |
|--------|-----------------|-----------------|
| Input | "I need a gold loan" | "How do I get a home loan?" |
| Keywords | "gold" ✅ | None ❌ |
| Route | GOLD_LOAN | GENERAL |
| Prompt Loaded | gold_loan_specialist.md | Generic assistant |
| Temperature | 0.6 | 0.7 |
| Response Style | 1-2 sentences | Multiple paragraphs |
| Tone | Professional specialist | Helpful assistant |
| Call Flow | 9 nodes + branches | None |
| Result | 🏦 Specialist | 🤖 Generic |

---

## 🚀 Integration Status

✅ **COMPLETE**

- Prompt file: `q1/prompts/gold_loan_specialist.md`
- Keywords: 18+ gold-specific terms
- Auto-routing: All TTT endpoints
- False positive prevention: ✅ (removed bare "loan")
- Dedicated endpoints: `/ttt/gold-loan/chat*`
- Streaming: ✅ Supported
- Documentation: ✅ Complete

**Ready to use!**
