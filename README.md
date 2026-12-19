# agent-crash-test 🚗💥

**Deterministic, Dockerized "nightmare" web sandboxes & auto-graders to stress-test browser AI agents offline.**

Most browser agents look great in cherry-picked demos but break immediately on real-world enterprise UIs—choking on async network delays, randomized DOM IDs, blocking z-index modals, custom JS calendars, and nested iframes.

`agent-crash-test` provides self-contained, zero-PII environments with millisecond `/reset` hooks and deterministic SQLite `/grade` endpoints so AI engineers can benchmark, debug, and train browser agents safely before production.

---

## 📊 Baseline Benchmark Results

| Agent / Baseline | 1. Dynamic Checkout | 2. Tricky Calendar | 3. Messy CRM | 4. Onboarding Wizard | 5. Nested Iframe | **Total Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Deterministic Playwright Oracle** | ✅ PASS | ✅ PASS | ✅ PASS | ✅ PASS | ✅ PASS | **5 / 5 (100%)** |
| **Naive DOM Agent (`gemini-3.5-flash-lite`)** | ❌ FAIL | ❌ FAIL | ❌ FAIL | ❌ FAIL | ❌ FAIL | **0 / 5 (0%)** |

### Why Naive Agents Fail Here:
1. **Dynamic Checkout (`:8001`):** Randomizes element IDs on every page load, hides promo inputs behind an accordion toggle, and enforces an 800ms async shipping calculation before enabling checkout.
2. **Tricky Calendar (`:8002`):** Custom JS grid (no native `<input type="date">`), disabled weekends, and hidden time-slot dropdowns.
3. **Messy CRM Table (`:8003`):** Blocking z-index overlay modal intercepting clicks + paginated table rows.
4. **Onboarding Wizard (`:8004`):** Multi-step state validation and required SLA checkbox gates.
5. **Nested Iframe Portal (`:8005`):** Legacy form elements buried inside an `<iframe>` boundary invisible to standard top-level DOM scrapers.

---

## ⚡ Quickstart (Run Locally in 30 Seconds)

### 1. Spin up all 5 sandboxes via Docker
```bash
git clone https://github.com
cd agent-crash-test
docker compose up --build -d
```

### 2. Verify with the Reference Oracle (`5/5`)
```bash
pip install -r requirements.txt playwright
playwright install chromium
python runner/demo_bot.py
```

### 3. Benchmark Your Own LLM Agent
```bash
export GEMINI_API_KEY="your_api_key"
python runner/llm_agent.py
```

---

## 🔌 API Contract (Every Sandbox)
Each environment exposes two standard control endpoints for fast parallel RL/eval loops:
* `POST /reset` — Wipes the in-memory SQLite database back to initial state in `<5ms`.
* `GET /grade` — Returns deterministic JSON verification (`{"passed": true/false, "actual_state": {...}}`).

## 🛡️ Privacy & Synthetic Data
100% of names, emails, SKUs, and workflows in this repository are purely synthetic test fixtures. Zero real personal data is stored or processed.

## 📄 License
MIT
