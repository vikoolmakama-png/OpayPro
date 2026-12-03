from pathlib import Path

app = Path("app.py")
page = Path("templates/transfer_bank.html")

s = app.read_text()
html = page.read_text()

old = '''    bank_code = str(body.get("bank_code", "")).strip()

    if not account.isdigit() or len(account) != 10:
'''

new = '''    bank_code = str(body.get("bank_code", "")).strip()
    selected_bank_name = str(body.get("bank_name", "")).strip()

    if not account.isdigit() or len(account) != 10:
'''

if old not in s:
    raise SystemExit("Could not find account verification input section in app.py")

s = s.replace(old, new, 1)

old = '''            "bank_name": details.get("bankName", ""),
            "bank_code": bank_code
'''

new = '''            "bank_name": details.get("bankName") or selected_bank_name,
            "bank_code": bank_code
'''

if old not in s:
    raise SystemExit("Could not find recipient bank-name storage section")

s = s.replace(old, new, 1)

old = '''            body:JSON.stringify({account_number:number,bank_code:code})'''

new = '''            body:JSON.stringify({account_number:number,bank_code:code,bank_name:bank.options[bank.selectedIndex].text})'''

if old not in html:
    # Match the actual compact JavaScript request if formatting differs
    old = 'JSON.stringify({account_number:number,bank_code:code})'
    new = 'JSON.stringify({account_number:number,bank_code:code,bank_name:bank.options[bank.selectedIndex].text})'
    if old not in html:
        raise SystemExit("Could not find account verification request in transfer_bank.html")
    html = html.replace(old, new, 1)
else:
    html = html.replace(old, new, 1)

app.write_text(s)
page.write_text(html)

print("Selected bank name will now be saved with verified recipient details.")
