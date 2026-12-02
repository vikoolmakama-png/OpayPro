from pathlib import Path
import re

dashboard = Path("templates/dashboard.html")
history = Path("templates/history.html")
app = Path("app.py")

d = dashboard.read_text()
h = history.read_text()
a = app.read_text()

old_tile = '''<div class="service">
        <div>📱</div><span>Airtime</span>
    </div>'''

new_tile = '''<a href="/airtime" class="service" style="text-decoration:none;color:inherit">
        <div>📱</div><span>Airtime</span>
    </a>'''

if 'href="/airtime"' not in d:
    if old_tile not in d:
        raise SystemExit("Airtime tile not found. No changes made.")
    d = d.replace(old_tile, new_tile, 1)

route = r'''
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

'''

pattern = r'@app\.route\("/history"\)\s*@login_required\s*def history\(\):.*?(?=@app\.route\("/deposit")'

a, count = re.subn(pattern, route, a, count=1, flags=re.S)

if count != 1:
    raise SystemExit("Could not safely update history route. No changes made.")

h = h.replace(
    '<a class="item" href="/transfer/success/{{ t.reference }}">',
    '''<a class="item" href="{{ '/airtime/receipt/' if t.transaction_type == 'airtime' else '/transfer/success/' }}{{ t.reference }}">''',
    1
)

dashboard.write_text(d)
history.write_text(h)
app.write_text(a)

print("PART 3 INSTALLED SUCCESSFULLY")
