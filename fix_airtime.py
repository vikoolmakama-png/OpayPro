from pathlib import Path

p = Path("app.py")
s = p.read_text()

if 'def airtime_page():' not in s:
    code = r'''

def ensure_airtime_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_airtime_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            network TEXT NOT NULL,
            phone TEXT NOT NULL,
            amount REAL NOT NULL,
            reference TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'SUCCESS',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    con.commit()


@app.route("/airtime")
@login_required
def airtime_page():
    con = db()
    ensure_airtime_table(con)
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    balance = float(user["balance"] or 0) if user else 0
    con.close()
    return render_template("airtime.html", balance=balance)


@app.route("/airtime/pay", methods=["POST"])
@login_required
def airtime_pay():
    import re

    user_id = session["user_id"]

    if not demo_activated(user_id):
        flash("Please activate your demo account before purchasing airtime.")
        return redirect("/deposit")

    network = request.form.get("network", "").strip()
    phone = request.form.get("phone", "").strip()
    try:
        amount = int(request.form.get("amount", "0"))
    except ValueError:
        amount = 0

    if network not in ["MTN", "Airtel", "Glo", "9mobile"]:
        flash("Please select a valid network.")
        return redirect("/airtime")

    if not re.fullmatch(r"0[789][01][0-9]{8}", phone):
        flash("Enter a valid 11-digit Nigerian phone number.")
        return redirect("/airtime")

    if amount not in [50, 100, 200, 500, 1000, 2000]:
        flash("Please select a valid airtime amount.")
        return redirect("/airtime")

    reference = "AIR-" + secrets.token_hex(6).upper()
    con = db()

    try:
        ensure_airtime_table(con)
        con.execute("BEGIN IMMEDIATE")

        updated = con.execute("""
            UPDATE demo_users
            SET balance = balance - ?
            WHERE id = ? AND balance >= ?
        """, (amount, user_id, amount))

        if updated.rowcount != 1:
            con.rollback()
            con.close()
            flash("Insufficient demo balance.")
            return redirect("/airtime")

        con.execute("""
            INSERT INTO demo_airtime_transactions
            (user_id, network, phone, amount, reference, status)
            VALUES (?, ?, ?, ?, ?, 'SUCCESS')
        """, (user_id, network, phone, amount, reference))

        con.commit()
        return redirect("/airtime/receipt/" + reference)

    except Exception:
        con.rollback()
        app.logger.exception("Airtime demo transaction failed")
        flash("Airtime demo transaction failed. Please try again.")
        return redirect("/airtime")
    finally:
        con.close()


@app.route("/airtime/receipt/<reference>")
@login_required
def airtime_receipt(reference):
    con = db()
    ensure_airtime_table(con)
    transaction = con.execute("""
        SELECT * FROM demo_airtime_transactions
        WHERE reference=? AND user_id=?
    """, (reference, session["user_id"])).fetchone()
    con.close()

    if not transaction:
        return redirect("/history")

    return render_template(
        "airtime_receipt.html",
        transaction=transaction
    )

'''
    marker = '@app.route("/history")'
    if marker not in s:
        raise SystemExit("Could not find history route. app.py was not changed.")
    s = s.replace(marker, code + "\n" + marker, 1)

p.write_text(s)

d = Path("templates/dashboard.html")
if d.exists():
    html = d.read_text()
    old = '''<div class="service">
        <div>📱</div><span>Airtime</span>
    </div>'''
    new = '''<a href="/airtime" class="service" style="text-decoration:none;color:inherit">
        <div>📱</div><span>Airtime</span>
    </a>'''
    if 'href="/airtime"' not in html and old in html:
        d.write_text(html.replace(old, new, 1))

print("Airtime backend and dashboard button installed.")
