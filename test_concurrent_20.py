import requests
import threading
import time

URL = "http://192.168.0.155:1224/ttt/chat/stream"
CONCURRENT_USERS = 20

PROMPTS = [
    "what is a gold loan",
    "how to apply for a personal loan",
    "explain compound interest in 200 words",
    "what is ltv ratio",
    "tell me a story about a banker and a dragon",
    "what are the documents required for housing loan",
    "how is gold purity calculated",
    "difference between bank and NBFC",
    "write a short poem about finance",
    "what is kyc",
    "how to save money effectively",
    "explain inflation to a 5 year old",
    "can i pledge 22k gold",
    "what happens if i miss an emi",
    "what is a credit score",
    "how fast is loan disbursement",
    "who is elon musk",
    "capital of france",
    "how many days in a leap year",
    "what is the price of gold today"
]

def send_stream_request(user_id, message):
    prefix = f"[User {user_id:02d}]"
    # print(f"{prefix} 🚀 Sending: {message[:30]}...")
    try:
        start = time.time()
        response = requests.post(URL, json={"message": message}, stream=True, timeout=600)
        
        chunk_count = 0
        first_token_time = None
        for line in response.iter_lines():
            if line:
                if first_token_time is None:
                    first_token_time = time.time() - start
                chunk_count += 1
        
        duration = time.time() - start
        ttft = first_token_time if first_token_time else 0
        print(f"{prefix} ✅ Completed! TTFT: {ttft:.2f}s | Total: {duration:.2f}s | Chunks: {chunk_count}")
    except Exception as e:
        print(f"{prefix} ❌ Failed: {e}")

def main():
    print(f"Starting Stress Test: {CONCURRENT_USERS} Parallel Users")
    print(f"Target URL: {URL}")
    print("-" * 50)
    
    threads = []
    start_total = time.time()
    
    for i in range(CONCURRENT_USERS):
        prompt = PROMPTS[i % len(PROMPTS)]
        t = threading.Thread(target=send_stream_request, args=(i + 1, prompt))
        threads.append(t)
        t.start()
        # Very small stagger to avoid a simultaneous TCP flood, but essentially parallel
        time.sleep(0.05)

    for t in threads:
        t.join()
        
    end_total = time.time()
    print("-" * 50)
    print(f"Stress Test Finished in {end_total - start_total:.2f} seconds.")

if __name__ == "__main__":
    main()
