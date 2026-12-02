from pathlib import Path

app_path = Path("app.py")
bank_path = Path("templates/transfer_bank.html")
success_path = Path("templates/transfer_success.html")

app = app_path.read_text()
bank = bank_path.read_text()

# Backup existing files
Path("backup").mkdir(exist_ok=True)
Path("backup/app.py.before_transfer").write_text(app)
Path("backup/transfer_bank.html.before_transfer").write_text(bank)

# Add transaction database table
if "CREATE TABLE IF NOT EXISTS demo_transactions" not in app:
    marker = "    con.commit()\n    con.close()"
    table = '''
    con.execute("""
    CREATE TABLE IF NOT EXISTS demo_transactions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        recipient_name TEXT NOT NULL,
        account_number TEXT NOT NULL,
        bank_name TEXT NOT NULL,
        amount REAL NOT NULL,
        remark TEXT,
        reference TEXT UNIQUE NOT NULL,
        status TEXT DEFAULT 'SUCCESS',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

'''
    assert marker in app, "Could not find database initialization point"
    app = app.replace(marker, table + marker, 1)

# Save verified recipient in the server session
marker = '''        return {
            "account_name": name,
            "account_number": details.get("accountNumber", account),
            "bank_name": details.get("bankName", "")
        }'''

replacement = '''        session["transfer_recipient"] = {
            "account_name": name,
            "account_number": details.get("accountNumber", account),
            "bank_name": details.get("bankName", ""),
            "bank_code": bank_code
        }

        return {
            "account_name": name,
            "account_number": details.get("accountNumber", account),
            "bank_name": details.get("bankName", "")
        }'''

if 'session["transfer_recipient"]' not in app:
    assert marker in app, "Could not find account verification response"
    app = app.replace(marker, replacement, 1)

# Add transfer routes
if '@app.route("/transfer/bank/amount"' not in app:
    marker = '@app.route("/logout")'
    routes = '''
@app.route("/transfer/bank/amount", methods=["GET", "POST"])
@login_required
def transfer_amount():
    recipient = session.get("transfer_recipient")

    if not recipient:
        flash("Please verify the recipient account first.")
        return redirect("/transfer/bank")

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
        try:
            amount = round(float(request.form.get("amount", "0")), 2)
        except (ValueError, TypeError):
            amount = 0

        remark = request.form.get("remark", "").strip()[:120]

        if not 100 <= amount <= 5000000:
            flash("Enter an amount between ₦100 and ₦5,000,000.")
        elif amount > balance:
            flash("Insufficient demo wallet balance.")
        else:
            reference = "DEMO-" + secrets.token_hex(8).upper()

            try:
                con.execute("BEGIN IMMEDIATE")

                result = con.execute(
                    """UPDATE demo_users
                       SET balance = balance - ?
                       WHERE id = ? AND balance >= ?""",
                    (amount, session["user_id"], amount)
                )

                if result.rowcount != 1:
                    raise ValueError("Insufficient demo balance.")

                con.execute("""
                    INSERT INTO demo_transactions
                    (user_id, recipient_name, account_number,
                     bank_name, amount, remark, reference)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session["user_id"],
                    recipient["account_name"],
                    recipient["account_number"],
                    recipient["bank_name"],
                    amount,
                    remark,
                    reference
                ))

                con.commit()
                session.pop("transfer_recipient", None)
                con.close()
                return redirect("/transfer/success/" + reference)

            except Exception:
                con.rollback()
                app.logger.exception("Demo transfer error")
                flash("Demo transfer failed. Please try again.")

        user = con.execute(
            "SELECT balance FROM demo_users WHERE id=?",
            (session["user_id"],)
        ).fetchone()
        balance = float(user["balance"] or 0)

    con.close()

    return render_template(
        "transfer_amount.html",
        recipient=recipient,
        balance=balance
    )


@app.route("/transfer/success/<reference>")
@login_required
def transfer_success(reference):
    con = db()
    transaction = con.execute("""
        SELECT * FROM demo_transactions
        WHERE reference=? AND user_id=?
    """, (reference, session["user_id"])).fetchone()
    con.close()

    if not transaction:
        return redirect("/dashboard")

    return render_template(
        "transfer_success.html",
        transaction=transaction
    )


'''
    assert marker in app, "Could not find logout route"
    app = app.replace(marker, routes + marker, 1)

# Connect Next button to the amount page
old_button = '<a id="next" class="next" href="/transfer/bank/amount">Next</a>'
new_button = '<button id="next" class="next" type="button" disabled>Next</button>'

if old_button in bank:
    bank = bank.replace(old_button, new_button, 1)

if "window.location.href='/transfer/bank/amount'" not in bank:
    marker = "account.addEventListener('input',scheduleVerify);"
    click_code = """
next.addEventListener('click',()=>{
    if(!lastKey) return;
    window.location.href='/transfer/bank/amount';
});
"""
    assert marker in bank, "Could not find bank page JavaScript"
    bank = bank.replace(marker, click_code + marker, 1)

app_path.write_text(app)
bank_path.write_text(bank)

success_path.write_text("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo Transfer Successful</title>
<style>
body{margin:0;background:#f5f6f8;font-family:Arial,sans-serif;color:#25282c}
main{max-width:500px;margin:50px auto;padding:20px}
.card{background:white;border-radius:20px;padding:30px;text-align:center}
.tick{font-size:55px;color:#08ad7c}
h2{color:#08ad7c}
p{line-height:1.7;color:#666;overflow-wrap:anywhere}
a{display:block;background:#08ad7c;color:white;padding:16px;border-radius:30px;text-decoration:none;margin-top:25px}
</style>
</head>
<body>
<main><div class="card">
<div class="tick">✓</div>
<h2>Demo Transfer Successful</h2>
<p>Recipient: {{ transaction.recipient_name }}</p>
<p>Account: {{ transaction.account_number }}</p>
<p>Bank: {{ transaction.bank_name }}</p>
<p>Amount: ₦{{ '{:,.2f}'.format(transaction.amount) }}</p>
<p>Reference: {{ transaction.reference }}</p>
<p>This is a simulated transaction. No real money was sent.</p>
<a href="/dashboard">Back to Dashboard</a>
</div></main>
</body>
</html>
""")

print("Transfer connection installed successfully.")
