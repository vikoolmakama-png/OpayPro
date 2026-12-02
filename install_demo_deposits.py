from pathlib import Path
import secrets

app_path = Path("app.py")
s = app_path.read_text()

if "demo_deposit_requests" in s:
    print("Demo deposit system already appears to be installed.")
    raise SystemExit

# New accounts must start with zero demo funds.
s = s.replace("VALUES(?,?,?,?,?,10000)", "VALUES(?,?,?,?,?,0)")

# Add deposit requests table.
s = s.replace(
    '    con.commit()\n    con.close()\n\ndef login_required',
    '''
    con.execute("""
    CREATE TABLE IF NOT EXISTS demo_deposit_requests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        sender_name TEXT NOT NULL,
        package_amount INTEGER NOT NULL,
        demo_credit INTEGER NOT NULL,
        reference TEXT UNIQUE NOT NULL,
        status TEXT DEFAULT 'PENDING',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        approved_at TIMESTAMP
    )
    """)

    con.commit()
    con.close()

def login_required'''
)

# Activation helper.
s = s.replace(
    'def login_required(f):',
    '''
def demo_activated(user_id):
    con = db()
    row = con.execute("""
        SELECT id FROM demo_deposit_requests
        WHERE user_id=? AND status='APPROVED'
        LIMIT 1
    """, (user_id,)).fetchone()
    con.close()
    return row is not None

def login_required(f):'''
)

# Lock transfer page and account verification.
s = s.replace(
    'def transfer_bank():\n    return render_template("transfer_bank.html")',
    '''def transfer_bank():
    if not demo_activated(session["user_id"]):
        flash("Activate your demo wallet with an approved demo deposit first.")
        return redirect("/deposit")
    return render_template("transfer_bank.html")'''
)

s = s.replace(
    'def api_banks():\n    try:',
    '''def api_banks():
    if not demo_activated(session["user_id"]):
        return {"error": "Your demo wallet is not activated."}, 403
    try:'''
)

s = s.replace(
    'def account_name():\n    body = request.get_json(silent=True) or {}',
    '''def account_name():
    if not demo_activated(session["user_id"]):
        return {"error": "Your demo wallet is not activated."}, 403
    body = request.get_json(silent=True) or {}'''
)

s = s.replace(
    'def transfer_amount():\n    recipient = session.get("transfer_recipient")',
    '''def transfer_amount():
    if not demo_activated(session["user_id"]):
        session.pop("transfer_recipient", None)
        flash("Your demo wallet must be activated before transfers.")
        return redirect("/deposit")
    recipient = session.get("transfer_recipient")'''
)

