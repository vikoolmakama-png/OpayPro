from pathlib import Path
import shutil

app_path = Path("app.py")
dash_path = Path("templates/dashboard.html")
template_path = Path("templates/cards.html")

app = app_path.read_text()
dashboard = dash_path.read_text()

# Connect Cards navigation
old_nav = '''    <a href="#services">
        <span>💳</span>Cards
    </a>'''

new_nav = '''    <a href="/cards">
        <span>💳</span>Cards
    </a>'''

if new_nav not in dashboard:
    if old_nav not in dashboard:
        raise SystemExit("ERROR: Could not locate the Cards navigation.")
    dashboard = dashboard.replace(old_nav, new_nav, 1)

# Add Cards route
if 'def cards_page():' not in app:
    route = '''

@app.route("/cards")
@login_required
def cards_page():
    con = db()
    user = con.execute(
        "SELECT fullname FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    con.close()
    cardholder = user["fullname"] if user else "OPay Pro User"
    return render_template("cards.html", cardholder=cardholder)

'''
    marker = '@app.route("/history")'
    if marker not in app:
        raise SystemExit("ERROR: Could not find history route in app.py.")
    app = app.replace(marker, route + marker, 1)

# Back up existing files
shutil.copy2(app_path, "app.py.before_cards_page")
shutil.copy2(dash_path, "templates/dashboard.html.before_cards_page")

# Create Cards page
template = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My Cards - OPay Pro Demo</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f3f7f5;font-family:Arial,sans-serif;color:#18352c}
.header{background:#087b48;color:white;padding:22px 18px;border-radius:0 0 22px 22px}
.header a{color:white;text-decoration:none;font-size:14px}
.header h2{margin:20px 0 5px}
.container{padding:20px 16px;max-width:500px;margin:auto}
.card{background:linear-gradient(135deg,#087b48,#00a86b,#064c39);color:white;border-radius:20px;padding:24px 22px;min-height:205px;box-shadow:0 12px 28px #087b4833}
.brand{font-size:23px;font-weight:bold}
.card-number{font-size:21px;letter-spacing:2px;margin:30px 0 22px}
.card-bottom{display:flex;justify-content:space-between;gap:10px;font-size:12px}
.card-bottom strong{display:block;font-size:14px;margin-top:6px}
.label{font-size:12px;opacity:.8}
.section{background:white;border-radius:16px;padding:18px;margin-top:18px;box-shadow:0 4px 16px #173b2810}
.section h3{margin:0 0 16px}
button{border:0;border-radius:11px;padding:13px 15px;font-weight:bold;cursor:pointer}
.primary{background:#07834c;color:white;width:100%;margin-top:12px}
.secondary{background:#e9f5ee;color:#087b48;width:100%;margin-top:10px}
.row{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:13px 0;border-bottom:1px solid #edf1ee}
.row:last-child{border:0}
.muted{font-size:13px;color:#728078;line-height:1.5}
.notice{background:#fff7df;color:#795b12;padding:12px;border-radius:10px;font-size:12px;line-height:1.5;margin-top:15px}
</style>
</head>
<body>
<header class="header">
<a href="/dashboard">← Back to Home</a>
<h2>My Cards</h2>
<div>Manage your demo card</div>
</header>

<main class="container">
<div class="card">
<div class="brand">OPay</div>
<div class="card-number">•••• &nbsp;•••• &nbsp;•••• &nbsp;8912</div>
<div class="card-bottom">
<div><span class="label">CARD HOLDER</span><strong>{{ cardholder|upper }}</strong></div>
<div><span class="label">EXPIRES</span><strong>08/29</strong></div>
<div><span class="label">CVV</span><strong id="cvv">•••</strong></div>
</div>
</div>

<section class="section">
<h3>Card Management</h3>
<div class="row"><span>Card Status</span><strong id="status">Active</strong></div>
<button class="secondary" onclick="showDetails()">Show Details</button>
<button class="secondary" onclick="freezeCard()" id="freezeButton">Freeze Card</button>
</section>

<section class="section">
<h3>Request Physical Verve Card</h3>
<p class="muted">Get a physical card delivered to your doorstep within 3–5 days.</p>
<button class="primary" onclick="orderCard()">Order</button>
</section>

<div class="notice">
Demo card only. This is not a real bank card. The displayed details are fictional; no real card can be used for payments or withdrawals. Physical card ordering is not connected to a delivery service.
</div>
</main>

<script>
let frozen = false;
function showDetails(){
 alert("Demo card details only. Full card number and real CVV are not available.");
}
function freezeCard(){
 frozen = !frozen;
 document.getElementById("status").textContent = frozen ? "Frozen" : "Active";
 document.getElementById("freezeButton").textContent = frozen ? "Unfreeze Card" : "Freeze Card";
}
function orderCard(){
 alert("Physical card ordering is a demo feature and no card will be delivered.");
}
</script>
</body>
</html>'''

template_path.write_text(template)
dash_path.write_text(dashboard)
app_path.write_text(app)

print("SUCCESS: Cards page created.")
print("SUCCESS: Cards navigation connected.")
print("SUCCESS: Registered account name will appear on the card.")
print("SUCCESS: Demo card management is ready.")
