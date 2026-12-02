from pathlib import Path
import shutil
import re

app = Path("app.py")
dashboard = Path("templates/dashboard.html")

if not app.exists() or not dashboard.exists():
    raise SystemExit("ERROR: OPay Pro project files not found.")

code = app.read_text()
html = dashboard.read_text()

if "def rewards_page():" not in code:
    route = '''

@app.route("/rewards")
@login_required
def rewards_page():
    from datetime import date, timedelta

    con = db()
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_reward_accounts (
            user_id INTEGER PRIMARY KEY,
            coins INTEGER NOT NULL DEFAULT 500,
            streak INTEGER NOT NULL DEFAULT 0,
            last_claim_date TEXT
        )
    """)
    con.execute("""
        INSERT OR IGNORE INTO demo_reward_accounts (user_id, coins, streak)
        VALUES (?, 500, 0)
    """, (session["user_id"],))
    account = con.execute("""
        SELECT * FROM demo_reward_accounts WHERE user_id=?
    """, (session["user_id"],)).fetchone()

    today = date.today()
    claimed_today = account["last_claim_date"] == today.isoformat()

    if account["last_claim_date"]:
        previous = date.fromisoformat(account["last_claim_date"])
        if not claimed_today and previous != today - timedelta(days=1):
            con.execute("""
                UPDATE demo_reward_accounts SET streak=0 WHERE user_id=?
            """, (session["user_id"],))
            account = con.execute("""
                SELECT * FROM demo_reward_accounts WHERE user_id=?
            """, (session["user_id"],)).fetchone()

    con.commit()
    con.close()

    return render_template(
        "rewards.html",
        coins=account["coins"],
        streak=account["streak"],
        claimed_today=claimed_today,
        next_day=min(account["streak"] + 1, 7)
    )


@app.route("/rewards/claim", methods=["POST"])
@login_required
def claim_reward():
    from datetime import date, timedelta

    con = db()
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_reward_accounts (
            user_id INTEGER PRIMARY KEY,
            coins INTEGER NOT NULL DEFAULT 500,
            streak INTEGER NOT NULL DEFAULT 0,
            last_claim_date TEXT
        )
    """)
    con.execute("""
        INSERT OR IGNORE INTO demo_reward_accounts (user_id, coins, streak)
        VALUES (?, 500, 0)
    """, (session["user_id"],))

    con.execute("BEGIN IMMEDIATE")
    account = con.execute("""
        SELECT * FROM demo_reward_accounts WHERE user_id=?
    """, (session["user_id"],)).fetchone()

    today = date.today()
    today_text = today.isoformat()

    if account["last_claim_date"] == today_text:
        con.close()
        flash("You have already claimed today's reward.")
        return redirect("/rewards")

    streak = account["streak"]
    if account["last_claim_date"]:
        previous = date.fromisoformat(account["last_claim_date"])
        if previous != today - timedelta(days=1):
            streak = 0

    day = (streak % 7) + 1
    reward = day * 10

    con.execute("""
        UPDATE demo_reward_accounts
        SET coins=coins+?, streak=?, last_claim_date=?
        WHERE user_id=?
    """, (reward, day, today_text, session["user_id"]))

    con.commit()
    con.close()

    flash(f"Congratulations! You received {reward} demo coins.")
    return redirect("/rewards")

'''
    marker = '@app.route("/history")'
    if marker not in code:
        raise SystemExit("ERROR: Could not find history route. No app changes made.")
    code = code.replace(marker, route + "\n" + marker, 1)

# Connect the existing Rewards item in the bottom navigation.
if 'href="/rewards"' not in html:
    pattern = re.compile(
        r'(<a\b[^>]*href=["\'])([^"\']*)(["\'][^>]*>.*?Rewards.*?</a>)',
        re.I | re.S
    )
    html, count = pattern.subn(r'\g<1>/rewards\3', html, count=1)
    if count == 0:
        raise SystemExit(
            "ERROR: Could not find a Rewards link in the bottom navigation. "
            "No files were changed. Please send me the Rewards section of dashboard.html."
        )

shutil.copy2(app, "app.py.before_rewards")
shutil.copy2(dashboard, "templates/dashboard.html.before_rewards")

app.write_text(code)
dashboard.write_text(html)

