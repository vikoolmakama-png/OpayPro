from pathlib import Path
import re

app_path = Path("app.py")
app = app_path.read_text()

# Replace the transfer success route and add transaction history.
pattern = r'@app\.route\("/transfer/success/<reference>"\).*?(?=@app\.route\("/logout"\))'

replacement = '''@app.route("/transfer/success/<reference>")
@login_required
def transfer_success(reference):
    con = db()
    transaction = con.execute("""
        SELECT t.*, u.fullname AS sender_name,
               u.phone AS sender_phone,
               u.account_number AS sender_account
        FROM demo_transactions t
        JOIN demo_users u ON u.id = t.user_id
        WHERE t.reference=? AND t.user_id=?
    """, (reference, session["user_id"])).fetchone()
    con.close()

    if not transaction:
        return redirect("/history")

    return render_template(
        "transfer_success.html",
        transaction=transaction
    )


@app.route("/history")
@login_required
def history():
    con = db()
    transactions = con.execute("""
        SELECT * FROM demo_transactions
        WHERE user_id=?
        ORDER BY created_at DESC, id DESC
    """, (session["user_id"],)).fetchall()
    con.close()

    return render_template(
        "history.html",
        transactions=transactions
    )


'''

if not re.search(pattern, app, flags=re.S):
    raise SystemExit("Could not locate transfer success route. No app changes made.")

app = re.sub(pattern, replacement, app, count=1, flags=re.S)
app_path.write_text(app)

