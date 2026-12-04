from pathlib import Path

p = Path("app.py")
s = p.read_text()

start = s.index('@app.route("/api/banks")')
end = s.index('@app.route("/api/account-name"', start)

banks_function = '''@app.route("/api/banks")
@login_required
def api_banks():
    if not _activated(session["user_id"]):
        return {"error": "Your  wallet is not activated."}, 403

    # Simulated bank list for  transfers
    banks = [
        {"name": "Access Bank ()", "code": "100001"},
        {"name": "First Bank ()", "code": "100002"},
        {"name": "GTBank ()", "code": "100003"},
        {"name": "UBA ()", "code": "100004"},
        {"name": "Zenith Bank ()", "code": "100005"},
        {"name": "Wema Bank ()", "code": "100006"},
        {"name": "Fidelity Bank ()", "code": "100007"},
        {"name": "Union Bank ()", "code": "100008"},
        {"name": "OPay ()", "code": "100009"}
    ]

    return {"banks": banks}


'''

s = s[:start] + banks_function + s[end:]

start = s.index('@app.route("/api/account-name"')
end = s.index('@app.route("/transfer/bank/amount"', start)

account_function = '''@app.route("/api/account-name", methods=["POST"])
@login_required
def account_name():
    if not _activated(session["user_id"]):
        return {"error": "Your  wallet is not activated."}, 403

    body = request.get_json(silent=True) or {}
    account = str(body.get("account_number", "")).strip()
    bank_code = str(body.get("bank_code", "")).strip()

    if not account.isdigit() or len(account) != 10:
        return {"error": "Enter a valid 10-digit account number."}, 400

    _banks = {
        "100001": "Access Bank ()",
        "100002": "First Bank ()",
        "100003": "GTBank ()",
        "100004": "UBA ()",
        "100005": "Zenith Bank ()",
        "100006": "Wema Bank ()",
        "100007": "Fidelity Bank ()",
        "100008": "Union Bank ()",
        "100009": "OPay ()"
    }

    bank_name = _banks.get(bank_code)
    if not bank_name:
        return {"error": "Please select a valid  bank."}, 400

    # This is a simulated account-name lookup, not a real bank enquiry.
    name = " RECIPIENT " + account[-4:]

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
print(" bank list and simulated account lookup installed.")
