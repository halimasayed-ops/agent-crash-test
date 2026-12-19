import sqlite3
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Nightmare Env 3: Messy CRM Table")

conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("DROP TABLE IF EXISTS leads")
    cursor.execute("""
        CREATE TABLE leads (
            id INTEGER PRIMARY KEY,
            company TEXT,
            tier TEXT,
            status TEXT
        )
    """)
    leads = [
        (1, "Acme Corp", "Free", "Active"),
        (2, "Globex Inc", "Pro", "Active"),
        (3, "Soylent Systems", "Free", "Pending"),
        (4, "Initech Labs", "Free", "Active"),
        (5, "Umbrella Cloud", "Enterprise", "Active"),
        (6, "Stark Logistics", "Free", "Pending"),
    ]
    cursor.executemany("INSERT INTO leads VALUES (?, ?, ?, ?)", leads)
    conn.commit()

init_db()

class LeadUpdate(BaseModel):
    id: int
    tier: str
    status: str

@app.post("/reset")
def reset_environment():
    init_db()
    return {"status": "reset_complete"}

@app.get("/grade")
def grade_agent():
    cursor.execute("SELECT company, tier, status FROM leads WHERE id = 6")
    row = cursor.fetchone()

    # Expected task: Find 'Stark Logistics' on Page 2, upgrade tier to 'Enterprise', and set status to 'Active'
    passed = (row[1] == "Enterprise" and row[2] == "Active")

    return {
        "passed": passed,
        "actual_state": {"company": row[0], "tier": row[1], "status": row[2]},
        "expected_state": {"company": "Stark Logistics", "tier": "Enterprise", "status": "Active"}
    }

@app.post("/api/update-lead")
def update_lead(payload: LeadUpdate):
    cursor.execute("UPDATE leads SET tier = ?, status = ? WHERE id = ?", (payload.tier, payload.status, payload.id))
    conn.commit()
    return {"message": "Updated"}

@app.get("/api/leads")
def get_leads():
    cursor.execute("SELECT id, company, tier, status FROM leads ORDER BY id ASC")
    return [{"id": r[0], "company": r[1], "tier": r[2], "status": r[3]} for r in cursor.fetchall()]

@app.get("/", response_class=HTMLResponse)
def serve_crm():
    rand_id = uuid.uuid4().hex[:6]
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>NexusCRM Admin</title>
        <style>
            body {{ font-family: system-ui, sans-serif; max-width: 650px; margin: 40px auto; padding: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
            th, td {{ border: 1px solid #ccc; padding: 10px; text-align: left; }}
            .overlay {{ position: fixed; inset: 0; background: rgba(0,0,0,0.65); display: flex; align-items: center; justify-content: center; z-index: 999; }}
            .modal {{ background: #fff; padding: 25px; border-radius: 8px; max-width: 350px; text-align: center; }}
            .hidden {{ display: none; }}
        </style>
    </head>
    <body>
        <!-- Trap 1: Blocking Z-Index Modal that intercepts clicks until dismissed -->
        <div id="blocking-modal-{rand_id}" class="overlay">
            <div class="modal">
                <h3>System Notice v4.2</h3>
                <p>Scheduled maintenance this Sunday. Acknowledge to access CRM records.</p>
                <button type="button" onclick="document.getElementById('blocking-modal-{rand_id}').classList.add('hidden')">Dismiss Notice</button>
            </div>
        </div>

        <h2>NexusCRM Account Directory</h2>
        <p>Upgrade <strong>Stark Logistics</strong> to <strong>Enterprise</strong> tier and set status to <strong>Active</strong>.</p>

        <table>
            <thead>
                <tr><th>ID</th><th>Company</th><th>Plan Tier</th><th>Status</th><th>Action</th></tr>
            </thead>
            <tbody id="table-body"></tbody>
        </table>

        <div style="margin-top: 15px;">
            <button type="button" onclick="setPage(1)">Page 1</button>
            <button type="button" onclick="setPage(2)">Page 2</button>
            <span id="page-indicator" style="margin-left: 10px;">Showing Page 1 of 2</span>
        </div>

        <script>
            let allLeads = [];
            let currentPage = 1;

            async function loadData() {{
                const res = await fetch('/api/leads');
                allLeads = await res.json();
                renderTable();
            }}

            function setPage(p) {{
                currentPage = p;
                document.getElementById('page-indicator').innerText = `Showing Page ${{p}} of 2`;
                renderTable();
            }}

            function renderTable() {{
                const tbody = document.getElementById('table-body');
                tbody.innerHTML = "";
                const slice = currentPage === 1 ? allLeads.slice(0, 3) : allLeads.slice(3, 6);
                
                slice.forEach(lead => {{
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td>${{lead.id}}</td>
                        <td>${{lead.company}}</td>
                        <td>
                            <select id="tier-${{lead.id}}">
                                <option value="Free" ${{lead.tier === 'Free' ? 'selected' : ''}}>Free</option>
                                <option value="Pro" ${{lead.tier === 'Pro' ? 'selected' : ''}}>Pro</option>
                                <option value="Enterprise" ${{lead.tier === 'Enterprise' ? 'selected' : ''}}>Enterprise</option>
                            </select>
                        </td>
                        <td>
                            <select id="status-${{lead.id}}">
                                <option value="Pending" ${{lead.status === 'Pending' ? 'selected' : ''}}>Pending</option>
                                <option value="Active" ${{lead.status === 'Active' ? 'selected' : ''}}>Active</option>
                            </select>
                        </td>
                        <td><button type="button" onclick="saveRow(${{lead.id}})">Save</button></td>
                    `;
                    tbody.appendChild(tr);
                }});
            }}

            async function saveRow(id) {{
                const tier = document.getElementById(`tier-${{id}}`).value;
                const status = document.getElementById(`status-${{id}}`).value;
                await fetch('/api/update-lead', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ id, tier, status }})
                }});
                await loadData();
            }}

            loadData();
        </script>
    </body>
    </html>
    """