# Receipt-style successful transfer page.
Path("templates/transfer_success.html").write_text(r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo Transaction Receipt</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f5f5f8;color:#303238;font-family:Arial,sans-serif}
.top{height:70px;background:white;display:flex;align-items:center;padding:0 22px;gap:18px;font-size:20px}
.top a{color:#555;text-decoration:none;font-size:27px}
main{max-width:650px;margin:25px auto;padding:0 18px 35px}
.receipt{background:#fff;border-radius:18px;padding:35px 30px 45px;position:relative;overflow:hidden;box-shadow:0 2px 12px #00000008}
.receipt:before{content:"OPAY PRO DEMO  •  OPAY PRO DEMO  •  OPAY PRO DEMO";position:absolute;top:48%;left:-10%;width:120%;text-align:center;font-size:27px;font-weight:bold;color:#08ad7c;opacity:.045;transform:rotate(-25deg);pointer-events:none;white-space:nowrap}
.brandrow{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:45px}
.brand{font-size:36px;font-weight:900;letter-spacing:-2px;color:#19104f}
.brand i{font-style:normal;color:#08ad7c}
.brand small{display:block;font-size:10px;letter-spacing:2px;color:#08ad7c}
.title{font-size:19px;text-align:right}
.amount{text-align:center;color:#08a77a;font-size:36px;font-weight:bold;margin:0 0 12px}
.status{text-align:center;font-size:25px;margin-bottom:10px}
.date{text-align:center;color:#999;font-size:14px;margin-bottom:24px}
.demo{text-align:center;color:#07865e;font-size:11px;font-weight:bold;letter-spacing:1px;margin:0 0 25px}
hr{border:0;border-top:1px solid #ddd;margin:18px 0}
.row{display:flex;justify-content:space-between;align-items:flex-start;gap:14px;margin:23px 0;font-size:15px}
.label{color:#888;flex:0 0 38%}
.value{text-align:right;font-weight:bold;overflow-wrap:anywhere;line-height:1.5}
.value small{display:block;font-weight:normal;color:#777;font-size:14px}
.footer{color:#888;font-size:13px;line-height:1.6;margin-top:45px}
.actions{display:flex;gap:12px;margin-top:20px}
.actions a,.actions button{flex:1;text-align:center;border:0;border-radius:30px;background:#08a77a;color:white;padding:16px;text-decoration:none;font-size:15px}
.actions .secondary{background:#fff;color:#08a77a;border:1px solid #08a77a}
@media(max-width:420px){.receipt{padding:27px 19px 35px}.brand{font-size:29px}.title{font-size:16px}.amount{font-size:31px}.row{font-size:13px}.label{flex-basis:35%}}
@media print{body{background:white}.top,.actions{display:none}main{margin:0;padding:0}.receipt{box-shadow:none}}
</style>
</head>
<body>
<header class="top"><a href="/history">‹</a><span>Transaction Receipt</span></header>
<main>
<section class="receipt">
<div class="brandrow">
<div class="brand"><i>O</i>Pay<small>PRO DEMO</small></div>
<div class="title">Transaction Receipt</div>
</div>

<div class="amount">₦{{ '{:,.2f}'.format(transaction.amount) }}</div>
<div class="status">Successful</div>
<div class="date">{{ transaction.created_at }}</div>
<div class="demo">SIMULATED DEMO TRANSACTION · NOT A BANK PAYMENT</div>
<hr>

<div class="row">
<div class="label">Recipient Details</div>
<div class="value">{{ transaction.recipient_name }}<small>{{ transaction.bank_name or 'Bank not supplied' }} | {{ transaction.account_number }}</small></div>
</div>

<div class="row">
<div class="label">Sender Details</div>
<div class="value">{{ transaction.sender_name }}<small>OPay Pro Demo | {{ transaction.sender_phone }}</small></div>
</div>

<div class="row">
<div class="label">Transaction Type</div>
<div class="value">Demo Bank Transfer</div>
</div>

<div class="row">
<div class="label">Transaction No.</div>
<div class="value">{{ transaction.reference }}</div>
</div>

<div class="row">
<div class="label">Session ID</div>
<div class="value">{{ transaction.id }}-{{ transaction.reference }}</div>
</div>

<hr>
<div class="footer">
Thank you for using OPay Pro Demo. This receipt confirms a simulated transaction recorded in this demonstration app. It is not an official OPay receipt, bank confirmation or proof of payment. No real money was sent.
</div>
</section>

<div class="actions">
<a href="/history">Transaction History</a>
<button onclick="window.print()">Share / Print Receipt</button>
</div>
</main>
</body>
</html>
''')

# Transaction history page.
Path("templates/history.html").write_text(r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Transaction History · OPay Pro Demo</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f5f6f8;color:#282b30;font-family:Arial,sans-serif}
header{height:72px;background:white;display:flex;align-items:center;padding:0 20px;gap:18px;font-size:20px}
header a{font-size:27px;color:#444;text-decoration:none}
main{max-width:650px;margin:auto;padding:22px 17px}
.tag{background:#eee8ff;color:#7954ca;border-radius:13px;padding:15px;margin-bottom:20px;font-size:13px}
.item{background:white;border-radius:15px;padding:18px;margin-bottom:13px;display:block;text-decoration:none;color:inherit;box-shadow:0 2px 10px #00000005}
.line{display:flex;justify-content:space-between;gap:12px}
.name{font-weight:bold;font-size:15px}
.amount{font-weight:bold;color:#08a77a}
.meta{color:#888;font-size:12px;margin-top:9px;line-height:1.6}
.status{color:#08a77a;font-size:12px;margin-top:10px}
.empty{text-align:center;background:white;border-radius:16px;padding:45px 20px;color:#888}
</style>
</head>
<body>
<header><a href="/dashboard">‹</a><span>Transaction History</span></header>
<main>
<div class="tag">DEMO TRANSACTIONS · SIMULATED FUNDS ONLY</div>
{% if transactions %}
  {% for t in transactions %}
  <a class="item" href="/transfer/success/{{ t.reference }}">
    <div class="line">
      <span class="name">{{ t.recipient_name }}</span>
      <span class="amount">₦{{ '{:,.2f}'.format(t.amount) }}</span>
    </div>
    <div class="meta">{{ t.bank_name or 'Bank not supplied' }} · {{ t.account_number }}<br>{{ t.created_at }}</div>
    <div class="status">✓ Successful · View receipt</div>
  </a>
  {% endfor %}
{% else %}
  <div class="empty">No transactions yet.</div>
{% endif %}
</main>
</body>
</html>
''')

print("Receipt page and transaction history installed.")
