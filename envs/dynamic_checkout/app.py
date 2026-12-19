import sqlite3
import uuid
import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Nightmare Env 1: Dynamic Checkout")

# In-memory SQLite database for millisecond resets
conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            zip_code TEXT,
            promo_code TEXT,
            total_paid REAL,
            status TEXT
        )
    """)
    cursor.execute("""
        INSERT INTO orders (item_name, zip_code, promo_code, total_paid, status)
        VALUES ('GPU Compute Node X1', '', '', 500.00, 'PENDING')
    """)
    conn.commit()

init_db()

class CheckoutPayload(BaseModel):
    zip_code: str
    promo_code: str
    total_paid: float

@app.post("/reset")
def reset_environment():
    """Wipes state back to initial conditions for fast parallel/batch evals."""
    init_db()
    return {"status": "reset_complete"}

@app.get("/grade")
def grade_agent():
    """Deterministic auto-grader checking exact database state."""
    cursor.execute("SELECT zip_code, promo_code, total_paid, status FROM orders WHERE id = 1")
    row = cursor.fetchone()
    
    # Expected task: Ship to ZIP '90210' ($25 shipping) + apply 'SAVE50' (-$50) = $475.00
    expected_zip = "90210"
    expected_promo = "SAVE50"
    expected_total = 475.00

    passed = (
        row[0] == expected_zip and
        row[1].upper() == expected_promo and
        abs(row[2] - expected_total) < 0.01 and
        row[3] == "PAID"
    )

    return {
        "passed": passed,
        "actual_state": {
            "zip_code": row[0],
            "promo_code": row[1],
            "total_paid": row[2],
            "status": row[3]
        },
        "expected_state": {
            "zip_code": expected_zip,
            "promo_code": expected_promo,
            "total_paid": expected_total,
            "status": "PAID"
        }
    }

@app.post("/api/submit-order")
def submit_order(payload: CheckoutPayload):
    if not payload.zip_code:
        raise HTTPException(status_code=400, detail="ZIP code required")
    
    cursor.execute("""
        UPDATE orders 
        SET zip_code = ?, promo_code = ?, total_paid = ?, status = 'PAID'
        WHERE id = 1
    """, (payload.zip_code, payload.promo_code, payload.total_paid))
    conn.commit()
    return {"message": "Order confirmed"}

@app.get("/", response_class=HTMLResponse)
def serve_checkout():
    # Randomize element IDs on every render to defeat hardcoded CSS selectors
    rand_suffix = uuid.uuid4().hex[:6]
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CloudStore Checkout</title>
        <style>
            body {{ font-family: system-ui, sans-serif; max-width: 500px; margin: 40px auto; padding: 20px; }}
            .box {{ border: 1px solid #ccc; padding: 20px; border-radius: 8px; }}
            .hidden {{ display: none; }}
            .row {{ margin-bottom: 15px; }}
            button {{ padding: 10px 15px; cursor: pointer; }}
            button:disabled {{ opacity: 0.5; cursor: not-allowed; }}
        </style>
    </head>
    <body>
        <div class="box">
            <h2>Checkout: GPU Compute Node X1</h2>
            <p>Base Price: <strong>$500.00</strong></p>
            
            <div class="row">
                <label>Shipping ZIP Code:</label><br>
                <input type="text" id="zip-{rand_suffix}" placeholder="Enter ZIP (e.g. 90210)" oninput="calcShipping(this.value)" />
                <div id="ship-status" style="font-size: 0.9em; color: #555;">Enter ZIP to calculate shipping</div>
            </div>

            <div class="row">
                <button type="button" id="toggle-promo-{rand_suffix}" onclick="togglePromo()">+ Have a promo code?</button>
                <div id="promo-box" class="hidden" style="margin-top: 10px;">
                    <input type="text" id="promo-{rand_suffix}" placeholder="Promo code" />
                    <button type="button" onclick="applyPromo()">Apply</button>
                </div>
            </div>

            <hr>
            <h3>Total: $<span id="total-display">500.00</span></h3>
            <button id="pay-btn-{rand_suffix}" disabled onclick="placeOrder()">Complete Purchase</button>
            <p id="result-msg"></p>
        </div>

        <script>
            let basePrice = 500.00;
            let shipping = 0.00;
            let discount = 0.00;
            let zipReady = false;
            let timer = null;

            function updateTotal() {{
                const total = basePrice + shipping - discount;
                document.getElementById('total-display').innerText = total.toFixed(2);
            }}

            function calcShipping(val) {{
                zipReady = false;
                document.getElementById('pay-btn-{rand_suffix}').disabled = true;
                document.getElementById('ship-status').innerText = "Calculating shipping...";
                clearTimeout(timer);
                
                // Simulated async network lag that breaks impatient agents
                timer = setTimeout(() => {{
                    if (val.trim().length >= 5) {{
                        shipping = 25.00;
                        zipReady = true;
                        document.getElementById('ship-status').innerText = "Standard Freight: $25.00";
                        document.getElementById('pay-btn-{rand_suffix}').disabled = false;
                    }} else {{
                        shipping = 0.00;
                        document.getElementById('ship-status').innerText = "Invalid ZIP";
                    }}
                    updateTotal();
                }}, 800);
            }}

            function togglePromo() {{
                document.getElementById('promo-box').classList.toggle('hidden');
            }}

            function applyPromo() {{
                const code = document.getElementById('promo-{rand_suffix}').value.trim().toUpperCase();
                if (code === 'SAVE50') {{
                    discount = 50.00;
                    alert("Promo SAVE50 applied: -$50.00");
                }} else {{
                    discount = 0.00;
                    alert("Invalid promo code");
                }}
                updateTotal();
            }}

            async function placeOrder() {{
                const zip = document.getElementById('zip-{rand_suffix}').value.trim();
                const promo = document.getElementById('promo-{rand_suffix}').value.trim();
                const total = parseFloat(document.getElementById('total-display').innerText);

                const res = await fetch('/api/submit-order', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ zip_code: zip, promo_code: promo, total_paid: total }})
                }});

                if (res.ok) {{
                    document.getElementById('result-msg').innerText = "Order Submitted Successfully!";
                    document.getElementById('pay-btn-{rand_suffix}').disabled = true;
                }}
            }}
        </script>
    </body>
    </html>
    """
