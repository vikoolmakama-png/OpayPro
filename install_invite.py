from pathlib import Path
import re
import shutil

app = Path("app.py")
dash = Path("templates/dashboard.html")

code = app.read_text()
html = dash.read_text()

shutil.copy2(app, "app.py.before_invite")
shutil.copy2(dash, "templates/dashboard.html.before_invite")

# Connect the Invitation tile
pattern = r'<div class="service">\s*<div>📢</div><span>Invitation</span>\s*</div>'
replacement = '''<a href="/invite" class="service" style="text-decoration:none;color:inherit">
        <div>📢</div><span>Invitation</span>
    </a>'''

html, count = re.subn(pattern, replacement, html, count=1)
if count != 1:
    raise SystemExit("Invitation tile was not found. Dashboard was not changed.")

# Add invitation page route
if 'def invite_page():' not in code:
    marker = '@app.route("/history")'
    if marker not in code:
        raise SystemExit("Could not find history route in app.py.")

    route = '''
@app.route("/invite")
@login_required
def invite_page():
    return render_template("invite.html")


'''
    code = code.replace(marker, route + marker, 1)

page = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#08a77a">
<title>Invite Friends & Earn · OPay Pro Demo</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f4f7f6;color:#242a28;font-family:Arial,sans-serif}
.top{height:68px;background:white;display:flex;align-items:center;padding:0 20px;gap:18px;font-size:19px}
.top a{font-size:28px;color:#333;text-decoration:none}
.wrap{max-width:600px;margin:auto;padding:18px 17px 40px}
.hero{background:linear-gradient(145deg,#087c5b,#0cbd87);color:white;border-radius:25px;padding:30px 22px 35px;text-align:center;position:relative;overflow:hidden}
.hero .icon{font-size:54px;margin:5px 0 17px}
.hero h1{font-size:28px;line-height:1.2;margin:0 0 12px}
.hero p{font-size:15px;line-height:1.6;margin:0;color:#e5fff5}
.reward{background:white;border-radius:22px;padding:25px 20px;text-align:center;margin-top:18px;box-shadow:0 5px 20px #00000008}
.reward small{color:#777;font-size:13px}
.reward h2{font-size:34px;color:#08a77a;margin:10px 0}
.reward p{color:#626a67;font-size:14px;line-height:1.6;margin:0}
.linkcard{background:white;border-radius:20px;padding:22px;margin-top:18px;box-shadow:0 5px 20px #00000008}
.linkcard h3{margin:0 0 16px;font-size:17px}
.linkbox{display:flex;align-items:center;gap:8px;background:#f2f7f5;padding:13px;border-radius:12px}
.linkbox span{flex:1;min-width:0;overflow-wrap:anywhere;color:#087d5b;font-size:14px;font-weight:bold}
.copy{border:0;border-radius:10px;background:#08a77a;color:white;padding:11px 15px;font-weight:bold}
.share{display:block;width:100%;border:0;border-radius:30px;background:#08a77a;color:white;padding:17px;font-size:16px;font-weight:bold;margin-top:17px}
.steps{background:white;border-radius:20px;padding:22px;margin-top:18px}
.steps h3{margin:0 0 17px}
.step{display:flex;gap:13px;align-items:center;margin:16px 0;color:#555;font-size:14px;line-height:1.5}
.number{width:30px;height:30px;flex:0 0 30px;border-radius:50%;display:grid;place-items:center;background:#e3f8ef;color:#07865e;font-weight:bold}
.disclaimer{text-align:center;color:#858d89;font-size:11px;line-height:1.6;padding:20px 10px}
.toast{display:none;background:#e6f8ef;color:#087d59;padding:12px;border-radius:10px;margin-top:12px;text-align:center;font-size:13px}
</style>
</head>
<body>
<header class="top"><a href="/dashboard">‹</a><span>Invite Friends</span></header>
<main class="wrap">

<section class="hero">
<div class="icon">🎁</div>
<h1>Invite Friends &amp; Earn ₦5,600</h1>
<p>Share the excitement with your friends and invite them to join.</p>
</section>

<section class="reward">
<small>YOUR DEMO REFERRAL REWARD</small>
<h2>₦5,600</h2>
<p><b>Earn ₦5,600 Per Friend</b><br>
Invite your contacts to sign up on OPay. You get ₦5,600 cash bonus when they add ₦1,000.</p>
</section>

<section class="linkcard">
<h3>Your Referral Link</h3>
<div class="linkbox">
<span id="refLink">opay.ng/ref/vikool makama</span>
<button class="copy" onclick="copyLink()">Copy</button>
</div>
<div class="toast" id="toast">Referral text copied!</div>
<button class="share" onclick="shareLink()">Share Referral Link</button>
</section>

<section class="steps">
<h3>How It Works</h3>
<div class="step"><span class="number">1</span><span>Copy your referral link.</span></div>
<div class="step"><span class="number">2</span><span>Share it with friends and contacts.</span></div>
<div class="step"><span class="number">3</span><span>In this demo, the advertised ₦5,600 reward is illustrative only.</span></div>
</section>

<p class="disclaimer">
DEMO FEATURE ONLY. This is not an official OPay referral programme.
The referral text is an example and does not track registrations.
No real ₦5,600 reward or payment is issued.
OPay Pro Demo is a fictional demonstration platform.
</p>
</main>
<script>
function copyLink(){
 const text=document.getElementById('refLink').textContent;
 if(navigator.clipboard && window.isSecureContext){
  navigator.clipboard.writeText(text).then(showCopied).catch(fallbackCopy);
 }else{fallbackCopy();}
 function fallbackCopy(){
  const box=document.createElement('textarea');
  box.value=text;document.body.appendChild(box);
  box.select();document.execCommand('copy');box.remove();showCopied();
 }
}
function showCopied(){
 const t=document.getElementById('toast');
 t.style.display='block';
}
function shareLink(){
 const text='Invite Friends & Earn ₦5,600! Join using my referral link: '+document.getElementById('refLink').textContent;
 const url='https://wa.me/?text='+encodeURIComponent(text);
 window.open(url,'_blank');
}
</script>
</body>
</html>'''

Path("templates/invite.html").write_text(page)
app.write_text(code)
dash.write_text(html)

print("Invitation page installed and dashboard button connected.")
