from pathlib import Path
import shutil
import re

app = Path("app.py")
dashboard = Path("templates/dashboard.html")
templates = Path("templates")

if not app.exists() or not dashboard.exists():
    raise SystemExit("ERROR: OPay Pro project files were not found.")

templates.mkdir(exist_ok=True)

code = app.read_text()
html = dashboard.read_text()

if "def tv_page():" not in code:
    route = '''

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
'''
    if "import re" not in code:
        code = "import re\n" + code
    marker = '@app.route("/history")'
    if marker not in code:
        raise SystemExit("Could not find history route to safely add TV routes.")
    code = code.replace(marker, route + "\n" + marker, 1)

if "opay-tv-service-link" not in html:
    pattern = re.compile(
        r'<div class="service">\s*<div>📺</div>\s*<span>TV</span>\s*</div>',
        re.S
    )
    replacement = '''<a href="/tv" class="service opay-tv-service-link" style="text-decoration:none;color:inherit">
        <div>📺</div><span>TV</span>
    </a>'''
    html, count = pattern.subn(replacement, html, count=1)
    if count == 0:
        raise SystemExit("TV dashboard tile was not found. No dashboard changes were made.")

shutil.copy2(app, "app.py.before_tv")
shutil.copy2(dashboard, "templates/dashboard.html.before_tv")
app.write_text(code)
dashboard.write_text(html)

Path("templates/tv.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pay Cable TV Bill</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f7f5;font-family:Arial,sans-serif;color:#172b25}
.header{background:linear-gradient(135deg,#008b55,#00b978);padding:25px 20px 35px;color:white;border-radius:0 0 25px 25px}
.back{color:white;text-decoration:none;font-size:15px}
.header h2{margin:25px 0 5px;font-size:25px}
.header p{margin:0;opacity:.9}
.card{background:white;margin:-15px 16px 25px;padding:22px 18px;border-radius:18px;box-shadow:0 5px 20px #153d2410}
.label{font-weight:bold;font-size:14px;margin:18px 0 10px;display:block}
.providers{display:grid;grid-template-columns:1fr 1fr;gap:11px}
.provider{border:1px solid #dce9e2;border-radius:13px;padding:16px 8px;text-align:center;background:#fff;cursor:pointer;font-weight:bold;color:#344b40}
.provider input{display:none}
.provider:has(input:checked){border:2px solid #009c60;background:#eafff4;color:#00834f}
.icon{font-size:25px;display:block;margin-bottom:7px}
input[type=text]{width:100%;padding:16px;border:1px solid #d8e4dd;border-radius:11px;font-size:16px;outline:none}
input[type=text]:focus{border-color:#009c60}
button{width:100%;padding:16px;border:0;border-radius:12px;background:#009b60;color:white;font-weight:bold;font-size:16px;margin-top:25px}
.note{font-size:12px;color:#738279;text-align:center;line-height:1.5;margin-top:18px}
</style>
</head>
<body>
<div class="header">
<a class="back" href="/dashboard">← Back</a>
<h2>Pay Cable TV Bill</h2>
<p>Renew your favourite TV subscription</p>
</div>
<form class="card" method="POST" action="/tv">
<label class="label">Select TV Provider</label>
<div class="providers">
<label class="provider"><input type="radio" name="provider" value="DStv" required><span class="icon">📡</span>DStv</label>
<label class="provider"><input type="radio" name="provider" value="GOtv"><span class="icon">📺</span>GOtv</label>
<label class="provider"><input type="radio" name="provider" value="StarTimes"><span class="icon">🛰️</span>StarTimes</label>
<label class="provider"><input type="radio" name="provider" value="Showmax"><span class="icon">🎬</span>Showmax</label>
</div>
<label class="label" for="smartcard">Smartcard / IUC Number</label>
<input id="smartcard" type="text" name="smartcard" inputmode="numeric" pattern="[0-9]{6,15}" minlength="6" maxlength="15" placeholder="Enter Smartcard / IUC Number" required>
<button type="submit">Continue to Payment →</button>
<p class="note">Demo interface only. No real TV subscription or payment is processed.</p>
</form>
</body>
</html>''')

Path("templates/tv_payment.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TV Payment Confirmation</title>
<style>
body{margin:0;background:#f2f7f5;font-family:Arial,sans-serif;color:#20352b}
header{background:#009b60;color:white;padding:28px 20px;border-radius:0 0 22px 22px}
main{background:white;margin:22px 16px;padding:23px;border-radius:17px}
.row{display:flex;justify-content:space-between;padding:15px 0;border-bottom:1px solid #edf1ee;gap:15px}
button{width:100%;padding:15px;border:0;border-radius:11px;background:#009b60;color:white;font-weight:bold;font-size:16px;margin-top:22px}
a{display:block;text-align:center;color:#008b55;margin-top:20px;text-decoration:none}
small{color:#78877e;line-height:1.5}
</style>
</head>
<body>
<header><h2>Confirm TV Details</h2><p>Review your information</p></header>
<main>
<div class="row"><span>Provider</span><strong>{{ provider }}</strong></div>
<div class="row"><span>Smartcard / IUC</span><strong>{{ smartcard }}</strong></div>
<p><small>This is a demonstration. Subscription packages, prices and actual payment processing have not been connected.</small></p>
<button type="button" onclick="alert('Demo only: TV payment processing is not connected yet.')">Continue</button>
<a href="/tv">← Go Back</a>
</main>
</body>
</html>''')

print("SUCCESS: TV page installed and dashboard TV button connected.")