Path("templates/rewards.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reward Coins</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f7f5;font-family:Arial,sans-serif;color:#18352a}
.header{padding:25px 20px 32px;color:white;background:linear-gradient(135deg,#007d50,#00b978);border-radius:0 0 25px 25px}
.back{color:white;text-decoration:none}
.header h2{font-size:25px;margin:22px 0 5px}
.header p{margin:0;opacity:.9}
.container{padding:18px 16px}
.coin-card{background:linear-gradient(135deg,#064d39,#079c68);color:white;border-radius:19px;padding:22px;margin-bottom:19px;box-shadow:0 7px 20px #006b4320}
.coin-card .label{font-size:14px;opacity:.9}
.coin-number{font-size:35px;font-weight:bold;margin:9px 0}
.coin-card small{opacity:.9}
.section{font-size:18px;font-weight:bold;margin:22px 0 13px}
.card{background:white;border-radius:17px;padding:17px;margin-bottom:14px;box-shadow:0 4px 16px #00000008}
.check-head{display:flex;align-items:center;gap:12px}
.coin-icon{font-size:30px}
.check-head h3{margin:0 0 5px;font-size:17px}
.check-head p{margin:0;color:#75847c;font-size:12px}
.claimed{margin-left:auto;background:#e5f8ee;color:#00844f;padding:7px 9px;border-radius:20px;font-size:11px;font-weight:bold}
.days{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:18px}
.day{background:#f1f7f3;border-radius:11px;padding:12px 3px;text-align:center;font-size:12px}
.day strong{display:block;color:#008e58;font-size:15px;margin-top:5px}
.day.active{background:#d9f8e8;border:1px solid #00a568}
button{width:100%;border:0;background:#009b60;color:white;border-radius:12px;padding:15px;font-size:15px;font-weight:bold;margin-top:17px}
button:disabled{background:#9eb9aa}
.task{display:flex;align-items:center;gap:12px}
.task-icon{font-size:27px}
.task-info{flex:1}
.task-info h3{font-size:14px;margin:0 0 5px}
.task-info p{font-size:12px;color:#718078;margin:0}
.go{background:#e5f8ee;color:#00834f;text-decoration:none;border-radius:9px;padding:9px 14px;font-weight:bold;font-size:13px}
.free{color:#008d56;font-size:12px;font-weight:bold}
.notice{font-size:11px;line-height:1.5;color:#748078;text-align:center;padding:10px}
.flash{background:#e5f8ee;color:#08794c;padding:12px;border-radius:10px;margin-bottom:12px;font-size:13px}
</style>
</head>
<body>
<header class="header">
<a class="back" href="/dashboard">← Back to Dashboard</a>
<h2>🪙 Reward Coins</h2>
<p>Earn coins through daily check-ins and activities.</p>
</header>
<main class="container">
{% with messages = get_flashed_messages() %}
{% for message in messages %}<div class="flash">{{ message }}</div>{% endfor %}
{% endwith %}

<div class="coin-card">
<div class="label">YOUR REWARD BALANCE</div>
<div class="coin-number">🪙 {{ coins }} Coins</div>
<small>100 Coins = ₦100 Demo Cashback</small>
</div>

<div class="section">Daily Check-In</div>
<div class="card">
<div class="check-head">
<div class="coin-icon">🪙</div>
<div><h3>Claim free coins daily</h3><p>Check in every day to earn more coins.</p></div>
{% if claimed_today %}<span class="claimed">Claimed Today</span>{% endif %}
</div>
<div class="days">
{% for n in range(1,8) %}
<div class="day {% if n <= streak %}active{% endif %}">
Day {{ n }}<strong>+{{ n*10 }}</strong>
</div>
{% endfor %}
</div>
<form method="POST" action="/rewards/claim">
<button type="submit" {% if claimed_today %}disabled{% endif %}>
{% if claimed_today %}Claimed Today{% else %}Claim Daily Coins{% endif %}
</button>
</form>
</div>

<div class="section">Earn Cashback Tasks</div>
<div class="card">
<div class="task">
<div class="task-icon">📱</div>
<div class="task-info"><h3>Recharge Airtime</h3><p>Get 6% instant cashback (demo offer)</p></div>
<a class="go" href="/airtime">Go</a>
</div>
</div>
<div class="card">
<div class="task">
<div class="task-icon">🏦</div>
<div class="task-info"><h3>Transfer to other banks</h3><p>Zero transfer fees + bonus (demo offer)</p></div>
<a class="go" href="/transfer/bank">Free</a>
</div>
</div>
<div class="notice">OPay Pro demonstration only. Coins and cashback have no real monetary value and cannot be withdrawn or redeemed for real money.</div>
</main>
</body>
</html>''')

print("SUCCESS: Reward Coins page created.")
print("SUCCESS: Rewards bottom navigation connected.")
