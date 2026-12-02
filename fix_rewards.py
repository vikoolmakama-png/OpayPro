from pathlib import Path
import shutil
import re

app_path = Path("app.py")
dash_path = Path("templates/dashboard.html")
template_path = Path("templates/rewards.html")

app = app_path.read_text()
dashboard = dash_path.read_text()

# Connect Rewards button in bottom navigation
if 'href="/rewards"' not in dashboard:
    pattern = r'<a\b[^>]*href="#services"[^>]*>(?:(?!</a>).)*🎁(?:(?!</a>).)*Rewards(?:(?!</a>).)*</a>'
    updated, count = re.subn(
        pattern,
        '<a href="/rewards">\n        <span>🎁</span>Rewards\n    </a>',
        dashboard,
        count=1,
        flags=re.S
    )
    if count == 0:
        raise SystemExit("ERROR: Could not find the Rewards button in dashboard.html.")
    dashboard = updated

# Add Rewards routes if they are not already installed
if "def rewards_page():" not in app:
    routes = '''

@app.route("/rewards")
@login_required
def rewards_page():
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
    reward = con.execute(
        "SELECT * FROM demo_reward_accounts WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()
    con.close()

    from datetime import date
    today = date.today().isoformat()
    claimed = reward["last_claim_date"] == today

    return render_template(
        "rewards.html",
        coins=reward["coins"],
        streak=reward["streak"],
        claimed=claimed
    )


@app.route("/rewards/claim", methods=["POST"])
@login_required
def rewards_claim():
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

    reward = con.execute(
        "SELECT * FROM demo_reward_accounts WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    today = date.today()
    today_text = today.isoformat()

    if reward["last_claim_date"] == today_text:
        con.close()
        flash("You have already claimed today's reward.")
        return redirect("/rewards")

    if reward["last_claim_date"] == (today - timedelta(days=1)).isoformat():
        streak = (reward["streak"] % 7) + 1
    else:
        streak = 1

    coins_earned = streak * 10

    con.execute("""
        UPDATE demo_reward_accounts
        SET coins = coins + ?, streak = ?, last_claim_date = ?
        WHERE user_id = ?
    """, (coins_earned, streak, today_text, session["user_id"]))

    con.commit()
    con.close()

    flash(f"Congratulations! You earned {coins_earned} demo coins.")
    return redirect("/rewards")

'''
    marker = '@app.route("/history")'
    if marker not in app:
        raise SystemExit("ERROR: Could not find history route in app.py.")
    app = app.replace(marker, routes + marker, 1)

# Backups
shutil.copy2(app_path, "app.py.before_rewards_fix")
shutil.copy2(dash_path, "templates/dashboard.html.before_rewards_fix")

# Rewards page
template = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rewards - OPay Pro Demo</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f7f4;font-family:Arial,sans-serif;color:#18372b}
header{background:#07834c;color:white;padding:22px 18px;border-radius:0 0 22px 22px}
header a{color:white;text-decoration:none}
main{max-width:520px;margin:auto;padding:18px}
.balance{background:linear-gradient(135deg,#087b48,#00a86b);color:white;padding:24px;border-radius:18px;margin-top:18px}
.balance h1{font-size:36px;margin:10px 0}
.card{background:white;padding:18px;border-radius:16px;margin-top:17px;box-shadow:0 4px 15px #173b2810}
.card h3{margin-top:0}
.days{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.day{background:#eff8f2;padding:12px 5px;text-align:center;border-radius:10px;font-size:12px}
.day strong{display:block;color:#07834c;font-size:16px;margin-top:6px}
button,.go{display:block;width:100%;border:0;border-radius:11px;padding:14px;background:#07834c;color:white;font-weight:bold;text-align:center;text-decoration:none;margin-top:14px}
button:disabled{background:#a9b8af}
.task{padding:13px 0;border-bottom:1px solid #edf1ee}
.task:last-child{border:0}
.task strong{display:block;margin-bottom:5px}
.muted{color:#728078;font-size:13px;line-height:1.5}
.notice{background:#fff5db;color:#775b13;padding:12px;border-radius:10px;font-size:12px;line-height:1.5;margin-top:16px}
.flash{background:#e4f8eb;color:#087b48;padding:12px;border-radius:10px;margin-top:12px}
</style>
</head>
<body>
<header>
<a href="/dashboard">← Back to Home</a>
<h2>🎁 Rewards</h2>
<div>Earn coins and enjoy demo rewards</div>
</header>
<main>
{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="flash">{{ message }}</div>
{% endfor %}
{% endwith %}

<section class="balance">
<div>⭐ YOUR REWARD COINS</div>
<h1>{{ coins }} Coins</h1>
<div>100 Coins = ₦100 demo cashback value</div>
</section>

<section class="card">
<h3>📅 Daily Check-In</h3>
<p class="muted">Check in daily to collect free coins. No deposit required.</p>
<div class="days">
{% for day in range(1, 8) %}
<div class="day">Day {{ day }}<strong>+{{ day * 10 }}</strong></div>
{% endfor %}
</div>
<p class="muted">Current check-in streak: {{ streak }} day(s)</p>
<form method="POST" action="/rewards/claim">
<button type="submit" {% if claimed %}disabled{% endif %}>
{% if claimed %}Claimed Today{% else %}Claim Daily Coins{% endif %}
</button>
</form>
</section>

<section class="card">
<h3>💸 Earn Cashback Tasks</h3>
<div class="task">
<strong>📱 Recharge Airtime</strong>
<div class="muted">Get 6% instant demo cashback.</div>
<a class="go" href="/airtime">Go</a>
</div>
<div class="task">
<strong>🏦 Transfer to Other Banks</strong>
<div class="muted">Explore demo transfers and zero-fee rewards.</div>
<a class="go" href="/transfer/bank">Free</a>
</div>
</section>

<div class="notice">
Demo rewards only. Coins and cashback have no real monetary value and cannot be withdrawn or exchanged for real money.
</div>
</main>
</body>
</html>'''

template_path.write_text(template)
dash_path.write_text(dashboard)
app_path.write_text(app)

print("SUCCESS: Rewards page created or connected.")
print("SUCCESS: Daily check-in and coin account installed.")
print("SUCCESS: Bottom Rewards button connected.")
