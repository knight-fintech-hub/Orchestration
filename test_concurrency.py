
import requests
import time
from concurrent.futures import ThreadPoolExecutor
import json

# Configuration
API_URL = "http://127.0.0.1:1224/extract/text"
CONCURRENT_USERS = 20

# Sample prompts for testing
PROMPTS = [
    "What is the interest rate for a gold loan?",
    "How much gold do I need to pledge for 5 lakhs?",
    "What documents are required for a gold loan?",
    "Can a farmer apply for a gold loan?",
    "What is the maximum tenure for repayment?",
    "Is credit score important for a gold loan?",
    "How is gold purity calculated?",
    "What happens if I don't repay on time?",
    "Do you accept gold coins as pledge?",
    "What is LTV in gold loan?",
    "Tell me about gold loan eligibility.",
    "Can I pay my emi online?",
    "Is there any processing fee?",
    "Do I need a guarantor?",
    "How fast is the loan disbursement?",
    "Can I pledge 22k gold ornaments?",
    "What is the difference between bank and NBFC gold loan?",
    "How do I close my gold loan account?",
    "Are there any hidden charges?",
    "Can I take a top-up on my existing gold loan?"
]

def send_request(user_id, prompt):
    print(f"[User {user_id}] Sending request: {prompt}")
    start = time.time()
    try:
        response = requests.post(
            API_URL,
            json={"text": prompt},
            timeout=120
        )
        latency = time.time() - start
        if response.status_code == 200:
            print(f"✅ [User {user_id}] Success in {latency:.2f}s")
            return latency, True
        else:
            print(f"❌ [User {user_id}] Failed with status {response.status_code}")
            return latency, False
    except Exception as e:
        latency = time.time() - start
        print(f"❌ [User {user_id}] Error: {e}")
        return latency, False

def run_concurrency_test():
    print(f"Starting concurrency test with {CONCURRENT_USERS} parallel users...")
    print("=" * 60)
    
    start_total = time.time()
    
    with ThreadPoolExecutor(max_workers=CONCURRENT_USERS) as executor:
        # Map each prompt to a user thread
        results = list(executor.map(send_request, range(1, CONCURRENT_USERS + 1), PROMPTS))
    
    total_time = time.time() - start_total
    
    # Calculate stats
    successful = [r for r in results if r[1]]
    latencies = [r[0] for r in results if r[1]]
    
    print("=" * 60)
    print("TEST RESULTS")
    print(f"Total Time Taken: {total_time:.2f} seconds")
    print(f"Successful Requests: {len(successful)}/{CONCURRENT_USERS}")
    if latencies:
        print(f"Average Latency: {sum(latencies)/len(latencies):.2f} seconds")
        print(f"Max Latency: {max(latencies):.2f} seconds")
        print(f"Min Latency: {min(latencies):.2f} seconds")
    print("=" * 60)

if __name__ == "__main__":
    # Ensure the server is running first!
    try:
        requests.get("http://127.0.0.1:1224/health")
        run_concurrency_test()
    except requests.exceptions.ConnectionError:
        print("ERROR: Server is not running on http://127.0.0.1:1224")
        print("Please start the server first using: uvicorn q1.api:app --port 1224")
