from pathlib import Path
import shutil

app = Path("app.py")
dashboard = Path("templates/dashboard.html")
card_template = Path("templates/cards.html")

code = app.read_text()
html = dashboard.read_text()

old = '''    <a href="#services">
        <span>💳</span>Cards
    </a>'''

new = '''    <a href="/cards">
        <span>💳</span>Cards
    </a>'''

if old not in html:
    raise SystemExit("ERROR: Exact Cards navigation item not found.")

if "def cards_page():" not in code:
    route = '''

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

'''
    marker = '@app.route("/history")'
    if marker not in code:
        raise SystemExit("ERROR: History route not found.")
    code = code.replace(marker, route + marker, 1)

if not card_template.exists():
    raise SystemExit("ERROR: cards.html does not exist. Run the Cards page installer first.")

shutil.copy2(app, "app.py.before_cards_navigation_fix")
shutil.copy2(dashboard, "templates/dashboard.html.before_cards_navigation_fix")
shutil.copy2(card_template, "templates/cards.html.before_cards_navigation_fix")

html = html.replace(old, new, 1)
card_html = card_template.read_text()

card_html = card_html.replace("VIKOOL MAKAMA", "{{ cardholder|upper }}")

dashboard.write_text(html)
app.write_text(code)
card_template.write_text(card_html)

print("SUCCESS: Cards bottom navigation connected.")
print("SUCCESS: Each account displays its registered cardholder name.")