# Deposit and admin routes.
routes = '''

@app.route("/deposit", methods=["GET", "POST"])
@login_required
def deposit():
    packages = {10000: 500000, 20000: 1500000}

    if request.method == "POST":
        sender = request.form.get("sender_name", "").strip()[:100]
        try:
            package = int(request.form.get("package", "0"))
        except ValueError:
            package = 0

        if not sender or package not in packages:
            flash("Please enter your sender name and select a valid demo package.")
            return redirect("/deposit")

        reference = "DDEP-" + secrets.token_hex(6).upper()
        con = db()
        con.execute("""
            INSERT INTO demo_deposit_requests
            (user_id, sender_name, package_amount, demo_credit, reference)
            VALUES (?, ?, ?, ?, ?)
        """, (session["user_id"], sender, package, packages[package], reference))
        con.commit()
        con.close()

        flash("Demo deposit request submitted. Waiting for admin approval.")
        return redirect("/deposit")

    con = db()
    requests_list = con.execute("""
        SELECT * FROM demo_deposit_requests
        WHERE user_id=? ORDER BY id DESC
    """, (session["user_id"],)).fetchall()
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    con.close()

    return render_template(
        "deposit.html",
        requests=requests_list,
        balance=user["balance"] if user else 0,
        activated=demo_activated(session["user_id"])
    )


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("demo_admin"):
        if request.method == "POST":
            password = request.form.get("password", "")
            if secrets.compare_digest(
                password, os.getenv("DEMO_ADMIN_PASSWORD", "")
            ) and os.getenv("DEMO_ADMIN_PASSWORD"):
                session["demo_admin"] = True
                return redirect("/admin")
            flash("Incorrect admin password.")
        return render_template("admin_login.html")

    con = db()
    requests_list = con.execute("""
        SELECT d.*, u.fullname, u.phone, u.email
        FROM demo_deposit_requests d
        JOIN demo_users u ON u.id=d.user_id
        ORDER BY CASE d.status WHEN 'PENDING' THEN 0 ELSE 1 END, d.id DESC
    """).fetchall()
    con.close()
    return render_template("admin_deposits.html", requests=requests_list)


@app.route("/admin/deposit/<int:deposit_id>/<action>", methods=["POST"])
def admin_deposit_action(deposit_id, action):
    if not session.get("demo_admin"):
        return redirect("/admin")

    if action not in ("approve", "reject"):
        return redirect("/admin")

    con = db()
    try:
        con.execute("BEGIN IMMEDIATE")
        item = con.execute("""
            SELECT * FROM demo_deposit_requests
            WHERE id=? AND status='PENDING'
        """, (deposit_id,)).fetchone()

        if not item:
            flash("This request has already been processed.")
        elif action == "approve":
            con.execute("""
                UPDATE demo_users SET balance=balance+?
                WHERE id=?
            """, (item["demo_credit"], item["user_id"]))
            con.execute("""
                UPDATE demo_deposit_requests
                SET status='APPROVED', approved_at=CURRENT_TIMESTAMP
                WHERE id=? AND status='PENDING'
            """, (deposit_id,))
            flash("Demo deposit approved and demo balance credited.")
        else:
            con.execute("""
                UPDATE demo_deposit_requests SET status='REJECTED'
                WHERE id=? AND status='PENDING'
            """, (deposit_id,))
            flash("Demo deposit request rejected.")

        con.commit()
    except Exception:
        con.rollback()
        app.logger.exception("Admin deposit action failed")
        flash("Could not process the request.")
    finally:
        con.close()

    return redirect("/admin")


@app.route("/admin/logout")
def admin_logout():
    session.pop("demo_admin", None)
    return redirect("/admin")

'''

s = s.replace('@app.route("/logout")', routes + '\n@app.route("/logout")')

app_path.write_text(s)

# Make the dashboard Add Money link open the deposit page.
dashboard = Path("templates/dashboard.html")
if dashboard.exists():
    html = dashboard.read_text()
    html = html.replace('href="#services">+ Add Money', 'href="/deposit">+ Add Money')
    dashboard.write_text(html)

Path("templates/deposit.html").write_text("""<!DOCTYPE html>
<html><head><title>Demo Deposit</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;background:#f3f6f8;color:#17212b;font-family:Arial,sans-serif;padding:18px}
.wrap{max-width:520px;margin:20px auto}.card{background:white;padding:20px;border-radius:16px;margin:14px 0;box-shadow:0 3px 15px #0001}
h2{margin-top:0}.package{border:1px solid #dce5e9;padding:15px;border-radius:12px;margin:10px 0}
input,select,button{box-sizing:border-box;width:100%;padding:14px;margin:8px 0;border-radius:9px;border:1px solid #ccd5da;font-size:16px}
button{background:#087d42;color:white;border:0;font-weight:bold}.muted{color:#687782;font-size:13px}
.status{font-weight:bold;color:#087d42}.back{color:#087d42;text-decoration:none}
</style></head><body><div class="wrap">
<a class="back" href="/dashboard">← Back to dashboard</a>
<div class="card"><h2>💳 Activate Demo Wallet</h2>
<p>Current demo balance: <b>₦{{ "{:,.2f}".format(balance) }}</b></p>
<p>{% if activated %}✅ Your demo wallet is activated.{% else %}Your demo wallet requires admin approval before transfers are enabled.{% endif %}</p>
</div>
<div class="card"><h3>🎁 Demo Credit Packages</h3>
<div class="package"><b>₦10,000 demo package</b><br>Receive ₦500,000 simulated demo credits</div>
<div class="package"><b>₦20,000 demo package</b><br>Receive ₦1,500,000 simulated demo credits</div>
<p class="muted">These are simulated demo packages. No real payment or bank deposit is requested or processed.</p>
<form method="POST">
<label>Sender name</label><input name="sender_name" required maxlength="100" placeholder="Enter demo sender name">
<label>Select demo package</label><select name="package" required>
<option value="">Choose package</option>
<option value="10000">₦10,000 → ₦500,000 demo credits</option>
<option value="20000">₦20,000 → ₦1,500,000 demo credits</option>
</select><button type="submit">Submit Demo Deposit Request</button>
</form></div>
<div class="card"><h3>📋 My Deposit Requests</h3>
{% for item in requests %}
<p><b>{{ item.reference }}</b><br>Package: ₦{{ "{:,.0f}".format(item.package_amount) }}<br>Demo credits: ₦{{ "{:,.0f}".format(item.demo_credit) }}<br>Status: <span class="status">{{ item.status }}</span></p><hr>
{% else %}<p>No deposit requests yet.</p>{% endfor %}
</div></div></body></html>""")

