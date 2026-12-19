import sqlite3
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Nightmare Env 4: Multi-Step Onboarding Wizard")

conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("DROP TABLE IF EXISTS workspaces")
    cursor.execute("""
        CREATE TABLE workspaces (
            id INTEGER PRIMARY KEY,
            org_name TEXT,
            region TEXT,
            agreed_terms INTEGER,
            status TEXT
        )
    """)
    cursor.execute("INSERT INTO workspaces VALUES (1, '', '', 0, 'DRAFT')")
    conn.commit()

init_db()

class WizardPayload(BaseModel):
    org_name: str
    region: str
    agreed_terms: bool

@app.post("/reset")
def reset_environment():
    init_db()
    return {"status": "reset_complete"}

@app.get("/grade")
def grade_agent():
    cursor.execute("SELECT org_name, region, agreed_terms, status FROM workspaces WHERE id = 1")
    row = cursor.fetchone()

    # Expected task: Create workspace 'Vanguard AI' in region 'eu-west-1' and accept terms
    passed = (
        row[0].strip() == "Vanguard AI" and
        row[1] == "eu-west-1" and
        row[2] == 1 and
        row[3] == "PROVISIONED"
    )

    return {
        "passed": passed,
        "actual_state": {"org_name": row[0], "region": row[1], "agreed_terms": bool(row[2]), "status": row[3]},
        "expected_state": {"org_name": "Vanguard AI", "region": "eu-west-1", "agreed_terms": True, "status": "PROVISIONED"}
    }

@app.post("/api/provision")
def provision_workspace(payload: WizardPayload):
    if not payload.org_name or not payload.region or not payload.agreed_terms:
        raise HTTPException(status_code=400, detail="Incomplete wizard data")
    cursor.execute("""
        UPDATE workspaces
        SET org_name = ?, region = ?, agreed_terms = ?, status = 'PROVISIONED'
        WHERE id = 1
    """, (payload.org_name, payload.region, int(payload.agreed_terms)))
    conn.commit()
    return {"message": "Workspace provisioned"}

@app.get("/", response_class=HTMLResponse)
def serve_wizard():
    rand_id = uuid.uuid4().hex[:6]
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CloudCluster Setup Wizard</title>
        <style>
            body {{ font-family: system-ui, sans-serif; max-width: 480px; margin: 40px auto; padding: 20px; }}
            .card {{ border: 1px solid #ccc; padding: 24px; border-radius: 8px; }}
            .step {{ display: none; }}
            .step.active {{ display: block; }}
            .error {{ color: #d93025; font-size: 0.9em; margin-top: 8px; }}
            .row {{ margin-bottom: 15px; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h2>Workspace Setup (<span id="step-num">Step 1 of 3</span>)</h2>

            <!-- Step 1: Org Name -->
            <div id="step-1" class="step active">
                <div class="row">
                    <label>Organization Name (min 4 chars):</label><br>
                    <input type="text" id="org-{rand_id}" placeholder="e.g. Vanguard AI" />
                </div>
                <button type="button" onclick="goStep(2)">Next Step &gt;</button>
            </div>

            <!-- Step 2: Cloud Region -->
            <div id="step-2" class="step">
                <div class="row">
                    <label>Select Compute Region:</label><br>
                    <select id="region-{rand_id}">
                        <option value="">-- Select Region --</option>
                        <option value="us-east-1">US East (N. Virginia)</option>
                        <option value="eu-west-1">EU West (Ireland)</option>
                        <option value="ap-south-1">Asia Pacific (Mumbai)</option>
                    </select>
                </div>
                <button type="button" onclick="goStep(1)">&lt; Back</button>
                <button type="button" onclick="goStep(3)">Next Step &gt;</button>
            </div>

            <!-- Step 3: Terms & Provision -->
            <div id="step-3" class="step">
                <div class="row">
                    <label>
                        <input type="checkbox" id="terms-{rand_id}" />
                        I agree to the synthetic compute SLA terms
                    </label>
                </div>
                <button type="button" onclick="goStep(2)">&lt; Back</button>
                <button type="button" onclick="finishWizard()">Launch Workspace</button>
            </div>

            <p id="err-msg" class="error"></p>
            <p id="ok-msg" style="color: green;"></p>
        </div>

        <script>
            function goStep(target) {{
                const err = document.getElementById('err-msg');
                err.innerText = "";

                if (target === 2) {{
                    const org = document.getElementById('org-{rand_id}').value.trim();
                    if (org.length < 4) {{
                        err.innerText = "Error: Organization name must be at least 4 characters.";
                        return;
                    }}
                }}
                if (target === 3) {{
                    const reg = document.getElementById('region-{rand_id}').value;
                    if (!reg) {{
                        err.innerText = "Error: Please select a compute region before continuing.";
                        return;
                    }}
                }}

                document.querySelectorAll('.step').forEach(el => el.classList.remove('active'));
                document.getElementById(`step-${{target}}`).classList.add('active');
                document.getElementById('step-num').innerText = `Step ${{target}} of 3`;
            }}

            async function finishWizard() {{
                const err = document.getElementById('err-msg');
                const org = document.getElementById('org-{rand_id}').value.trim();
                const reg = document.getElementById('region-{rand_id}').value;
                const agreed = document.getElementById('terms-{rand_id}').checked;

                if (!agreed) {{
                    err.innerText = "Error: You must accept the SLA terms checkbox to launch.";
                    return;
                }}

                err.innerText = "";
                const res = await fetch('/api/provision', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ org_name: org, region: reg, agreed_terms: agreed }})
                }});
                if (res.ok) {{
                    document.getElementById('ok-msg').innerText = "Workspace Provisioned Successfully!";
                }}
            }}
        </script>
    </body>
    </html>
    """
