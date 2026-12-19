import requests

ENVIRONMENTS = [
    {
        "name": "Dynamic Checkout",
        "url": "http://localhost:8001",
        "prompt": "Buy the GPU Compute Node X1, ship to ZIP 90210, and apply promo code SAVE50."
    },
    {
        "name": "Tricky Calendar",
        "url": "http://localhost:8002",
        "prompt": "Schedule a lab demo for March 18, 2027 at 14:30 under the name Alex Mercer."
    }
]

def run_benchmark():
    passed_count = 0
    for env in ENVIRONMENTS:
        # 1. Reset sandbox state
        requests.post(f"{env['url']}/reset")
        print(f"[*] Ready: {env['name']} -> Task: {env['prompt']}")

        # TODO: Trigger your AI browser agent here against env['url']

        # 2. Grade the final state
        result = requests.get(f"{env['url']}/grade").json()
        status = "PASS" if result["passed"] else "FAIL"
        if result["passed"]:
            passed_count += 1
        print(f"    Result: {status} | Details: {result['actual_state']}\n")

    print(f"Final Benchmark Score: {passed_count}/{len(ENVIRONMENTS)}")

if __name__ == "__main__":
    run_benchmark()
