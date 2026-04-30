# Gold Loan Agent - Quick Test Examples

## 1️⃣ Test Generic Endpoint (Auto-routes with keywords)

```bash
# Send gold loan query to generic /ttt/chat endpoint
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need a gold loan for my business"
  }'
```

**What happens:**
- System detects keyword "gold" and "loan"
- Routes to `GOLD_LOAN` route
- Loads `gold_loan_specialist.md` prompt
- Qwen generates response following specialist guidelines

---

## 2️⃣ Test Dedicated Gold Loan Endpoint

```bash
# Use the dedicated Gold Loan endpoint (Recommended)
curl -X POST http://127.0.0.1:1224/ttt/gold-loan/chat \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Rajesh Kumar",
    "message": "I have gold jewelry to pledge for a loan"
  }'
```

**Response:**
```json
{
  "final_answer": "Hello, may I speak with Rajesh Kumar?...",
  "thinking_steps": [...],
  "understanding": "...",
  "chat_id": "uuid-12345",
  "customer_name": "Rajesh Kumar",
  "agent_type": "gold_loan_specialist"
}
```

---

## 3️⃣ Multi-turn Conversation (Session Continuity)

```bash
# Start call
CHAT_ID=$(curl -s -X POST http://127.0.0.1:1224/ttt/gold-loan/chat \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Rajesh Kumar",
    "message": "Hello, I need help with a gold loan"
  }' | jq -r '.chat_id')

echo "Chat ID: $CHAT_ID"

# Continue conversation (using same chat_id)
curl -X POST http://127.0.0.1:1224/ttt/gold-loan/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"customer_name\": \"Rajesh Kumar\",
    \"message\": \"Yes, I'm available for discussion\",
    \"chat_id\": \"$CHAT_ID\"
  }"
```

---

## 4️⃣ Streaming Response

```bash
# Get streaming response (tokens sent as Server-Sent Events)
curl -X POST http://127.0.0.1:1224/ttt/gold-loan/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Priya Singh",
    "message": "What is your interest rate for gold loans?"
  }' \
  -N  # Keep connection alive for streaming
```

**Response (streaming):**
```
data: I
data: '
data: m
data: 
data: glad
data: ...
data: [DONE]
```

---

## 5️⃣ Test Generic Endpoint with Gold Loan Keywords

```bash
# Multiple ways to trigger Gold Loan specialist:

# Via gold
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I want to pledge my gold ornaments"}'

# Via loan
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the loan amount limit?"}'

# Via interest rate
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is your interest rate?"}'

# Via tenure
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What loan tenure do you offer?"}'

# Via EMI
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What would be my monthly EMI?"}'
```

---

## 6️⃣ Test Non-Gold-Loan Query (Should use GENERAL route)

```bash
# This should NOT trigger Gold Loan specialist
curl -X POST http://127.0.0.1:1224/ttt/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the capital of India?"
  }'
```

**Response:** Uses GENERAL route (generic assistant)

---

## 7️⃣ Get Session History

```bash
# Get all sessions
curl -X GET http://127.0.0.1:1224/ttt/sessions

# Get specific session
curl -X GET "http://127.0.0.1:1224/ttt/sessions/YOUR-CHAT-ID"
```

---

## 8️⃣ Delete Session

```bash
curl -X DELETE "http://127.0.0.1:1224/ttt/sessions/YOUR-CHAT-ID"
```

---

## 📊 Keyword Trigger List

Any of these keywords will trigger the Gold Loan specialist prompt:

```
gold, loan, ornament, purity, carat, ltv, emi, pledge,
gold loan, pledge gold, borrow, interest rate, tenure, jewellery,
gold jewelry, loan amount, loan application, knight fintech, pranil,
financial assistance, gold against
```

---

## 🔄 Flow Comparison

### Route: Generic Endpoint
```
/ttt/chat?message="I need a gold loan"
    ↓
Keyword detection: "gold", "loan" detected
    ↓
Route: GOLD_LOAN
    ↓
Load: gold_loan_specialist.md
    ↓
Response: Specialist behavior
```

### Route: Dedicated Endpoint
```
/ttt/gold-loan/chat?customer_name="Rajesh"&message="gold loan query"
    ↓
Explicit Gold Loan routing
    ↓
Load: gold_loan_specialist.md
    ↓
Track: Customer name, call state
    ↓
Response: Specialist + metadata
```

---

## 🛠️ Debugging Tips

### Check if prompt is loaded:
```bash
# Should show if gold_loan_specialist.md is being used
curl -v http://127.0.0.1:1224/health
```

### Monitor logs for route detection:
```bash
# Check logs for route detection messages
tail -f your_app_logs.txt | grep "GOLD_LOAN"
```

### Test with verbose output:
```bash
curl -v -X POST http://127.0.0.1:1224/ttt/gold-loan/chat \
  -H "Content-Type: application/json" \
  -d '{"customer_name": "Test", "message": "test gold loan"}'
```

---

## ✅ Expected Behaviors

✅ **Gold Loan Keywords** → Specialist prompt triggered  
✅ **Dedicated Endpoint** → Explicit Gold Loan routing  
✅ **Multi-turn** → Session continuity with chat_id  
✅ **Streaming** → Tokens sent as SSE events  
✅ **Non-gold Queries** → Falls back to GENERAL route  
✅ **History Tracking** → Stored in session DB  

---

## 🚀 Quick Test Command (Python)

```python
import requests

# Test 1: Auto-route
response = requests.post(
    "http://127.0.0.1:1224/ttt/chat",
    json={"message": "I need a gold loan"}
)
print(response.json())

# Test 2: Dedicated endpoint
response = requests.post(
    "http://127.0.0.1:1224/ttt/gold-loan/chat",
    json={
        "customer_name": "Rajesh Kumar",
        "message": "I have gold to pledge"
    }
)
print(response.json())
```

---

**Need more help?** Check `/q1/GOLD_LOAN_INTEGRATION.md` for detailed documentation!
