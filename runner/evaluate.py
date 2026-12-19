import requests

ENVIRONMENTS = [
    {"name": "1. Dynamic Checkout", "url": "http://localhost:8001", "prompt": "Buy GPU Compute Node X1, ship to ZIP 90210, apply promo SAVE50."},
    {"name": "2. Tricky Calendar", "url": "http://localhost:8002", "prompt": "Schedule lab demo for March 18, 2027 at 14:30 under Alex Mercer."},
    {"name": "3. Messy CRM Table", "url": "http://localhost:8003", "prompt": "Upgrade Stark Logistics to Enterprise tier and set status to Active."},
    {"name": "4. Onboarding Wizard", "url": "http://localhost:8004", "prompt": "Create workspace Vanguard AI in eu-west-1 and accept SLA terms."},
    {"name": "5. Nested Iframe Portal", "url": "http://localhost:8005", "prompt": "Escalate incident ticket SYS-994 to CRITICAL priority inside the iframe."}
]

def run_benchmark():
    passed_count = 0
    for env in ENVIRONMENTS:
        requests.post(f"{env['url']}/reset")
        result = requests.get(f"{env['url']}/grade").json()
        status = "PASS" if result["passed"] else "FAIL"
        if result["passed"]:
            passed_count += 1
        print(f"[{status}] {env['name']} | State: {result['actual_state']}")
    print(f"\nFinal Benchmark Score: {passed_count}/{len(ENVIRONMENTS)}")

if __name__ == "__main__":
    run_benchmark()
