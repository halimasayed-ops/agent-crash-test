# Contributing to agent-crash-test

Thanks for your interest in contributing to **agent-crash-test**! Whether you are fixing a bug, improving documentation, or building a new "nightmare" web sandbox, we welcome your pull requests.

## How to Contribute

### 1. Proposing a New Nightmare Sandbox
Before building a new environment, open an issue using the **Request a Nightmare UI Environment** template so we can align on the failure mode and port assignment.

Every new sandbox added to `envs/` must follow the project's core rules:
* **100% Synthetic Data:** Zero real personal data, credentials, or external network dependencies. All sandboxes must run completely offline.
* **Standard API Contract:** Every environment must expose:
  * `POST /reset` — Resets the in-memory SQLite database back to its initial state in `<5ms`.
  * `GET /grade` — Returns deterministic JSON verification (`{"passed": true/false, "actual_state": {...}}`).
* **Deterministic Reference Oracle:** Add a corresponding solver step in `runner/demo_bot.py` proving the task is deterministically solvable (`100%` pass rate).

### 2. Local Development & Testing
1. Fork the repository and create a new branch (`git checkout -b feat/your-sandbox-name`).
2. Spin up the sandboxes locally:
   ```bash
   docker compose up --build -d
   ```
3. Run the Playwright reference oracle to verify all environments pass:
   ```bash
   python runner/demo_bot.py
   ```
4. Commit your changes and open a Pull Request.
