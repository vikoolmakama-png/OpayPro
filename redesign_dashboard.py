from pathlib import Path

page = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPay Pro | Dashboard</title>

<style>
*{box-sizing:border-box}
body{
 margin:0;
 background:#080d0b;
 color:#fff;
 font-family:Arial,Helvetica,sans-serif;
 padding-bottom:95px;
}
a{text-decoration:none;color:inherit}
.container{max-width:650px;margin:auto;padding:20px 18px}
.header{
 display:flex;justify-content:space-between;
 align-items:center;margin-bottom:25px;
}
.logo{font-size:27px;font-weight:900;letter-spacing:-1px}
.logo span{color:#08db83}
.logo small{display:block;font-size:9px;letter-spacing:3px;color:#aaa;margin-top:3px}
.avatar{
 width:44px;height:44px;border-radius:50%;
 background:#102c20;border:1px solid #16c879;
 display:grid;place-items:center;font-size:23px;
}
.greeting{color:#aaa;font-size:14px;margin-bottom:7px}
h2{font-size:24px;margin:0 0 20px}
.balance-card{
 position:relative;overflow:hidden;
 background:linear-gradient(135deg,#073b26,#087b49 65%,#08a66b);
 border-radius:25px;padding:25px 23px;
 box-shadow:0 12px 35px #00b96b24;
}
.balance-card:after{
 content:"";position:absolute;width:190px;height:190px;
 border:1px solid #ffffff18;border-radius:50%;
 right:-65px;top:-75px;
 box-shadow:0 0 0 25px #ffffff08,0 0 0 50px #ffffff05;
}
.balance-label{font-size:13px;color:#d0f4df}
.balance{font-size:35px;font-weight:800;margin:13px 0}
.balance-actions{display:flex;gap:12px;margin-top:20px}
.balance-actions a{
 flex:1;text-align:center;padding:13px 8px;
 border-radius:13px;background:#ffffff19;
 border:1px solid #ffffff35;font-weight:bold;font-size:13px;
}
.section-title{
 display:flex;justify-content:space-between;
 align-items:center;margin:30px 2px 15px;
}
.section-title h3{font-size:18px;margin:0}
.section-title a{font-size:12px;color:#18d889}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:13px}
.action-card{
 min-height:145px;padding:19px;border-radius:20px;
 background:#111a15;border:1px solid #1b3025;
 transition:.2s;
}
.action-card:active{transform:scale(.97)}
.icon{
 width:49px;height:49px;border-radius:15px;
 display:grid;place-items:center;font-size:26px;
 background:#123b28;margin-bottom:15px;
}
.action-card h4{font-size:16px;margin:0 0 7px}
.action-card p{font-size:12px;color:#999;margin:0;line-height:1.5}
.reward .icon{background:#332714}
.transfer .icon{background:#10372d}
.account .icon{background:#202b35}
.history .icon{background:#29213c}
.wide{
 margin-top:15px;padding:19px;border-radius:19px;
 background:#111a15;border:1px solid #1b3025;
}
.wide h3{margin:0 0 8px;font-size:17px}
.wide p{font-size:13px;color:#999;line-height:1.5;margin:0}
.reward-badge{
 display:inline-block;background:#173c29;color:#48e79b;
 padding:7px 12px;border-radius:20px;font-size:11px;
 margin-top:13px;
}
.bottom{
 position:fixed;bottom:0;left:0;right:0;
 background:#0c120f;border-top:1px solid #1d2c23;
 display:flex;justify-content:space-around;
 padding:12px 5px calc(12px + env(safe-area-inset-bottom));
 z-index:10;
}
.bottom a{
 text-align:center;color:#888;font-size:11px;
 min-width:65px;
}
.bottom .nav-icon{display:block;font-size:22px;margin-bottom:5px}
.bottom a.active{color:#18d889}
.footer{text-align:center;color:#606b64;font-size:10px;margin:30px 0 5px}
@media(max-width:370px){
 .balance{font-size:29px}
 .action-card{padding:15px}
}
</style>
</head>

<body>
<div class="container">

<header class="header">
 <div class="logo"><span>O</span>Pay Pro
  <small>DEMO WALLET</small>
 </div>
 <a href="#me" class="avatar">👤</a>
</header>

<div class="greeting">Welcome back 👋</div>
<h2>{{ user.fullname }}</h2>

<section class="balance-card">
 <div class="balance-label">💚 Total Demo Wallet Balance</div>
 <div class="balance">₦{{ '{:,.2f}'.format(user.balance or 0) }}</div>
 <div class="balance-label">Your simulated wallet balance</div>
 <div class="balance-actions">
  <a href="/transfer/bank">💳 Transfer</a>
  <a href="/history">📜 History</a>
 </div>
</section>

<div class="section-title">
 <h3>Quick Access ⚡</h3>
</div>

<div class="grid">

<a href="#rewards" class="action-card reward">
 <div class="icon">🎁</div>
 <h4>Rewards</h4>
 <p>Discover rewards and demo bonuses.</p>
</a>

<a href="/transfer/bank" class="action-card transfer">
 <div class="icon">💳</div>
 <h4>Transfer</h4>
 <p>Verify a bank account and make a demo transfer.</p>
</a>

<a href="/history" class="action-card history">
 <div class="icon">📜</div>
 <h4>Transactions</h4>
 <p>View your approved demo transactions and receipts.</p>
</a>

<a href="#me" class="action-card account">
 <div class="icon">👤</div>
 <h4>My Account</h4>
 <p>View your demo account information.</p>
</a>

</div>

<section class="wide" id="rewards">
 <h3>🎁 Rewards Centre</h3>
 <p>Your rewards area is ready for future demo reward features.</p>
 <span class="reward-badge">✨ REWARDS COMING SOON</span>
</section>

<section class="wide" id="me">
 <h3>👤 My Account</h3>
 <p>Account holder: {{ user.fullname }}</p>
 <p>Account number: {{ user.account_number }}</p>
 <p>Phone: {{ user.phone }}</p>
 <p style="margin-top:12px"><a href="/logout" style="color:#19d889">↪ Sign Out</a></p>
</section>

<div class="footer">
 OPay Pro Demo · Simulated wallet only · No real money transfers
</div>

</div>

<nav class="bottom">
 <a href="/dashboard" class="active">
  <span class="nav-icon">⌂</span>Home
 </a>
 <a href="#rewards">
  <span class="nav-icon">🎁</span>Rewards
 </a>
 <a href="/transfer/bank">
  <span class="nav-icon">💳</span>Transfer
 </a>
 <a href="/history">
  <span class="nav-icon">📜</span>History
 </a>
 <a href="#me">
  <span class="nav-icon">👤</span>Me
 </a>
</nav>

</body>
</html>
'''

Path("templates/dashboard.html").write_text(page)
print("Premium black and green dashboard installed successfully.")
