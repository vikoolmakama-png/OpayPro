from pathlib import Path

p = Path("app.py")
s = p.read_text()

if "def airtime_pay():" in s:
    print("Airtime payment routes already exist.")
    raise SystemExit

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
def airtime():
    con = db()
    ensure_airtime_table(con)
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    con.close()
    return render_template("airtime.html", balance=float(user["balance"] or 0))


@app.route("/airtime/pay", methods=["POST"])
@login_required
def airtime_pay():
    if not demo_activated(session["user_id"]):
        flash("Activate your demo wallet before purchasing airtime.")
        return redirect("/deposit")

    network = request.form.get("network", "").strip()
    phone = request.form.get("phone", "").strip()

    try:
        amount = int(request.form.get("amount", "0"))
    except (ValueError, TypeError):
        amount = 0

    if network not in ("MTN", "Airtel", "Glo", "9mobile"):
        flash("Select a valid network.")
        return redirect("/airtime")

    if not re.fullmatch(r"0[789][01][0-9]{8}", phone):
        flash("Enter a valid 11-digit Nigerian phone number.")
        return redirect("/airtime")

    if amount not in (50, 100, 200, 500, 1000, 2000):
        flash("Select an available airtime amount.")
        return redirect("/airtime")

    con = db()
    ensure_airtime_table(con)
    reference = "AIR-" + secrets.token_hex(8).upper()

    try:
        con.execute("BEGIN IMMEDIATE")
        result = con.execute("""
            UPDATE demo_users
            SET balance = balance - ?
            WHERE id = ? AND balance >= ?
        """, (amount, session["user_id"], amount))

        if result.rowcount != 1:
            raise ValueError("Insufficient demo wallet balance.")

        con.execute("""
            INSERT INTO demo_airtime_transactions
            (user_id, network, phone, amount, reference)
            VALUES (?, ?, ?, ?, ?)
        """, (session["user_id"], network, phone, amount, reference))

        con.commit()
        con.close()
        return redirect("/airtime/receipt/" + reference)

    except ValueError as error:
        con.rollback()
        con.close()
        flash(str(error))
        return redirect("/airtime")

    except Exception:
        con.rollback()
        con.close()
        app.logger.exception("Demo airtime transaction failed")
        flash("Airtime demo transaction failed. Please try again.")
        return redirect("/airtime")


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

    return render_template("airtime_receipt.html", transaction=transaction)


'''

marker = '@app.route("/deposit"'
if marker not in s:
    raise SystemExit("Deposit route not found. No changes made.")

s = s.replace(marker, code + marker, 1)
p.write_text(s)
print("PART 2 INSTALLED SUCCESSFULLY")
