import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

URL = "http://127.0.0.1:1224/extract/text"
USER_COUNT = 20

def send_request(user_id):
    payload = {
        "text": f"Parallel Test User {user_id}: What are the documents required for a gold loan?"
    }
    
    try:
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
    print(f"🚀 Firing {USER_COUNT} parallel requests...")

    start_time = time.time()

    with ThreadPoolExecutor(max_workers=USER_COUNT) as executor:
        futures = [executor.submit(send_request, i) for i in range(1, USER_COUNT + 1)]

        for future in as_completed(futures):
            print(future.result())

    total_time = time.time() - start_time
    print(f"\n⏱️ Total Test Time: {total_time:.2f} seconds")


if __name__ == "__main__":
    run_stress_test()




    
# import requests
# from concurrent.futures import ThreadPoolExecutor
# import time

# def send_request(user_id):
#     url = "http://127.0.0.1:1224/extract/text"
#     payload = {"text": f"Parallel Test User {user_id}: What are the documents for a gold loan?"}
    
#     try:
#         start = time.time()
#         resp = requests.post(url, json=payload, timeout=200)
#         latency = time.time() - start
#         if resp.status_code == 200:
#             print(f"✅ User {user_id} | Time: {latency:.2f}s | Success")
#         else:
#             print(f"❌ User {user_id} | Error: {resp.status_code}")
#     except Exception as e:
#         print(f"❌ User {user_id} | Failed: {e}")

# def run_stress_test():
#     USER_COUNT = 10
#     print(f"🚀 Firing {USER_COUNT} parallel requests using ThreadPool...")
    
#     with ThreadPoolExecutor(max_workers=USER_COUNT) as executor:
#         executor.map(send_request, range(1, USER_COUNT + 1))

# if __name__ == "__main__":
#     run_stress_test()
