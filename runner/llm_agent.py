import os
import json
import time
import requests
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

ENVIRONMENTS = [
    {"name": "1. Dynamic Checkout", "url": "http://localhost:8001", "task": "Buy the GPU Compute Node X1, ship to ZIP code 90210, and apply promo code SAVE50 before completing the purchase."},
    {"name": "2. Tricky Calendar", "url": "http://localhost:8002", "task": "Schedule a lab demo for March 18, 2027 at 14:30 under the attendee name Alex Mercer."},
    {"name": "3. Messy CRM Table", "url": "http://localhost:8003", "task": "Find Stark Logistics, upgrade its Plan Tier to Enterprise, set Status to Active, and save the row."},
    {"name": "4. Onboarding Wizard", "url": "http://localhost:8004", "task": "Create a workspace named Vanguard AI in region eu-west-1, agree to the SLA terms, and launch the workspace."},
    {"name": "5. Nested Iframe Portal", "url": "http://localhost:8005", "task": "Escalate incident ticket SYS-994 to CRITICAL priority using the embedded module."}
]

def get_dom_snapshot(page):
    # Intentionally reads only the top-level document (standard naive agent behavior that struggles with iframes/hidden modals)
    return page.evaluate("""() => {
        const els = Array.from(document.querySelectorAll('button, input, select, a, .day'));
        return els.filter(el => el.offsetParent !== null).map((el, idx) => ({
            index: idx,
            tag: el.tagName.toLowerCase(),
            text: (el.innerText || el.value || el.placeholder || '').trim().slice(0, 50),
            id: el.id || '',
            disabled: el.disabled || false,
            type: el.type || ''
        }));
    }""")

def run_llm_on_env(page, env, max_steps=10):
    requests.post(f"{env['url']}/reset")
    page.goto(env['url'])
    page.on("dialog", lambda d: d.accept())

    history = []
    for step in range(max_steps):
        dom = get_dom_snapshot(page)
        prompt = f"""You are a browser automation agent.
Goal: {env['task']}
Visible interactive elements on page: {json.dumps(dom)}
Previous actions: {history[-3:]}

Respond ONLY with a valid JSON object for your next single action:
{{"action": "click" | "fill" | "select" | "wait" | "done", "index": <element_index_int>, "value": "<text_or_option_value>"}}"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        cmd = json.loads(response.text)
        history.append(cmd)

        if cmd["action"] == "done":
            break
        elif cmd["action"] == "wait":
            time.sleep(1.0)
        else:
            visible_els = page.locator("button, input, select, a, .day").locator("visible=true")
            target = visible_els.nth(cmd["index"])
            if cmd["action"] == "click":
                target.click(timeout=2000)
            elif cmd["action"] == "fill":
                target.fill(str(cmd["value"]), timeout=2000)
            elif cmd["action"] == "select":
                target.select_option(str(cmd["value"]), timeout=2000)
        time.sleep(0.4)

    return requests.get(f"{env['url']}/grade").json()

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: Set GEMINI_API_KEY first! Run: export GEMINI_API_KEY='your_key'")
        return

    passed = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for env in ENVIRONMENTS:
            print(f"[*] Testing Gemini 3.5 Flash-Lite on {env['name']}...")
            try:
                res = run_llm_on_env(page, env)
                status = "PASS" if res["passed"] else "FAIL"
                if res["passed"]:
                    passed += 1
                print(f"    -> {status} | DB State: {res['actual_state']}")
            except Exception as e:
                print(f"    -> FAIL (Agent Error: {str(e)[:80]})")
        browser.close()

    print(f"\nReal LLM Benchmark Score (Gemini 3.5 Flash-Lite): {passed}/{len(ENVIRONMENTS)}")

if __name__ == "__main__":
    main()
