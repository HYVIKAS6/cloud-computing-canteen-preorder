from flask import Flask, request, redirect, url_for, render_template_string
import sqlite3
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
DB = Path(__file__).with_name("canteen.db")

SAMPLE_MENU = [
    ("Masala Dosa", "South Indian", 45.0, "Crispy crepe with spiced potato filling and chutney"),
    ("Idli Vada (2 pcs)", "South Indian", 35.0, "Steamed rice cakes with crispy lentil vada and sambar"),
    ("Veg Puff", "Bakery", 20.0, "Flaky golden pastry stuffed with spiced vegetables"),
    ("Samosa (2 pcs)", "Snacks", 25.0, "Crispy triangular pastry with potato and peas filling"),
    ("Veg Fried Rice", "Meals", 60.0, "Stir-fried rice with fresh seasonal vegetables"),
    ("Cheese Sandwich", "Snacks", 40.0, "Grilled bread layered with melted cheese and herbs"),
    ("Masala Tea", "Beverages", 15.0, "Hot brewed tea infused with ginger and cardamom"),
    ("Cold Coffee", "Beverages", 35.0, "Chilled blended coffee topped with light foam"),
]

PICKUP_SLOTS = [
    "10:30 AM - 10:45 AM",
    "11:00 AM - 11:15 AM",
    "12:30 PM - 12:45 PM",
    "01:00 PM - 01:15 PM",
    "01:30 PM - 01:45 PM",
    "03:30 PM - 03:45 PM",
    "04:00 PM - 04:15 PM",
]


