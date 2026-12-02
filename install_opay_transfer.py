from pathlib import Path
import re
import shutil

app = Path("app.py")
dashboard = Path("templates/dashboard.html")
receipt = Path("templates/transfer_success.html")

code = app.read_text()
html = dashboard.read_text()
receipt_html = receipt.read_text()

# Back up existing files
shutil.copy2(app, "app.py.before_opay_transfer")
shutil.copy2(dashboard, "templates/dashboard.html.before_opay_transfer")
shutil.copy2(receipt, "templates/transfer_success.html.before_opay_transfer")

# Connect the To OPay dashboard button
pattern = r'<div class="action">\s*<div class="action-icon">👤</div>\s*<span>To OPay</span>\s*</div>'
replacement = '''<a href="/transfer/opay" class="action" style="text-decoration:none;color:inherit">
        <div class="action-icon">👤</div>
        <span>To OPay</span>
    </a>'''

html, count = re.subn(pattern, replacement, html, count=1)
if count != 1:
    raise SystemExit("Could not find the exact To OPay dashboard button. No dashboard change made.")

# Add OPay transfer backend routes once
if 'def transfer_opay():' not in code:
    marker = '@app.route("/transfer/success/<reference>")'
    if marker not in code:
        raise SystemExit("Could not find the existing transfer receipt route.")

    routes = r'''
@app.route("/transfer/opay", methods=["GET", "POST"])
@login_required
def transfer_opay():
    if not demo_activated(session["user_id"]):
        flash("Activate your demo wallet with an approved demo deposit first.")
        return redirect("/deposit")

    con = db()
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()

    if not user:
        con.close()
        session.clear()
        return redirect("/login")

    balance = float(user["balance"] or 0)

    if request.method == "POST":
        account = request.form.get("account_number", "").strip()
        recipient_name = request.form.get("recipient_name", "").strip()[:100]
        remark = request.form.get("remark", "").strip()[:120]

        try:
            amount = round(float(request.form.get("amount", "0")), 2)
        except (ValueError, TypeError):
            amount = 0

        if not account.isdigit() or len(account) != 10:
            flash("Enter a valid 10-digit OPay account number.")
        elif not recipient_name:
            flash("Enter the recipient's account name.")
        elif not 100 <= amount <= 5000000:
            flash("Enter an amount between ₦100 and ₦5,000,000.")
        else:
            reference = "OPAY-" + secrets.token_hex(8).upper()
            try:
                con.execute("BEGIN IMMEDIATE")

                result = con.execute(
                    """UPDATE demo_users
                       SET balance = balance - ?
                       WHERE id = ? AND balance >= ?""",
                    (amount, session["user_id"], amount)
                )

                if result.rowcount != 1:
                    raise ValueError("Insufficient demo wallet balance.")

                con.execute("""
                    INSERT INTO demo_transactions
                    (user_id, recipient_name, account_number,
                     bank_name, amount, remark, reference)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session["user_id"],
                    recipient_name,
                    account,
                    "OPay",
                    amount,
                    remark,
                    reference
                ))

                con.commit()
                con.close()
                return redirect("/transfer/success/" + reference)

            except Exception:
                con.rollback()
                app.logger.exception("OPay demo transfer error")
                flash("OPay demo transfer failed. Please try again.")

        user = con.execute(
            "SELECT balance FROM demo_users WHERE id=?",
            (session["user_id"],)
        ).fetchone()
        balance = float(user["balance"] or 0)

    con.close()
    return render_template("opay_transfer.html", balance=balance)


'''
    code = code.replace(marker, routes + marker, 1)

# Make the shared receipt identify OPay transfers correctly
receipt_html = receipt_html.replace(
    "{{ transaction.bank_name or 'Bank not supplied' }} | {{ transaction.account_number }}",
    "{{ 'OPay Account' if transaction.bank_name == 'OPay' else (transaction.bank_name or 'Bank not supplied') }} | {{ transaction.account_number }}"
)
receipt_html = receipt_html.replace(
    "Demo Bank Transfer",
    "{{ 'OPay Wallet Transfer' if transaction.bank_name == 'OPay' else 'Demo Bank Transfer' }}"
)

app.write_text(code)
dashboard.write_text(html)
receipt.write_text(receipt_html)

page = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Transfer to OPay · OPay Pro Demo</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f6f6f8;color:#25282c;font-family:Arial,sans-serif}
.top{height:76px;background:#fff;display:flex;align-items:center;gap:18px;padding:0 22px;font-size:19px}
.top a{color:#333;text-decoration:none;font-size:27px}
.top span{flex:1}
.top small a{font-size:15px;color:#08a77a}
.wrap{max-width:650px;margin:auto;padding:20px}
.demo{background:#e8f8f1;color:#087d59;padding:16px 19px;border-radius:15px;margin:4px 0 20px;font-size:13px;font-weight:bold}
.card{background:#fff;border-radius:22px;padding:25px;margin-bottom:18px;box-shadow:0 2px 12px #00000005}
.card h2{font-size:20px;margin:3px 0 20px}
.field{width:100%;border:0;border-bottom:1px solid #e5e5e8;padding:19px 0;font-size:16px;outline:none;background:transparent;color:#25282c}
.field:focus{border-color:#08ad7c}
.field::placeholder{color:#aaa}
.amountline{display:flex;align-items:center;gap:8px;border-bottom:1px solid #e5e5e8;padding-bottom:14px}
.currency{font-size:28px}
.amount{width:100%;border:0;outline:0;font-size:30px;background:transparent}
.quick{display:flex;gap:8px;flex-wrap:wrap;margin-top:20px}
.quick button{border:0;background:#eef8f4;color:#07865e;padding:11px 13px;border-radius:12px}
.balance{font-size:13px;color:#777;margin-top:17px}
.flash{background:#fff0f0;color:#a52b2b;padding:13px;border-radius:10px;margin-bottom:15px}
.confirm{width:100%;border:0;border-radius:50px;padding:18px;background:#08ad7c;color:#fff;font-size:17px;font-weight:bold;margin-top:20px}
.note{text-align:center;color:#888;font-size:11px;line-height:1.6;padding:10px 12px 25px}
@media(max-width:390px){.wrap{padding:14px}.card{padding:21px}}
</style>
</head>
<body>
<header class="top">
<a href="/dashboard">‹</a>
<span>Transfer to OPay</span>
<small><a href="/history">History</a></small>
</header>
<main class="wrap">
<div class="demo">✦ &nbsp; OPay WALLET TRANSFER · DEMO ONLY</div>
{% for msg in get_flashed_messages() %}
<div class="flash">{{ msg }}</div>
{% endfor %}
<form method="POST" onsubmit="return confirmPayment()">
<section class="card">
<h2>Recipient Details</h2>
<input class="field" name="account_number" maxlength="10"
inputmode="numeric" pattern="[0-9]{10}" placeholder="Enter 10-digit OPay account number" required>
<input class="field" name="recipient_name" maxlength="100"
placeholder="Recipient account name" required>
</section>
<section class="card">
<h2>Transfer Amount</h2>
<div class="amountline">
<span class="currency">₦</span>
<input class="amount" id="amount" name="amount" type="number"
min="100" max="5000000" step="0.01" placeholder="100.00" required>
</div>
<div class="quick">
<button type="button" onclick="setAmount(500)">₦500</button>
<button type="button" onclick="setAmount(1000)">₦1,000</button>
<button type="button" onclick="setAmount(2000)">₦2,000</button>
<button type="button" onclick="setAmount(5000)">₦5,000</button>
<button type="button" onclick="setAmount(10000)">₦10,000</button>
</div>
<div class="balance">Available demo balance: ₦{{ '{:,.2f}'.format(balance) }}</div>
</section>
<section class="card">
<h2>Payment Remark</h2>
<input class="field" name="remark" maxlength="120" placeholder="What's this payment for? (Optional)">
<button class="confirm" type="submit">Confirm OPay Payment</button>
</section>
</form>
<p class="note">This is a fictional OPay Pro demonstration. Recipient details are entered manually and are not verified against OPay. Confirming records a simulated transfer and deducts demo funds only. No real OPay wallet is credited and no real money is sent.</p>
</main>
<script>
function setAmount(n){document.getElementById('amount').value=n;}
function confirmPayment(){
 const a=Number(document.getElementById('amount').value);
 if(!Number.isFinite(a)||a<100||a>5000000){
  alert('Enter an amount between ₦100 and ₦5,000,000.');
  return false;
 }
 return confirm('DEMO PAYMENT ONLY: No real money will be sent. Continue?');
}
</script>
</body>
</html>'''

Path("templates/opay_transfer.html").write_text(page)
print("OPay transfer page and dashboard button installed.")