Path("templates/admin_login.html").write_text("""<!DOCTYPE html><html><head><title>Demo Admin Login</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{font-family:Arial;background:#101820;padding:25px}.box{max-width:400px;margin:70px auto;background:white;padding:25px;border-radius:14px}
input,button{width:100%;box-sizing:border-box;padding:14px;margin-top:12px}button{background:#087d42;color:white;border:0;border-radius:8px}
</style></head><body><div class="box"><h2>🔐 Demo Admin</h2><form method="POST"><input name="password" type="password" placeholder="Admin password" required><button>Login</button></form></div></body></html>""")

Path("templates/admin_deposits.html").write_text("""<!DOCTYPE html><html><head><title>Demo Admin Deposits</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{font-family:Arial;background:#f2f5f6;padding:15px;color:#18232b}.wrap{max-width:850px;margin:auto}.item{background:white;padding:17px;border-radius:12px;margin:13px 0}
button{padding:11px 16px;border:0;border-radius:7px;color:white;background:#087d42;margin:5px}button.reject{background:#b52b35}
</style></head><body><div class="wrap"><h2>🛡️ Demo Deposit Approvals</h2><a href="/admin/logout">Logout</a>
{% for item in requests %}<div class="item"><h3>{{ item.fullname }} · {{ item.phone }}</h3>
<p>Sender name: {{ item.sender_name }}</p><p>Package: ₦{{ "{:,.0f}".format(item.package_amount) }}</p>
<p>Demo credits: ₦{{ "{:,.0f}".format(item.demo_credit) }}</p><p>Reference: {{ item.reference }}</p>
<p>Status: <b>{{ item.status }}</b></p>
{% if item.status == 'PENDING' %}
<form method="POST" action="/admin/deposit/{{ item.id }}/approve" style="display:inline"><button>Approve & Credit Demo Balance</button></form>
<form method="POST" action="/admin/deposit/{{ item.id }}/reject" style="display:inline"><button class="reject">Reject</button></form>
{% endif %}</div>{% else %}<p>No deposit requests.</p>{% endfor %}
</div></body></html>""")

# Generate a unique admin password and save it in the local .env file.
env = Path(".env")
lines = env.read_text().splitlines() if env.exists() else []
if not any(line.startswith("DEMO_ADMIN_PASSWORD=") for line in lines):
    password = secrets.token_urlsafe(12)
    with env.open("a") as f:
        f.write("\\nDEMO_ADMIN_PASSWORD=" + password + "\\n")
else:
    password = next(line.split("=",1)[1] for line in lines if line.startswith("DEMO_ADMIN_PASSWORD="))

print("Demo deposit system installed.")
print("Admin URL: http://127.0.0.1:5000/admin")
print("Admin password:", password)
print("Keep this password private.")
