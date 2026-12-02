from pathlib import Path

# Create the Data page
Path("templates/data.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPay Pro | Buy Data</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;font-family:Arial,sans-serif}
body{background:#f1f8f3;color:#173c2b}
.header{background:linear-gradient(135deg,#008f50,#00c878);padding:25px 20px 65px;color:white;border-radius:0 0 28px 28px}
.top{display:flex;align-items:center;gap:14px}
.back{color:white;text-decoration:none;font-size:28px}
.brand{font-size:23px;font-weight:800}
.subtitle{font-size:13px;margin-top:8px;opacity:.9}
.container{max-width:500px;margin:-40px auto 30px;padding:0 16px}
.balance,.card{background:white;border-radius:19px;padding:20px;margin-bottom:17px;box-shadow:0 7px 24px #00552a12}
.balance small{color:#82958a}
.balance h2{color:#009b58;margin-top:8px;font-size:27px}
.title{font-weight:800;margin-bottom:16px;font-size:16px}
.networks{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.network input,.plan input{display:none}
.network label{display:block;text-align:center;padding:14px 3px;border:1.5px solid #e1ebe4;border-radius:12px;font-size:12px;font-weight:700;color:#486454}
.network label span{display:block;font-size:22px;margin-bottom:6px}
.network input:checked+label,.plan input:checked+label{background:#e7fff1;border-color:#00a85f;color:#008d4e}
.input{width:100%;padding:16px;border:1.5px solid #e1ebe4;border-radius:12px;font-size:16px;outline:none}
.input:focus{border-color:#00a85f}
.plans{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.plan label{display:block;border:1.5px solid #e1ebe4;border-radius:13px;padding:16px 10px;text-align:center;font-weight:800;color:#345441}
.plan label strong{display:block;font-size:19px;margin-bottom:7px}
.plan label small{font-size:13px}
.pay{width:100%;padding:18px;border:0;border-radius:14px;background:linear-gradient(135deg,#009b58,#00c878);color:white;font-size:17px;font-weight:800;box-shadow:0 8px 20px #00a85f35}
.note{text-align:center;color:#829389;font-size:11px;line-height:1.6;margin:18px 8px}
</style>
</head>
<body>
<header class="header">
 <div class="top"><a class="back" href="/dashboard">‹</a><div class="brand">OPay Pro</div></div>
 <div class="subtitle">Affordable data bundles for every network</div>
</header>

<main class="container">
 <section class="balance">
  <small>Available Demo Balance</small>
  <h2>₦{{ "{:,.2f}".format(balance|default(0)|float) }}</h2>
 </section>

 <form method="POST" action="/data/buy">

  <section class="card">
   <div class="title">Select Network</div>
   <div class="networks">
    <div class="network"><input id="mtn" type="radio" name="network" value="MTN" required><label for="mtn"><span>🟡</span>MTN</label></div>
    <div class="network"><input id="airtel" type="radio" name="network" value="Airtel"><label for="airtel"><span>🔴</span>Airtel</label></div>
    <div class="network"><input id="glo" type="radio" name="network" value="Glo"><label for="glo"><span>🟢</span>Glo</label></div>
    <div class="network"><input id="mobile" type="radio" name="network" value="9mobile"><label for="mobile"><span>🟢</span>9mobile</label></div>
   </div>
  </section>

  <section class="card">
   <div class="title">Phone Number</div>
   <input class="input" type="tel" name="phone" placeholder="Enter 11-digit phone number" maxlength="11" minlength="11" pattern="0[789][01][0-9]{8}" inputmode="numeric" required>
  </section>

  <section class="card">
   <div class="title">Select Data Bundle</div>
   <div class="plans">
    <div class="plan"><input type="radio" name="bundle" id="b100" value="100MB" required><label for="b100"><strong>100MB</strong><small>₦100</small></label></div>
    <div class="plan"><input type="radio" name="bundle" id="b200" value="200MB"><label for="b200"><strong>200MB</strong><small>₦200</small></label></div>
    <div class="plan"><input type="radio" name="bundle" id="b500" value="500MB"><label for="b500"><strong>500MB</strong><small>₦250</small></label></div>
    <div class="plan"><input type="radio" name="bundle" id="b1" value="1GB"><label for="b1"><strong>1GB</strong><small>₦350</small></label></div>
    <div class="plan"><input type="radio" name="bundle" id="b2" value="2GB"><label for="b2"><strong>2GB</strong><small>₦500</small></label></div>
    <div class="plan"><input type="radio" name="bundle" id="b10" value="10GB"><label for="b10"><strong>10GB</strong><small>₦3,000</small></label></div>
    <div class="plan"><input type="radio" name="bundle" id="b20" value="20GB"><label for="b20"><strong>20GB</strong><small>₦5,000</small></label></div>
   </div>
  </section>

  <button class="pay" type="submit" id="payButton">Buy Data</button>
 </form>

 <div class="note">🔒 Simulated demo transaction only. No real data bundle is purchased or delivered and no real payment is processed.</div>
</main>

<script>
const prices={"100MB":100,"200MB":200,"500MB":250,"1GB":350,"2GB":500,"10GB":3000,"20GB":5000};
const button=document.getElementById("payButton");
document.querySelectorAll('input[name="bundle"]').forEach(input=>{
 input.addEventListener("change",()=>{
  button.textContent="Pay ₦"+prices[input.value].toLocaleString("en-NG");
 });
});
</script>
</body>
</html>
''', encoding="utf-8")

app = Path("app.py")
s = app.read_text()

if 'def data_page():' not in s:
    code = r'''

def ensure_data_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_data_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            network TEXT NOT NULL,
            phone TEXT NOT NULL,
            bundle TEXT NOT NULL,
            amount REAL NOT NULL,
            reference TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'SUCCESS',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    con.commit()


@app.route("/data")
@login_required
def data_page():
    con = db()
    ensure_data_table(con)
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    balance = float(user["balance"] or 0) if user else 0
    con.close()
    return render_template("data.html", balance=balance)


@app.route("/data/buy", methods=["POST"])
@login_required
def data_buy():
    user_id = session["user_id"]

    if not demo_activated(user_id):
        flash("Please activate your demo account first.")
        return redirect("/deposit")

    network = request.form.get("network", "").strip()
    phone = request.form.get("phone", "").strip()
    bundle = request.form.get("bundle", "").strip()

    prices = {
        "100MB": 100,
        "200MB": 200,
        "500MB": 250,
        "1GB": 350,
        "2GB": 500,
        "10GB": 3000,
        "20GB": 5000
    }

    if network not in ["MTN", "Airtel", "Glo", "9mobile"]:
        flash("Please select a valid network.")
        return redirect("/data")

    if len(phone) != 11 or not phone.isdigit() or not phone.startswith(("070", "080", "081", "090", "091")):
        flash("Enter a valid 11-digit Nigerian phone number.")
        return redirect("/data")

    if bundle not in prices:
        flash("Please select a valid data bundle.")
        return redirect("/data")

    amount = prices[bundle]
    reference = "DAT-" + secrets.token_hex(6).upper()
    con = db()

    try:
        ensure_data_table(con)
        con.execute("BEGIN IMMEDIATE")

        updated = con.execute("""
            UPDATE demo_users SET balance=balance-?
            WHERE id=? AND balance>=?
        """, (amount, user_id, amount))

        if updated.rowcount != 1:
            con.rollback()
            flash("Insufficient demo balance.")
            return redirect("/data")

        con.execute("""
            INSERT INTO demo_data_transactions
            (user_id, network, phone, bundle, amount, reference, status)
            VALUES (?, ?, ?, ?, ?, ?, 'SUCCESS')
        """, (user_id, network, phone, bundle, amount, reference))

        con.commit()
        return redirect("/data/receipt/" + reference)

    except Exception:
        con.rollback()
        app.logger.exception("Demo data transaction failed")
        flash("Data demo transaction failed. Please try again.")
        return redirect("/data")
    finally:
        con.close()


@app.route("/data/receipt/<reference>")
@login_required
def data_receipt(reference):
    con = db()
    ensure_data_table(con)
    transaction = con.execute("""
        SELECT * FROM demo_data_transactions
        WHERE reference=? AND user_id=?
    """, (reference, session["user_id"])).fetchone()
    con.close()

    if not transaction:
        return redirect("/history")

    return render_template("data_receipt.html", transaction=transaction)

'''
    marker = '@app.route("/history")'
    if marker not in s:
        raise SystemExit("History route not found. app.py was not changed.")
    s = s.replace(marker, code + "\n" + marker, 1)
    app.write_text(s)

# Create a matching transaction receipt page
Path("templates/data_receipt.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPay Pro | Data Receipt</title>
<style>
*{box-sizing:border-box;font-family:Arial,sans-serif}
body{margin:0;background:#f1f8f3;color:#183b2b;padding:25px 15px}
.receipt{max-width:430px;margin:25px auto;background:white;border-radius:20px;padding:25px;box-shadow:0 8px 28px #00552a12}
.success{text-align:center;color:#009b58;font-size:48px}
h2{text-align:center;margin:10px 0}
.sub{text-align:center;color:#82958a;font-size:13px;margin-bottom:25px}
.row{display:flex;justify-content:space-between;gap:10px;padding:15px 0;border-bottom:1px solid #edf2ee;font-size:14px}
.row span:first-child{color:#82958a}
.row strong{text-align:right;overflow-wrap:anywhere}
.amount{text-align:center;font-size:30px;font-weight:800;color:#009b58;padding:22px}
.note{text-align:center;color:#82958a;font-size:11px;line-height:1.6;margin-top:20px}
.actions{display:flex;gap:10px;margin-top:20px}
.actions a,.actions button{flex:1;text-align:center;padding:14px;border:0;border-radius:11px;background:#009b58;color:white;text-decoration:none;font-weight:bold}
</style>
</head>
<body>
<div class="receipt">
 <div class="success">✓</div>
 <h2>Data Demo Successful</h2>
 <div class="sub">Your simulated data transaction receipt</div>
 <div class="amount">₦{{ "{:,.2f}".format(transaction.amount|float) }}</div>
 <div class="row"><span>Network</span><strong>{{ transaction.network }}</strong></div>
 <div class="row"><span>Phone Number</span><strong>{{ transaction.phone }}</strong></div>
 <div class="row"><span>Data Bundle</span><strong>{{ transaction.bundle }}</strong></div>
 <div class="row"><span>Reference</span><strong>{{ transaction.reference }}</strong></div>
 <div class="row"><span>Status</span><strong>{{ transaction.status }}</strong></div>
 <div class="row"><span>Date</span><strong>{{ transaction.created_at }}</strong></div>
 <div class="note">This is a simulated transaction. No real data was purchased or delivered.</div>
 <div class="actions">
  <a href="/dashboard">Home</a>
  <button onclick="window.print()">Print</button>
 </div>
</div>
</body>
</html>
''', encoding="utf-8")

# Connect only the Data dashboard tile
dashboard = Path("templates/dashboard.html")
d = dashboard.read_text()
old = '''    <div class="service">
        <div>📶</div><span>Data</span>
    </div>'''
new = '''    <a href="/data" class="service" style="text-decoration:none;color:inherit">
        <div>📶</div><span>Data</span>
    </a>'''

if 'href="/data"' not in d:
    if old not in d:
        raise SystemExit("Data tile not found. Backend installed; dashboard unchanged.")
    dashboard.write_text(d.replace(old, new, 1))

print("Data page, bundles, demo payment and receipt installed.")
