from pathlib import Path

p = Path("app.py")
s = p.read_text()

start = s.index('@app.route("/api/banks")')
end = s.index('@app.route("/api/account-name"', start)

banks_function = '''@app.route("/api/banks")
@login_required
def api_banks():
    if not demo_activated(session["user_id"]):
        return {"error": "Your demo wallet is not activated."}, 403

    # Simulated bank list for demo transfers
    banks = [
        {"name": "Access Bank (DEMO)", "code": "100001"},
        {"name": "First Bank (DEMO)", "code": "100002"},
        {"name": "GTBank (DEMO)", "code": "100003"},
        {"name": "UBA (DEMO)", "code": "100004"},
        {"name": "Zenith Bank (DEMO)", "code": "100005"},
        {"name": "Wema Bank (DEMO)", "code": "100006"},
        {"name": "Fidelity Bank (DEMO)", "code": "100007"},
        {"name": "Union Bank (DEMO)", "code": "100008"},
        {"name": "OPay (DEMO)", "code": "100009"}
    ]

    return {"banks": banks}


'''

s = s[:start] + banks_function + s[end:]

start = s.index('@app.route("/api/account-name"')
end = s.index('@app.route("/transfer/bank/amount"', start)

account_function = '''@app.route("/api/account-name", methods=["POST"])
@login_required
def account_name():
    if not demo_activated(session["user_id"]):
        return {"error": "Your demo wallet is not activated."}, 403

    body = request.get_json(silent=True) or {}
    account = str(body.get("account_number", "")).strip()
    bank_code = str(body.get("bank_code", "")).strip()

    if not account.isdigit() or len(account) != 10:
        return {"error": "Enter a valid 10-digit account number."}, 400

    demo_banks = {
        "100001": "Access Bank (DEMO)",
        "100002": "First Bank (DEMO)",
        "100003": "GTBank (DEMO)",
        "100004": "UBA (DEMO)",
        "100005": "Zenith Bank (DEMO)",
        "100006": "Wema Bank (DEMO)",
        "100007": "Fidelity Bank (DEMO)",
        "100008": "Union Bank (DEMO)",
        "100009": "OPay (DEMO)"
    }

    bank_name = demo_banks.get(bank_code)
    if not bank_name:
        return {"error": "Please select a valid demo bank."}, 400

    # This is a simulated account-name lookup, not a real bank enquiry.
    name = "DEMO RECIPIENT " + account[-4:]

    session["transfer_recipient"] = {
        "account_name": name,
        "account_number": account,
        "bank_name": bank_name,
        "bank_code": bank_code
    }

    return {
        "account_name": name,
        "account_number": account,
        "bank_name": bank_name
    }


'''

s = s[:start] + account_function + s[end:]

p.write_text(s)
print("Demo bank list and simulated account lookup installed.")
