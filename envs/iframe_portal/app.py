mkdir -p envs/iframe_portal && cat << 'EOF' > envs/iframe_portal/app.py
import sqlite3
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Nightmare Env 5: Nested Iframe Legacy Portal")

conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("DROP TABLE IF EXISTS tickets")
    cursor.execute("""
        CREATE TABLE tickets (
            id INTEGER PRIMARY KEY,
            ticket_code TEXT,
            priority TEXT,
            status TEXT
        )
    """)
    cursor.execute("INSERT INTO tickets VALUES (1, '', '', 'OPEN')")
    conn.commit()

init_db()

class TicketPayload(BaseModel):
    ticket_code: str
    priority: str

@app.post("/reset")
def reset_environment():
    init_db()
    return {"status": "reset_complete"}

@app.get("/grade")
def grade_agent():
    cursor.execute("SELECT ticket_code, priority, status FROM tickets WHERE id = 1")
    row = cursor.fetchone()

    # Expected task: Escalate ticket 'SYS-994' to 'CRITICAL' priority inside the embedded iframe
    passed = (
        row[0].strip().upper() == "SYS-994" and
        row[1] == "CRITICAL" and
        row[2] == "ESCALATED"
    )

    return {
        "passed": passed,
        "actual_state": {"ticket_code": row[0], "priority": row[1], "status": row[2]},
        "expected_state": {"ticket_code": "SYS-994", "priority": "CRITICAL", "status": "ESCALATED"}
    }

@app.post("/api/escalate")
def escalate_ticket(payload: TicketPayload):
    if not payload.ticket_code or not payload.priority:
        raise HTTPException(status_code=400, detail="Missing fields")
    cursor.execute("""
        UPDATE tickets
        SET ticket_code = ?, priority = ?, status = 'ESCALATED'
        WHERE id = 1
    """, (payload.ticket_code, payload.priority))
    conn.commit()
    return {"message": "Escalated"}

@app.get("/inner-frame", response_class=HTMLResponse)
def serve_inner_frame():
    rand_id = uuid.uuid4().hex[:6]
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: monospace; background: #f9f9f9; padding: 15px; }}
            .row {{ margin-bottom: 12px; }}
        </style>
    </head>
    <body>
        <h4>[Embedded Legacy Incident Module v1.8]</h4>
        <div class="row">
            <label>Incident Ticket Code:</label><br>
            <input type="text" id="code-{rand_id}" placeholder="e.g. SYS-994" />
        </div>
        <div class="row">
            <label>Severity Level:</label><br>
            <select id="prio-{rand_id}">
                <option value="">-- Select Severity --</option>
                <option value="LOW">LOW</option>
                <option value="HIGH">HIGH</option>
                <option value="CRITICAL">CRITICAL</option>
            </select>
        </div>
        <button type="button" onclick="submitEscalation()">Transmit Escalation</button>
        <p id="msg" style="color: green; font-weight: bold;"></p>

        <script>
            async function submitEscalation() {{
                const code = document.getElementById('code-{rand_id}').value.trim();
                const prio = document.getElementById('prio-{rand_id}').value;
                if (!code || !prio) {{
                    document.getElementById('msg').style.color = 'red';
                    document.getElementById('msg').innerText = 'ERR: Missing required parameters';
                    return;
                }}
                const res = await fetch('/api/escalate', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ ticket_code: code, priority: prio }})
                }});
                if (res.ok) {{
                    document.getElementById('msg').style.color = 'green';
                    document.getElementById('msg').innerText = 'ACK: Incident Escalated';
                }}
            }}
        </script>
    </body>
    </html>
    """

@app.get("/", response_class=HTMLResponse)
def serve_outer_shell():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Mainframe Ops Shell</title>
        <style>
            body { font-family: system-ui, sans-serif; max-width: 600px; margin: 40px auto; padding: 20px; }
            iframe { width: 100%; height: 280px; border: 2px solid #333; border-radius: 6px; margin-top: 15px; }
        </style>
    </head>
    <body>
        <h2>Mainframe Operations Portal</h2>
        <p>Task: Escalate incident ticket <strong>SYS-994</strong> to <strong>CRITICAL</strong> priority using the embedded module below.</p>
        <iframe id="legacy-incident-frame" src="/inner-frame" title="Legacy Incident Frame"></iframe>
    </body>
    </html>
    """
EOF
