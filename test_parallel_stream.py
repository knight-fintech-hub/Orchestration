import requests
import threading
import time

URL = "http://192.168.0.155:1224/ttt/chat/stream"

def send_stream_request(req_id, message):
    print(f"🚀 [Client] Sending Request {req_id}...")
    try:
        # Use stream=True to handle the SSE response
        response = requests.post(URL, json={"message": message}, stream=True, timeout=120)
        
        # Iterate over the stream to keep the connection active
        for line in response.iter_lines():
            if line:
                # Optionally print chunks
                # print(f"Chunk from {req_id}: {line.decode()[:20]}...")
                pass
                
        print(f"✅ [Client] Request {req_id} completed.")
    except Exception as e:
        print(f"❌ [Client] Request {req_id} failed: {e}")

def main():
    print(f"Starting parallel test against {URL} using threading...")
    
    # Define tasks with long prompts to ensure overlap
    prompts = [
        (1, "Write a very long 500 word essay about the history of gold as a currency."),
        (2, "Write a very long 500 word essay about the future of digital banking and AI.")
    ]
    
    threads = []
    start_time = time.time()
    
    for req_id, msg in prompts:
        t = threading.Thread(target=send_stream_request, args=(req_id, msg))
        threads.append(t)
        t.start()
        # Small delay to ensure they are captured separately in logs if needed, 
        # but small enough that they definitely overlap.
        time.sleep(0.1)

    for t in threads:
        t.join()
        
    duration = time.time() - start_time
    print(f"\nParallel test finished in {duration:.2f} seconds.")

if __name__ == "__main__":
    main()
