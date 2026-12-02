import sqlite3
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
import secrets
import os
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "opaypro-demo-secret")

DB = "opaypro.db"

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()

    con.execute("""
    CREATE TABLE IF NOT EXISTS demo_users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        account_number TEXT UNIQUE NOT NULL,
        pin TEXT NOT NULL,
        balance REAL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)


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


    con.execute("""
    CREATE TABLE IF NOT EXISTS demo_deposit_requests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        sender_name TEXT NOT NULL,
        package_amount INTEGER NOT NULL,
        demo_credit INTEGER NOT NULL,
        reference TEXT UNIQUE NOT NULL,
        status TEXT DEFAULT 'PENDING',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        approved_at TIMESTAMP
    )
    """)

    con.commit()
    con.close()


def demo_activated(user_id):
    con = db()
    row = con.execute("""
        SELECT id FROM demo_deposit_requests
        WHERE user_id=? AND status='APPROVED'
        LIMIT 1
    """, (user_id,)).fetchone()
    con.close()
    return row is not None

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    if "user_id" in session:
        return redirect("/dashboard")
    return render_template("welcome.html")

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":
        fullname = request.form.get("fullname","").strip()
        phone = request.form.get("phone","").strip()
        email = request.form.get("email","").strip().lower()
        pin = request.form.get("pin","").strip()

        if not fullname or not phone or not email:
            flash("Please complete all fields.")
            return redirect("/register")

        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit Nigerian phone number.")
            return redirect("/register")

        if not pin.isdigit() or len(pin) != 6:
            flash("Your demo PIN must contain 6 digits.")
            return redirect("/register")

        con = db()

        try:
            account_number = str(secrets.randbelow(9000000000) + 1000000000)

            con.execute("""
            INSERT INTO demo_users
            (fullname,phone,email,account_number,pin,balance)
            VALUES(?,?,?,?,?,0)
            """,(
                fullname,
                phone,
                email,
                account_number,
                generate_password_hash(pin)
            ))

            con.commit()
            flash("Registration successful. Please login.")
            return redirect("/login")

        except sqlite3.IntegrityError:
            flash("Phone number or email already registered.")

        finally:
            con.close()

    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":
        phone = request.form.get("phone","").strip()
        pin = request.form.get("pin","").strip()

        con = db()

        user = con.execute(
            "SELECT * FROM demo_users WHERE phone=?",
            (phone,)
        ).fetchone()

        con.close()

        if user and check_password_hash(user["pin"],pin):
            session["user_id"] = user["id"]
            return redirect("/dashboard")

        flash("Incorrect phone number or demo PIN.")

    return render_template("login.html")

@app.route("/dashboard")
@login_required
def dashboard():

    con = db()

    user = con.execute(
        "SELECT * FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()

    con.close()

    return render_template("dashboard.html",user=user)



MONNIFY_URL = os.getenv(
    "MONNIFY_BASE_URL",
    "https://sandbox.monnify.com"
).rstrip("/")


def monnify_token():
    api_key = os.getenv("MONNIFY_API_KEY")
    secret = os.getenv("MONNIFY_SECRET_KEY")

    if not api_key or not secret:
        raise Exception("Monnify credentials are missing.")

    response = requests.post(
        MONNIFY_URL + "/api/v1/auth/login",
        auth=HTTPBasicAuth(api_key, secret),
        timeout=30
    )

    data = response.json()

    if not response.ok or not data.get("requestSuccessful"):
        raise Exception(data.get("responseMessage", "Authentication failed"))

    return data["responseBody"]["accessToken"]


@app.route("/transfer/bank")
@login_required
def transfer_bank():
    if not demo_activated(session["user_id"]):
        flash("Activate your demo wallet with an approved demo deposit first.")
        return redirect("/deposit")
    return render_template("transfer_bank.html")


@app.route("/api/banks")
@login_required
def api_banks():
    if not demo_activated(session["user_id"]):
        return {"error": "Your demo wallet is not activated."}, 403
    try:
        token = monnify_token()

        response = requests.get(
            MONNIFY_URL + "/api/v1/banks",
            headers={"Authorization": "Bearer " + token},
            timeout=30
        )

        data = response.json()

        if not response.ok or not data.get("requestSuccessful"):
            app.logger.error("Monnify bank response: %s", data)
            return {
                "error": data.get("responseMessage", "Bank list unavailable.")
            }, 502

        banks = data.get("responseBody", [])

        return {
            "banks": [
                {"name": b["name"], "code": str(b["code"])}
                for b in banks
                if b.get("name") and b.get("code")
            ]
        }

    except Exception:
        app.logger.exception("Monnify bank list error")
        return {"error": "Unable to connect to Monnify."}, 502


@app.route("/api/account-name", methods=["POST"])
@login_required
def account_name():
    if not demo_activated(session["user_id"]):
        return {"error": "Your demo wallet is not activated."}, 403
    body = request.get_json(silent=True) or {}

    account = str(body.get("account_number", "")).strip()
    bank_code = str(body.get("bank_code", "")).strip()

    if not account.isdigit() or len(account) != 10:
        return {"error": "Enter a valid 10-digit account number."}, 400

    if not bank_code.isdigit():
        return {"error": "Please select a valid bank."}, 400

    try:
        token = monnify_token()

        response = requests.get(
            MONNIFY_URL + "/api/v2/disbursements/account/validate",
            headers={"Authorization": "Bearer " + token},
            params={
                "accountNumber": account,
                "bankCode": bank_code
            },
            timeout=30
        )

        data = response.json()

        if not response.ok or not data.get("requestSuccessful"):
            return {
                "error": data.get("responseMessage", "Account lookup failed.")
            }, 400

        details = data.get("responseBody", {})
        name = details.get("accountName")

        if not name:
            return {"error": "No account name was returned."}, 404

        session["transfer_recipient"] = {
            "account_name": name,
            "account_number": details.get("accountNumber", account),
            "bank_name": details.get("bankName", ""),
            "bank_code": bank_code
        }

        return {
            "account_name": name,
            "account_number": details.get("accountNumber", account),
            "bank_name": details.get("bankName", "")
        }

    except Exception:
        app.logger.exception("Account name enquiry error")
        return {
            "error": "Could not contact Monnify. Please try again."
        }, 502



@app.route("/transfer/bank/amount", methods=["GET", "POST"])
@login_required
def transfer_amount():
    if not demo_activated(session["user_id"]):
        session.pop("transfer_recipient", None)
        flash("Your demo wallet must be activated before transfers.")
        return redirect("/deposit")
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


@app.route("/transfer/success/<reference>")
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




def ensure_data_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_data_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            network TEXT NOT NULL,
            phone TEXT NOT NULL,
            bundle TEXT NOT NULL,
            amount REAL NOT NULL,
            reference TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'SUCCESS',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    con.commit()


@app.route("/data")
@login_required
def data_page():
    con = db()
    ensure_data_table(con)
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    balance = float(user["balance"] or 0) if user else 0
    con.close()
    return render_template("data.html", balance=balance)


@app.route("/data/buy", methods=["POST"])
@login_required
def data_buy():
    user_id = session["user_id"]

    if not demo_activated(user_id):
        flash("Please activate your demo account first.")
        return redirect("/deposit")

    network = request.form.get("network", "").strip()
    phone = request.form.get("phone", "").strip()
    bundle = request.form.get("bundle", "").strip()

    prices = {
        "100MB": 100,
        "200MB": 200,
        "500MB": 250,
        "1GB": 350,
        "2GB": 500,
        "10GB": 3000,
        "20GB": 5000
    }

    if network not in ["MTN", "Airtel", "Glo", "9mobile"]:
        flash("Please select a valid network.")
        return redirect("/data")

    if len(phone) != 11 or not phone.isdigit() or not phone.startswith(("070", "080", "081", "090", "091")):
        flash("Enter a valid 11-digit Nigerian phone number.")
        return redirect("/data")

    if bundle not in prices:
        flash("Please select a valid data bundle.")
        return redirect("/data")

    amount = prices[bundle]
    reference = "DAT-" + secrets.token_hex(6).upper()
    con = db()

    try:
        ensure_data_table(con)
        con.execute("BEGIN IMMEDIATE")

        updated = con.execute("""
            UPDATE demo_users SET balance=balance-?
            WHERE id=? AND balance>=?
        """, (amount, user_id, amount))

        if updated.rowcount != 1:
            con.rollback()
            flash("Insufficient demo balance.")
            return redirect("/data")

        con.execute("""
            INSERT INTO demo_data_transactions
            (user_id, network, phone, bundle, amount, reference, status)
            VALUES (?, ?, ?, ?, ?, ?, 'SUCCESS')
        """, (user_id, network, phone, bundle, amount, reference))

        con.commit()
        return redirect("/data/receipt/" + reference)

    except Exception:
        con.rollback()
        app.logger.exception("Demo data transaction failed")
        flash("Data demo transaction failed. Please try again.")
        return redirect("/data")
    finally:
        con.close()


@app.route("/data/receipt/<reference>")
@login_required
def data_receipt(reference):
    con = db()
    ensure_data_table(con)
    transaction = con.execute("""
        SELECT * FROM demo_data_transactions
        WHERE reference=? AND user_id=?
    """, (reference, session["user_id"])).fetchone()
    con.close()

    if not transaction:
        return redirect("/history")

    return render_template("data_receipt.html", transaction=transaction)



@app.route("/invite")
@login_required
def invite_page():
    return render_template("invite.html")




@app.route("/tv", methods=["GET", "POST"])
@login_required
def tv_page():
    if request.method == "POST":
        provider = request.form.get("provider", "").strip()
        smartcard = request.form.get("smartcard", "").strip()

        if provider not in ["DStv", "GOtv", "StarTimes", "Showmax"]:
            flash("Please select a valid TV provider.")
            return redirect("/tv")

        if not re.fullmatch(r"[0-9]{6,15}", smartcard):
            flash("Please enter a valid Smartcard / IUC number.")
            return redirect("/tv")

        return render_template(
            "tv_payment.html",
            provider=provider,
            smartcard=smartcard
        )

    return render_template("tv.html")



@app.route("/more")
@login_required
def more_services_page():
    return render_template("more_services.html")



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

@app.route("/history")
@login_required
def history():
    con = db()
    ensure_airtime_table(con)

    transactions = con.execute("""
        SELECT * FROM (
            SELECT id, recipient_name, bank_name, account_number,
                   amount, reference, created_at,
                   'bank' AS transaction_type
            FROM demo_transactions WHERE user_id=?

            UNION ALL

            SELECT id, network AS recipient_name, 'Airtime' AS bank_name,
                   phone AS account_number, amount, reference, created_at,
                   'airtime' AS transaction_type
            FROM demo_airtime_transactions WHERE user_id=?
        )
        ORDER BY created_at DESC, id DESC
    """, (session["user_id"], session["user_id"])).fetchall()

    con.close()
    return render_template("history.html", transactions=transactions)

@app.route("/deposit", methods=["GET", "POST"])
@login_required
def deposit():
    packages = {10000: 500000, 20000: 1500000}

    if request.method == "POST":
        sender = request.form.get("sender_name", "").strip()[:100]
        try:
            package = int(request.form.get("package", "0"))
        except ValueError:
            package = 0

        if not sender or package not in packages:
            flash("Please enter your sender name and select a valid demo package.")
            return redirect("/deposit")

        reference = "DDEP-" + secrets.token_hex(6).upper()
        con = db()
        con.execute("""
            INSERT INTO demo_deposit_requests
            (user_id, sender_name, package_amount, demo_credit, reference)
            VALUES (?, ?, ?, ?, ?)
        """, (session["user_id"], sender, package, packages[package], reference))
        con.commit()
        con.close()

        flash("Demo deposit request submitted. Waiting for admin approval.")
        return redirect("/deposit")

    con = db()
    requests_list = con.execute("""
        SELECT * FROM demo_deposit_requests
        WHERE user_id=? ORDER BY id DESC
    """, (session["user_id"],)).fetchall()
    user = con.execute(
        "SELECT balance FROM demo_users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    con.close()

    return render_template(
        "deposit.html",
        requests=requests_list,
        balance=user["balance"] if user else 0,
        activated=demo_activated(session["user_id"])
    )


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("demo_admin"):
        if request.method == "POST":
            password = request.form.get("password", "")
            if secrets.compare_digest(
                password, os.getenv("DEMO_ADMIN_PASSWORD", "")
            ) and os.getenv("DEMO_ADMIN_PASSWORD"):
                session["demo_admin"] = True
                return redirect("/admin")
            flash("Incorrect admin password.")
        return render_template("admin_login.html")

    con = db()
    requests_list = con.execute("""
        SELECT d.*, u.fullname, u.phone, u.email
        FROM demo_deposit_requests d
        JOIN demo_users u ON u.id=d.user_id
        ORDER BY CASE d.status WHEN 'PENDING' THEN 0 ELSE 1 END, d.id DESC
    """).fetchall()
    con.close()
    return render_template("admin_deposits.html", requests=requests_list)


@app.route("/admin/deposit/<int:deposit_id>/<action>", methods=["POST"])
def admin_deposit_action(deposit_id, action):
    if not session.get("demo_admin"):
        return redirect("/admin")

    if action not in ("approve", "reject"):
        return redirect("/admin")

    con = db()
    try:
        con.execute("BEGIN IMMEDIATE")
        item = con.execute("""
            SELECT * FROM demo_deposit_requests
            WHERE id=? AND status='PENDING'
        """, (deposit_id,)).fetchone()

        if not item:
            flash("This request has already been processed.")
        elif action == "approve":
            con.execute("""
                UPDATE demo_users SET balance=balance+?
                WHERE id=?
            """, (item["demo_credit"], item["user_id"]))
            con.execute("""
                UPDATE demo_deposit_requests
                SET status='APPROVED', approved_at=CURRENT_TIMESTAMP
                WHERE id=? AND status='PENDING'
            """, (deposit_id,))
            flash("Demo deposit approved and demo balance credited.")
        else:
            con.execute("""
                UPDATE demo_deposit_requests SET status='REJECTED'
                WHERE id=? AND status='PENDING'
            """, (deposit_id,))
            flash("Demo deposit request rejected.")

        con.commit()
    except Exception:
        con.rollback()
        app.logger.exception("Admin deposit action failed")
        flash("Could not process the request.")
    finally:
        con.close()

    return redirect("/admin")


@app.route("/admin/logout")
def admin_logout():
    session.pop("demo_admin", None)
    return redirect("/admin")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)
