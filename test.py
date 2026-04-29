import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

URL = "http://127.0.0.1:1224/extract/text"

# 20 different prompts
PROMPTS = [
    "What documents are required for a gold loan?",
    "How to apply for a personal loan?",
    "What is the interest rate for home loans?",
    "Explain secured vs unsecured loans",
    "What is the eligibility for education loans?",
    "How does EMI calculation work?",
    "What is a credit score?",
    "How to improve CIBIL score?",
    "What are the types of gold loans?",
    "Which banks offer gold loans in India?",
    "What is loan tenure?",
    "What is foreclosure in loans?",
    "What is loan processing fee?",
    "Explain fixed vs floating interest rate",
    "How to apply for business loan?",
    "What is collateral in loans?",
    "What happens if I miss EMI?",
    "What is loan restructuring?",
    "How to calculate EMI manually?",
    "What is overdraft facility?"
]

USER_COUNT = len(PROMPTS)


def send_request(user_id):
    payload = {
        "text": PROMPTS[user_id - 1]   # each user gets a unique prompt
    }

    try:
        print(f"🚀 Sending Request {user_id}")

        start = time.time()
        resp = requests.post(URL, json=payload, timeout=200)
        latency = time.time() - start

        if resp.status_code == 200:
            return f"✅ User {user_id} | Time: {latency:.2f}s | Success"
        else:
            return f"❌ User {user_id} | Status: {resp.status_code}"

    except Exception as e:
        return f"❌ User {user_id} | Failed: {e}"


def run_stress_test():
    print(f"🔥 Starting stress test with {USER_COUNT} parallel users...\n")

    start_time = time.time()

    with ThreadPoolExecutor(max_workers=USER_COUNT) as executor:
        futures = [executor.submit(send_request, i) for i in range(1, USER_COUNT + 1)]

        for future in as_completed(futures):
            print(future.result())

    total_time = time.time() - start_time
    print(f"\n⏱️ Total Test Time: {total_time:.2f} seconds")


if __name__ == "__main__":
    run_stress_test()