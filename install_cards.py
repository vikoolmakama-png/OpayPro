from pathlib import Path
import shutil
import re

app = Path("app.py")
dashboard = Path("templates/dashboard.html")

if not app.exists() or not dashboard.exists():
    raise SystemExit("ERROR: OPay Pro files not found.")

code = app.read_text()
html = dashboard.read_text()

# Add Cards page route
if "def cards_page():" not in code:
    route = '''

@app.route("/cards")
@login_required
def cards_page():
    return render_template("cards.html")

'''
    marker = '@app.route("/history")'
    if marker not in code:
        raise SystemExit("ERROR: History route not found. No changes made.")
    code = code.replace(marker, route + marker, 1)

# Find the existing Cards bottom navigation link.
if 'href="/cards"' not in html:
    matches = list(re.finditer(
        r'<a\\b[^>]*>.*?</a>',
        html,
        re.I | re.S
    ))

    card_match = None
    for match in matches:
        if re.search(r'\bCards\b', match.group(0), re.I):
            card_match = match
            break

    if card_match is None:
        raise SystemExit(
            "ERROR: Could not find Cards in the bottom navigation. "
            "No dashboard changes made."
        )

    old_link = card_match.group(0)
    new_link = re.sub(
        r'href=(["\'])[^"\']*\1',
        'href="/cards"',
        old_link,
        count=1,
        flags=re.I
    )

    if new_link == old_link:
        raise SystemExit("ERROR: Cards navigation link has no href attribute.")

    html = html[:card_match.start()] + new_link + html[card_match.end():]

shutil.copy2(app, "app.py.before_cards")
shutil.copy2(dashboard, "templates/dashboard.html.before_cards")

app.write_text(code)
dashboard.write_text(html)

Path("templates/cards.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPay Card Management</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f7f5;font-family:Arial,sans-serif;color:#18352a}
.header{background:linear-gradient(135deg,#007e50,#00b978);padding:24px 20px 35px;color:white;border-radius:0 0 25px 25px}
.back{color:white;text-decoration:none}
.header h2{margin:22px 0 5px;font-size:25px}
.header p{margin:0;opacity:.9}
.container{padding:20px 16px}
.bank-card{position:relative;overflow:hidden;background:linear-gradient(135deg,#063d32,#087d59,#00a875);color:white;border-radius:20px;padding:23px;min-height:205px;box-shadow:0 12px 28px #006b4330}
.bank-card:after{content:"";position:absolute;width:190px;height:190px;border:1px solid #ffffff22;border-radius:50%;right:-60px;top:45px}
.card-top{display:flex;justify-content:space-between;align-items:center;font-size:21px;font-weight:bold}
.chip{font-size:27px;margin-top:25px}
.card-number{font-size:20px;letter-spacing:2px;margin:12px 0 20px}
.card-bottom{display:flex;justify-content:space-between;gap:10px;font-size:12px;text-transform:uppercase}
.card-bottom strong{display:block;font-size:13px;margin-top:6px}
.demo-tag{font-size:10px;background:#ffffff25;padding:6px 9px;border-radius:20px}
.section-title{font-size:17px;font-weight:bold;margin:24px 0 13px}
.panel{background:white;border-radius:16px;padding:18px;margin-bottom:14px;box-shadow:0 4px 15px #00000008}
.details{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.label{font-size:12px;color:#77867e}
.value{font-weight:bold;margin-top:6px}
.action{display:flex;align-items:center;justify-content:space-between;padding:14px 0;border-bottom:1px solid #edf1ee}
.action:last-child{border:0}
.action button{border:0;border-radius:9px;padding:9px 13px;background:#e7f8ef;color:#00834f;font-weight:bold}
.freeze button{background:#fff0ed;color:#c33b2e}
.order-panel{background:linear-gradient(135deg,#e4f8ee,#f5fffa)}
.order-panel h3{margin:0 0 8px}
.order-panel p{font-size:13px;color:#66776d;line-height:1.5}
.order{width:100%;border:0;background:#009b60;color:white;padding:15px;border-radius:11px;font-size:15px;font-weight:bold;margin-top:8px}
.note{text-align:center;color:#77867e;font-size:11px;line-height:1.5;padding:10px}
</style>
</head>
<body>
<header class="header">
<a href="/dashboard" class="back">← Back to Dashboard</a>
<h2>Card Management</h2>
<p>Manage your OPay Pro demo card.</p>
</header>

<main class="container">
<div class="bank-card">
<div class="card-top">
<span>OPay</span>
<span class="demo-tag">DEMO CARD</span>
</div>
<div class="chip">▦</div>
<div class="card-number" id="cardNumber">•••• •••• •••• 8912</div>
<div class="card-bottom">
<div>Card Holder<strong>VIKOOL MAKAMA</strong></div>
<div>Expires<strong>08/29</strong></div>
</div>
</div>

<div class="section-title">Card Details</div>
<div class="panel">
<div class="details">
<div><div class="label">Card Number</div><div class="value">•••• •••• •••• 8912</div></div>
<div><div class="label">CVV</div><div class="value" id="cvv">•••</div></div>
<div><div class="label">Expiry Date</div><div class="value">08/29</div></div>
<div><div class="label">Card Type</div><div class="value">OPay Demo</div></div>
</div>
<div class="action">
<strong>Show Details</strong>
<button onclick="showDetails()">Show Details</button>
</div>
</div>

<div class="section-title">Card Management</div>
<div class="panel">
<div class="action freeze">
<strong id="freezeText">Freeze Card</strong>
<button id="freezeButton" onclick="toggleFreeze()">Freeze</button>
</div>
</div>

<div class="section-title">Physical Card</div>
<div class="panel order-panel">
<h3>💳 Request Physical Verve Card</h3>
<p>Delivered to your doorstep within 3–5 days.</p>
<button class="order" onclick="orderCard()">Order</button>
</div>

<div class="note">
OPay Pro demonstration only. This is not a real bank card. No real card number, CVV or payment functionality is provided. Physical card ordering is not connected.
</div>
</main>

<script>
let frozen = false;
let revealed = false;

function showDetails(){
    revealed = !revealed;
    document.getElementById("cardNumber").textContent =
        revealed ? "•••• •••• •••• 8912" : "•••• •••• •••• 8912";
    document.getElementById("cvv").textContent = "•••";
    alert("Demo card details remain masked. No real card credentials are available.");
}

function toggleFreeze(){
    frozen = !frozen;
    document.getElementById("freezeText").textContent =
        frozen ? "Card Frozen" : "Freeze Card";
    document.getElementById("freezeButton").textContent =
        frozen ? "Unfreeze" : "Freeze";
    alert(frozen ? "Demo card frozen." : "Demo card unfrozen.");
}

function orderCard(){
    alert("Physical Verve card ordering is not connected in this demo.");
}
</script>
</body>
</html>''')

print("SUCCESS: Cards page created.")
print("SUCCESS: Dashboard Cards button connected to /cards.")
