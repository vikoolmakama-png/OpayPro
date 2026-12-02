from pathlib import Path
import re

# Create betting wallet page
Path("templates/betting.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OPay Pro | Betting Wallet</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;font-family:Arial,sans-serif}
body{background:#f1f8f3;color:#173c2b}
.header{background:linear-gradient(135deg,#008f50,#00c878);padding:25px 20px 65px;color:white;border-radius:0 0 28px 28px}
.top{display:flex;align-items:center;gap:14px}
.back{color:white;text-decoration:none;font-size:28px}
.brand{font-size:23px;font-weight:800}
.subtitle{font-size:13px;margin-top:8px;opacity:.9}
.container{max-width:500px;margin:-38px auto 30px;padding:0 16px}
.card{background:white;padding:23px 19px;border-radius:20px;box-shadow:0 7px 24px #00552a12}
.heading{font-size:20px;font-weight:800;margin-bottom:7px}
.description{font-size:13px;color:#84958a;margin-bottom:24px}
.label{font-size:14px;font-weight:700;margin:20px 0 11px;display:block}
select,input{width:100%;padding:16px;border:1.5px solid #e1ebe4;border-radius:12px;background:#fbfdfb;font-size:15px;outline:none;color:#183b2b}
select:focus,input:focus{border-color:#00a85f}
.amount-box{display:flex;align-items:center;border:1.5px solid #e1ebe4;border-radius:12px;padding:0 15px;background:#fbfdfb}
.currency{font-size:20px;font-weight:800;color:#009b58}
.amount-box input{border:0;background:transparent;font-size:24px;font-weight:800;padding:15px 8px}
.pay{width:100%;border:0;border-radius:14px;padding:18px;margin-top:26px;background:linear-gradient(135deg,#009b58,#00c878);color:white;font-size:17px;font-weight:800;box-shadow:0 8px 20px #00a85f35}
.note{text-align:center;color:#829389;font-size:11px;line-height:1.6;margin:18px 8px}
</style>
</head>
<body>
<header class="header">
 <div class="top"><a class="back" href="/dashboard">‹</a><div class="brand">OPay Pro</div></div>
 <div class="subtitle">Fast and convenient wallet funding</div>
</header>
<main class="container">
 <form class="card" method="POST" action="/betting/fund">
  <div class="heading">Fund your betting wallet</div>
  <div class="description">Choose your bookmaker and enter your account details.</div>

  <label class="label" for="bookmaker">Select Bookmaker</label>
  <select name="bookmaker" id="bookmaker" required>
   <option value="">Select Bookmaker</option>
   <option value="SportyBet">SportyBet</option>
   <option value="Bet9ja">Bet9ja</option>
   <option value="1xBet">1xBet</option>
   <option value="BetKing">BetKing</option>
   <option value="MSport">MSport</option>
  </select>

  <label class="label" for="account_id">User ID / Account ID</label>
  <input type="text" name="account_id" id="account_id" placeholder="Enter betting user ID" maxlength="60" required>

  <label class="label" for="amount">Amount (₦)</label>
  <div class="amount-box">
   <span class="currency">₦</span>
   <input type="number" name="amount" id="amount" value="1000" min="100" max="1000000" step="1" required>
  </div>

  <button class="pay" type="submit" id="payButton">Pay ₦1,000</button>
 </form>
 <div class="note">Secure demo transaction. This feature simulates betting wallet funding only. No bookmaker account is credited and no real payment is processed.</div>
</main>
<script>
const amountInput=document.getElementById('amount');
const payButton=document.getElementById('payButton');
amountInput.addEventListener('input',()=>{
 const value=Number(amountInput.value);
 payButton.textContent='Pay ₦'+(Number.isFinite(value)?value.toLocaleString('en-NG'):'0');
});
</script>
</body>
</html>
''', encoding="utf-8")

app = Path("app.py")
s = app.read_text()

if 'def betting_page():' not in s:
    code = r'''

def ensure_betting_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_betting_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            bookmaker TEXT NOT NULL,
            account_id TEXT NOT NULL,
            amount REAL NOT NULL,
            reference TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'SUCCESS',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    con.commit()


@app.route("/betting")
@login_required
def betting_page():
    con = db()
    ensure_betting_table(con)
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    balance = float(user["balance"] or 0) if user else 0
    con.close()
    return render_template("betting.html", balance=balance)


@app.route("/betting/fund", methods=["POST"])
@login_required
def betting_fund():
    user_id = session["user_id"]

    if not demo_activated(user_id):
        flash("Please activate your demo account first.")
        return redirect("/deposit")

    bookmaker = request.form.get("bookmaker", "").strip()
    account_id = request.form.get("account_id", "").strip()

    try:
        amount = int(request.form.get("amount", "0"))
    except (ValueError, TypeError):
        amount = 0

    if bookmaker not in ["SportyBet", "Bet9ja", "1xBet", "BetKing", "MSport"]:
        flash("Please select a valid bookmaker.")
        return redirect("/betting")

    if not account_id or len(account_id) > 60:
        flash("Please enter a valid betting account ID.")
        return redirect("/betting")

    if amount < 100 or amount > 1000000:
        flash("Enter an amount between ₦100 and ₦1,000,000.")
        return redirect("/betting")

    reference = "BET-" + secrets.token_hex(6).upper()
    con = db()

    try:
        ensure_betting_table(con)
        con.execute("BEGIN IMMEDIATE")
        updated = con.execute("""
            UPDATE demo_users SET balance=balance-?
            WHERE id=? AND balance>=?
        """, (amount, user_id, amount))

        if updated.rowcount != 1:
            con.rollback()
            flash("Insufficient demo balance.")
            return redirect("/betting")

        con.execute("""
            INSERT INTO demo_betting_transactions
            (user_id, bookmaker, account_id, amount, reference, status)
            VALUES (?, ?, ?, ?, ?, 'SUCCESS')
        """, (user_id, bookmaker, account_id, amount, reference))

        con.commit()
        flash("Demo betting wallet transaction completed.")
        return redirect("/betting")

    except Exception:
        con.rollback()
        app.logger.exception("Demo betting transaction failed")
        flash("Transaction failed. Please try again.")
        return redirect("/betting")
    finally:
        con.close()

'''
    marker = '@app.route("/history")'
    if marker not in s:
        raise SystemExit("Could not find history route. app.py unchanged.")
    s = s.replace(marker, code + "\n" + marker, 1)
    app.write_text(s)

# Connect the existing Betting dashboard tile
dashboard = Path("templates/dashboard.html")
if dashboard.exists():
    d = dashboard.read_text()
    if 'href="/betting"' not in d:
        pattern = r'<div\b[^>]*class=["\'][^"\']*service[^"\']*["\'][^>]*>(?:(?!</div>).)*?Betting(?:(?!</div>).)*?</div>'
        match = re.search(pattern, d, flags=re.I | re.S)
        if match:
            tile = match.group(0)
            linked = '<a href="/betting" class="service" style="text-decoration:none;color:inherit">' + tile[tile.find(">")+1:-6] + '</a>'
            d = d[:match.start()] + linked + d[match.end():]
            dashboard.write_text(d)
            print("Betting dashboard button connected.")
        else:
            print("WARNING: Could not automatically find the Betting tile in dashboard.html.")
            print("Betting page and backend were installed; dashboard tile needs linking.")
    else:
        print("Betting dashboard button was already linked.")

print("Betting wallet page and demo backend installed.")
