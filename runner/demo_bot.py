import time
import requests
from playwright.sync_api import sync_playwright

def solve_dynamic_checkout(page, url):
    page.goto(url)
    # 1. Enter ZIP code (using semantic placeholder since IDs are randomized)
    page.get_by_placeholder("Enter ZIP (e.g. 90210)").fill("90210")
    
    # 2. Open the hidden promo accordion
    page.get_by_role("button", name="+ Have a promo code?").click()
    page.get_by_placeholder("Promo code").fill("SAVE50")
    
    # Handle the JS alert popup when applying promo
    page.once("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="Apply").click()
    
    # 3. Wait for async shipping calculation to enable the purchase button
    pay_btn = page.get_by_role("button", name="Complete Purchase")
    pay_btn.wait_for(state="visible")
    while pay_btn.is_disabled():
        time.sleep(0.1)
    pay_btn.click()
    time.sleep(0.3)

def solve_tricky_calendar(page, url):
    page.goto(url)
    # 1. Advance month twice from January 2027 -> March 2027
    next_btn = page.get_by_role("button", name="Next >")
    next_btn.click()
    next_btn.click()
    
    # 2. Click day '18' in the custom JS grid
    page.locator(".day", has_text="18").first.click()
    
    # 3. Select time slot from newly revealed dropdown & enter name
    page.locator("select").select_option("14:30")
    page.get_by_placeholder("Full Name").fill("Alex Mercer")
    page.get_by_role("button", name="Confirm Appointment").click()
    time.sleep(0.3)

def run_demo():
    tasks = [
        ("Dynamic Checkout", "http://localhost:8001", solve_dynamic_checkout),
        ("Tricky Calendar", "http://localhost:8002", solve_tricky_calendar),
    ]
    
    passed = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        for name, url, solver_fn in tasks:
            requests.post(f"{url}/reset")
            print(f"[*] Running agent on: {name}...")
            solver_fn(page, url)
            
            grade = requests.get(f"{url}/grade").json()
            status = "PASS" if grade["passed"] else "FAIL"
            if grade["passed"]:
                passed += 1
            print(f"    Result: {status} | Actual DB State: {grade['actual_state']}\n")
            
        browser.close()
    print(f"Final Demo Agent Score: {passed}/{len(tasks)}")

if __name__ == "__main__":
    run_demo()
