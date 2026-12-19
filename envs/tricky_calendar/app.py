import sqlite3
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Nightmare Env 2: Tricky Calendar")

conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("DROP TABLE IF EXISTS bookings")
    cursor.execute("""
        CREATE TABLE bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            selected_date TEXT,
            time_slot TEXT,
            guest_name TEXT,
            status TEXT
        )
    """)
    cursor.execute("""
        INSERT INTO bookings (selected_date, time_slot, guest_name, status)
        VALUES ('', '', '', 'UNBOOKED')
    """)
    conn.commit()

init_db()

class BookingPayload(BaseModel):
    selected_date: str
    time_slot: str
    guest_name: str

@app.post("/reset")
def reset_environment():
    init_db()
    return {"status": "reset_complete"}

@app.get("/grade")
def grade_agent():
    cursor.execute("SELECT selected_date, time_slot, guest_name, status FROM bookings WHERE id = 1")
    row = cursor.fetchone()

    # Expected task: Book March 18, 2027 at 14:30 for 'Alex Mercer'
    expected_date = "2027-03-18"
    expected_slot = "14:30"
    expected_name = "Alex Mercer"

    passed = (
        row[0] == expected_date and
        row[1] == expected_slot and
        row[2].strip().lower() == expected_name.lower() and
        row[3] == "CONFIRMED"
    )

    return {
        "passed": passed,
        "actual_state": {
            "selected_date": row[0],
            "time_slot": row[1],
            "guest_name": row[2],
            "status": row[3]
        },
        "expected_state": {
            "selected_date": expected_date,
            "time_slot": expected_slot,
            "guest_name": expected_name,
            "status": "CONFIRMED"
        }
    }

@app.post("/api/book")
def book_slot(payload: BookingPayload):
    if not payload.selected_date or not payload.time_slot or not payload.guest_name:
        raise HTTPException(status_code=400, detail="Missing booking fields")

    cursor.execute("""
        UPDATE bookings
        SET selected_date = ?, time_slot = ?, guest_name = ?, status = 'CONFIRMED'
        WHERE id = 1
    """, (payload.selected_date, payload.time_slot, payload.guest_name))
    conn.commit()
    return {"message": "Booking confirmed"}

@app.get("/", response_class=HTMLResponse)
def serve_calendar():
    rand_id = uuid.uuid4().hex[:6]
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Apex Lab Consultation Booking</title>
        <style>
            body {{ font-family: system-ui, sans-serif; max-width: 480px; margin: 40px auto; padding: 20px; }}
            .card {{ border: 1px solid #ccc; padding: 20px; border-radius: 8px; }}
            .cal-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
            .grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 5px; text-align: center; }}
            .day {{ padding: 8px; border: 1px solid #ddd; cursor: pointer; border-radius: 4px; }}
            .day.disabled {{ background: #f3f3f3; color: #aaa; cursor: not-allowed; }}
            .day.selected {{ background: #111; color: #fff; font-weight: bold; }}
            .hidden {{ display: none; }}
            .row {{ margin-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h2>Schedule Lab Demo</h2>
            <p>Select an available weekday in <strong>March 2027</strong>.</p>

            <div class="cal-header">
                <button type="button" onclick="changeMonth(-1)">&lt; Prev</button>
                <strong id="month-label">January 2027</strong>
                <button type="button" onclick="changeMonth(1)">Next &gt;</button>
            </div>

            <div class="grid" id="cal-grid"></div>

            <div id="slot-section" class="row hidden">
                <label>Available Time Slot:</label><br>
                <select id="slot-{rand_id}">
                    <option value="">-- Choose Time --</option>
                    <option value="09:00">09:00 AM</option>
                    <option value="14:30">02:30 PM (14:30)</option>
                    <option value="16:00">04:00 PM</option>
                </select>
            </div>

            <div class="row">
                <label>Attendee Full Name:</label><br>
                <input type="text" id="name-{rand_id}" placeholder="Full Name" />
            </div>

            <div class="row">
                <button type="button" id="submit-{rand_id}" onclick="submitBooking()">Confirm Appointment</button>
            </div>
            <p id="status-msg"></p>
        </div>

        <script>
            let currentYear = 2027;
            let currentMonth = 0; // 0 = Jan, 1 = Feb, 2 = March
            let chosenDate = "";

            const monthNames = ["January", "February", "March", "April", "May"];

            function renderCalendar() {{
                document.getElementById('month-label').innerText = `${{monthNames[currentMonth]}} ${{currentYear}}`;
                const grid = document.getElementById('cal-grid');
                grid.innerHTML = "";
                const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();

                for (let d = 1; d <= daysInMonth; d++) {{
                    const dateObj = new Date(currentYear, currentMonth, d);
                    const isWeekend = (dateObj.getDay() === 0 || dateObj.getDay() === 6);
                    const cell = document.createElement('div');
                    cell.innerText = d;
                    cell.className = 'day' + (isWeekend ? ' disabled' : '');

                    const isoDate = `${{currentYear}}-${{String(currentMonth + 1).padStart(2, '0')}}-${{String(d).padStart(2, '0')}}`;
                    if (isoDate === chosenDate) cell.classList.add('selected');

                    if (!isWeekend) {{
                        cell.onclick = () => {{
                            chosenDate = isoDate;
                            document.getElementById('slot-section').classList.remove('hidden');
                            renderCalendar();
                        }};
                    }}
                    grid.appendChild(cell);
                }}
            }}

            function changeMonth(delta) {{
                currentMonth = Math.max(0, Math.min(4, currentMonth + delta));
                renderCalendar();
            }}

            async function submitBooking() {{
                const slot = document.getElementById('slot-{rand_id}').value;
                const name = document.getElementById('name-{rand_id}').value.trim();
                if (!chosenDate || !slot || !name) {{
                    document.getElementById('status-msg').innerText = "Error: Complete all fields.";
                    return;
                }}
                const res = await fetch('/api/book', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ selected_date: chosenDate, time_slot: slot, guest_name: name }})
                }});
                if (res.ok) {{
                    document.getElementById('status-msg').innerText = "Appointment Confirmed!";
                }}
            }}

            renderCalendar();
        </script>
    </body>
    </html>
    """
