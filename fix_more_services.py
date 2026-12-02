from pathlib import Path
import shutil

app = Path("app.py")
dashboard = Path("templates/dashboard.html")

code = app.read_text()
html = dashboard.read_text()

old = '''    <div class="service">
        <div>▦</div><span>More</span>
    </div>'''

new = '''    <a href="/more" class="service" style="text-decoration:none;color:inherit">
        <div>▦</div><span>More</span>
    </a>'''

if old not in html:
    raise SystemExit("ERROR: Exact More button was not found. No files changed.")

if "def more_services_page():" not in code:
    route = '''

@app.route("/more")
@login_required
def more_services_page():
    return render_template("more_services.html")

'''
    marker = '@app.route("/history")'
    if marker not in code:
        raise SystemExit("ERROR: Could not locate history route. No files changed.")
    code = code.replace(marker, route + marker, 1)

shutil.copy2(app, "app.py.before_more_fix")
shutil.copy2(dashboard, "templates/dashboard.html.before_more_fix")

dashboard.write_text(html.replace(old, new, 1))
app.write_text(code)

Path("templates/more_services.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>All Financial Services</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f7f5;font-family:Arial,sans-serif;color:#18352a}
.header{background:linear-gradient(135deg,#007e50,#00b978);color:white;padding:25px 20px 32px;border-radius:0 0 25px 25px}
.back{color:white;text-decoration:none}
.header h2{font-size:25px;margin:25px 0 7px}
.header p{margin:0;opacity:.9;font-size:14px}
.container{padding:20px 16px}
.title{font-size:17px;font-weight:bold;margin:5px 0 16px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.service{background:white;border-radius:16px;min-height:112px;padding:17px 5px 12px;text-align:center;box-shadow:0 4px 15px #00000008;border:1px solid #edf2ef;cursor:pointer}
.icon{font-size:29px;margin-bottom:12px}
.name{font-size:12px;font-weight:bold;line-height:1.4}
.notice{margin-top:22px;padding:14px;background:#e5f8ef;border-radius:12px;color:#08794c;font-size:12px;line-height:1.6}
</style>
</head>
<body>
<header class="header">
<a href="/dashboard" class="back">← Back to Dashboard</a>
<h2>All Financial Services</h2>
<p>Explore more convenient services in one place.</p>
</header>
<main class="container">
<div class="title">Available Services</div>
<div class="grid">
<div class="service" onclick="comingSoon('Electricity Bills')"><div class="icon">⚡</div><div class="name">Electricity Bills</div></div>
<div class="service" onclick="comingSoon('School Fees')"><div class="icon">🎓</div><div class="name">School Fees</div></div>
<div class="service" onclick="comingSoon('Waste Bill')"><div class="icon">🗑️</div><div class="name">Waste Bill</div></div>
<div class="service" onclick="comingSoon('JAMB / WAEC')"><div class="icon">📚</div><div class="name">JAMB / WAEC</div></div>
<div class="service" onclick="comingSoon('Water Utility')"><div class="icon">💧</div><div class="name">Water Utility</div></div>
<div class="service" onclick="comingSoon('Flight & Bus')"><div class="icon">✈️</div><div class="name">Flight & Bus</div></div>
<div class="service" onclick="comingSoon('Govt Payments')"><div class="icon">🏛️</div><div class="name">Govt Payments</div></div>
<div class="service" onclick="comingSoon('Gift Cards')"><div class="icon">🎁</div><div class="name">Gift Cards</div></div>
<div class="service" onclick="comingSoon('Insurance')"><div class="icon">🛡️</div><div class="name">Insurance</div></div>
</div>
<div class="notice"><strong>OPay Pro Demo</strong><br>These services are currently for demonstration. Their payment systems are not yet connected.</div>
</main>
<script>
function comingSoon(name){
 alert(name + " is coming soon. Payment processing is not connected yet.");
}
</script>
</body>
</html>''')

print("SUCCESS: More button connected.")
print("SUCCESS: All Financial Services page created.")