def init_db():
    with sqlite3.connect(DB) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT NOT NULL UNIQUE,
                student_name TEXT NOT NULL,
                usn TEXT NOT NULL,
                item_name TEXT NOT NULL,
                unit_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                total_cost REAL NOT NULL,
                pickup_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Confirmed',
                created_at TEXT NOT NULL
            )
            """
        )
        count = db.execute("SELECT COUNT(*) FROM menu").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT INTO menu (name, category, price, description) VALUES (?, ?, ?, ?)",
                SAMPLE_MENU,
            )


BASE_STYLE = """
<style>
  body { font-family: Arial, sans-serif; margin: 0; background: #f4f6f9; color: #1f2933; }
  header { background: #1e3a5f; color: #fff; padding: 18px 28px; }
  header h1 { margin: 0; font-size: 22px; }
  header p { margin: 4px 0 0; font-size: 13px; color: #d9e2ec; }
  .wrap { max-width: 960px; margin: 22px auto; padding: 0 18px 40px; }
  .card { background: #fff; border: 1px solid #d9e2ec; border-radius: 6px; padding: 18px 20px; margin-bottom: 18px; }
  h2 { margin: 0 0 12px; font-size: 17px; color: #1e3a5f; border-bottom: 1px solid #e6ebf1; padding-bottom: 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th, td { border: 1px solid #d9e2ec; padding: 8px 10px; text-align: left; }
  th { background: #1e3a5f; color: #fff; }
  tr:nth-child(even) td { background: #f8fafc; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  label { display: block; font-weight: bold; font-size: 13px; margin-bottom: 4px; }
  input, select { width: 100%; box-sizing: border-box; padding: 8px 10px; border: 1px solid #bcccdc; border-radius: 4px; font-size: 14px; }
  .btn { background: #1e3a5f; color: #fff; border: none; padding: 10px 18px; border-radius: 4px; font-size: 14px; cursor: pointer; text-decoration: none; display: inline-block; }
  .btn:hover { background: #152b47; }
  .btn-del { background: #b91c1c; padding: 5px 10px; font-size: 12px; }
  .btn-sec { background: #486581; }
  .err { background: #fee2e2; color: #991b1b; padding: 10px 12px; border-radius: 4px; margin-bottom: 12px; font-size: 13px; }
  .token-box { background: #eff6ff; border: 2px dashed #1e3a5f; border-radius: 6px; padding: 18px; text-align: center; margin: 14px 0; }
  .token-code { font-size: 30px; font-weight: bold; color: #1e3a5f; letter-spacing: 2px; margin: 6px 0; }
  .summary-row { display: flex; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid #e6ebf1; font-size: 14px; }
  .summary-row.total { font-weight: bold; font-size: 16px; color: #1e3a5f; border-bottom: none; padding-top: 10px; }
</style>
"""

HOME_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>College Canteen Pre-Ordering</title>
  """ + BASE_STYLE + """
</head>
<body>
  <header>
    <h1>College Canteen Pre-Ordering</h1>
    <p>MIT Mysore &bull; Cloud Computing Mini Project (M23BCS505B) &bull; Deployed on OpenStack Ubuntu VM</p>
  </header>
  <div class="wrap">
    <div class="card">
      <h2>1. Canteen Snack Menu</h2>
      <table>
        <thead>
          <tr><th>#</th><th>Item</th><th>Category</th><th>Price (INR)</th><th>Description</th></tr>
        </thead>
        <tbody>
          {% for item in menu %}
          <tr>
            <td>{{ item[0] }}</td>
            <td><strong>{{ item[1] }}</strong></td>
            <td>{{ item[2] }}</td>
            <td>&#8377; {{ "%.2f"|format(item[3]) }}</td>
            <td>{{ item[4] }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div class="card">
      <h2>2. Place Pre-Order</h2>
      {% if error %}
      <div class="err">{{ error }}</div>
      {% endif %}
      <form method="post" action="/order">
        <div class="grid">
          <div>
            <label for="student_name">Student Name</label>
            <input id="student_name" name="student_name" placeholder="e.g., Vikas H.Y." required>
          </div>
          <div>
            <label for="usn">USN</label>
            <input id="usn" name="usn" placeholder="e.g., 4MH24CA058" required>
          </div>
          <div>
            <label for="item_id">Select Snack Item</label>
            <select id="item_id" name="item_id" required>
              {% for item in menu %}
              <option value="{{ item[0] }}">{{ item[1] }} &mdash; &#8377; {{ "%.2f"|format(item[3]) }}</option>
              {% endfor %}
            </select>
          </div>
          <div>
            <label for="quantity">Quantity</label>
            <input id="quantity" name="quantity" type="number" min="1" max="20" value="1" required>
          </div>
          <div style="grid-column: span 2;">
            <label for="pickup_time">Preferred Pickup Time</label>
            <select id="pickup_time" name="pickup_time" required>
              {% for slot in slots %}
              <option value="{{ slot }}">{{ slot }}</option>
              {% endfor %}
            </select>
          </div>
        </div>
        <p style="margin-top: 14px; margin-bottom: 0;">
          <button type="submit" class="btn">Place Pre-Order &amp; Generate Token</button>
        </p>
      </form>
    </div>

    <div class="card">
      <h2>3. Active &amp; Recent Pre-Orders (SQLite Persisted)</h2>
      {% if orders %}
      <table>
        <thead>
          <tr><th>Token</th><th>Student (USN)</th><th>Item</th><th>Qty</th><th>Total</th><th>Pickup Time</th><th>Action</th></tr>
        </thead>
        <tbody>
          {% for o in orders %}
          <tr>
            <td><a href="/confirmation/{{ o[1] }}"><strong>{{ o[1] }}</strong></a></td>
            <td>{{ o[2] }} ({{ o[3] }})</td>
            <td>{{ o[4] }}</td>
            <td>{{ o[6] }}</td>
            <td>&#8377; {{ "%.2f"|format(o[7]) }}</td>
            <td>{{ o[8] }}</td>
            <td>
              <form method="post" action="/cancel/{{ o[0] }}" style="margin:0;">
                <button type="submit" class="btn btn-del">Cancel</button>
              </form>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
      {% else %}
      <p style="color:#627d98; font-size:14px;">No pre-orders placed yet. Use the form above to submit a sample order.</p>
      {% endif %}
    </div>
  </div>
</body>
</html>
"""

CONFIRM_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Order Confirmation &mdash; {{ order[1] }}</title>
  """ + BASE_STYLE + """
</head>
<body>
  <header>
    <h1>Order Confirmation &amp; Pickup Token</h1>
    <p>MIT Mysore &bull; College Canteen Pre-Ordering</p>
  </header>
  <div class="wrap">
    <div class="card">
      <h2>Pre-Order Confirmed</h2>
      <div class="token-box">
        <div style="font-size:13px; color:#486581;">YOUR PICKUP TOKEN</div>
        <div class="token-code">{{ order[1] }}</div>
        <div style="font-size:13px; color:#1f2933;">Show this token at the canteen counter during your pickup slot.</div>
      </div>
      <div class="summary-row"><span>Student Name</span><span>{{ order[2] }}</span></div>
      <div class="summary-row"><span>USN</span><span>{{ order[3] }}</span></div>
      <div class="summary-row"><span>Snack Item</span><span>{{ order[4] }}</span></div>
      <div class="summary-row"><span>Unit Price</span><span>&#8377; {{ "%.2f"|format(order[5]) }}</span></div>
      <div class="summary-row"><span>Quantity</span><span>{{ order[6] }}</span></div>
      <div class="summary-row"><span>Pickup Time Slot</span><span><strong>{{ order[8] }}</strong></span></div>
      <div class="summary-row"><span>Status</span><span>{{ order[9] }}</span></div>
      <div class="summary-row"><span>Order Timestamp</span><span>{{ order[10] }}</span></div>
      <div class="summary-row total"><span>Total Payable Amount</span><span>&#8377; {{ "%.2f"|format(order[7]) }}</span></div>
      <p style="margin-top: 18px; margin-bottom: 0;">
        <a href="/" class="btn">Back to Menu &amp; Orders</a>
        <button type="button" class="btn btn-sec" onclick="window.print()">Print Token</button>
      </p>
    </div>
  </div>
</body>
</html>
"""


@app.get("/")
def home():
    error = request.args.get("error")
    with sqlite3.connect(DB) as db:
        menu = db.execute("SELECT id, name, category, price, description FROM menu ORDER BY id ASC").fetchall()
        orders = db.execute(
            "SELECT id, token, student_name, usn, item_name, unit_price, quantity, total_cost, pickup_time, status, created_at "
            "FROM orders ORDER BY id DESC"
        ).fetchall()
    return render_template_string(HOME_PAGE, menu=menu, orders=orders, slots=PICKUP_SLOTS, error=error)


@app.post("/order")
def create_order():
    student_name = request.form.get("student_name", "").strip()
    usn = request.form.get("usn", "").strip().upper()
    pickup_time = request.form.get("pickup_time", "").strip()

    try:
        item_id = int(request.form.get("item_id", "0"))
        quantity = int(request.form.get("quantity", "0"))
    except ValueError:
        return redirect(url_for("home", error="Invalid item or quantity value."))

    if not student_name or not usn or quantity < 1 or quantity > 20 or pickup_time not in PICKUP_SLOTS:
        return redirect(url_for("home", error="Please fill all fields correctly (quantity 1 to 20)."))

    with sqlite3.connect(DB) as db:
        item = db.execute("SELECT name, price FROM menu WHERE id=?", (item_id,)).fetchone()
        if not item:
            return redirect(url_for("home", error="Selected snack item was not found."))

        item_name, unit_price = item
        total_cost = round(unit_price * quantity, 2)
        next_num = (db.execute("SELECT COALESCE(MAX(id), 0) FROM orders").fetchone()[0]) + 101
        token = f"CNT-{next_num}"
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.execute(
            "INSERT INTO orders (token, student_name, usn, item_name, unit_price, quantity, total_cost, pickup_time, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (token, student_name, usn, item_name, unit_price, quantity, total_cost, pickup_time, "Confirmed", created_at),
        )

    return redirect(url_for("confirmation", token=token))


@app.get("/confirmation/<token>")
def confirmation(token):
    with sqlite3.connect(DB) as db:
        order = db.execute(
            "SELECT id, token, student_name, usn, item_name, unit_price, quantity, total_cost, pickup_time, status, created_at "
            "FROM orders WHERE token=?",
            (token,),
        ).fetchone()
    if not order:
        return redirect(url_for("home", error="Order token not found."))
    return render_template_string(CONFIRM_PAGE, order=order)


@app.post("/cancel/<int:order_id>")
def cancel_order(order_id):
    with sqlite3.connect(DB) as db:
        db.execute("DELETE FROM orders WHERE id=?", (order_id,))
    return redirect(url_for("home"))


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
