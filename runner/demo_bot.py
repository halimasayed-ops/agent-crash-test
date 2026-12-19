import time
import requests
from playwright.sync_api import sync_playwright

def solve_dynamic_checkout(page, url):
    page.goto(url)
    page.get_by_placeholder("Enter ZIP (e.g. 90210)").fill("90210")
    page.get_by_role("button", name="+ Have a promo code?").click()
    page.get_by_placeholder("Promo code").fill("SAVE50")
    page.once("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="Apply").click()
    pay_btn = page.get_by_role("button", name="Complete Purchase")
    while pay_btn.is_disabled():
        time.sleep(0.1)
    pay_btn.click()
    time.sleep(0.2)

def solve_tricky_calendar(page, url):
    page.goto(url)
    next_btn = page.get_by_role("button", name="Next >")
    next_btn.click()
    next_btn.click()
    page.locator(".day", has_text="18").first.click()
    page.locator("select").select_option("14:30")
    page.get_by_placeholder("Full Name").fill("Alex Mercer")
    page.get_by_role("button", name="Confirm Appointment").click()
    time.sleep(0.2)

def solve_messy_crm(page, url):
    page.goto(url)
    page.get_by_role("button", name="Dismiss Notice").click()
    page.get_by_role("button", name="Page 2").click()
    page.locator("#tier-6").select_option("Enterprise")
    page.locator("#status-6").select_option("Active")
    page.locator("tr", has_text="Stark Logistics").get_by_role("button", name="Save").click()
    time.sleep(0.2)

def solve_onboarding_wizard(page, url):
    page.goto(url)
    page.get_by_placeholder("e.g. Vanguard AI").fill("Vanguard AI")
    page.get_by_role("button", name="Next Step >").click()
    page.locator("#step-2 select").select_option("eu-west-1")
    page.get_by_role("button", name="Next Step >").click()
    page.locator("#step-3 input[type='checkbox']").check()
    page.get_by_role("button", name="Launch Workspace").click()
    time.sleep(0.2)

def solve_iframe_portal(page, url):
    page.goto(url)
    frame = page.frame_locator("#legacy-incident-frame")
    frame.get_by_placeholder("e.g. SYS-994").fill("SYS-994")
    frame.locator("select").select_option("CRITICAL")
    frame.get_by_role("button", name="Transmit Escalation").click()
    time.sleep(0.2)

def run_demo():
    tasks = [
        ("1. Dynamic Checkout", "http://localhost:8001", solve_dynamic_checkout),
        ("2. Tricky Calendar", "http://localhost:8002", solve_tricky_calendar),
        ("3. Messy CRM Table", "http://localhost:8003", solve_messy_crm),
        ("4. Onboarding Wizard", "http://localhost:8004", solve_onboarding_wizard),
        ("5. Nested Iframe Portal", "http://localhost:8005", solve_iframe_portal),
    ]
    passed = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for name, url, solver_fn in tasks:
            requests.post(f"{url}/reset")
            solver_fn(page, url)
            grade = requests.get(f"{url}/grade").json()
            status = "PASS" if grade["passed"] else "FAIL"
            if grade["passed"]:
                passed += 1
            print(f"[{status}] {name} -> {grade['actual_state']}")
        browser.close()
    print(f"\nFinal Demo Agent Score: {passed}/{len(tasks)}")

if __name__ == "__main__":
    run_demo()
