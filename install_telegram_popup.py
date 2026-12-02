from pathlib import Path
from datetime import datetime
import shutil

dashboard = Path("templates/dashboard.html")

if not dashboard.exists():
    raise SystemExit("ERROR: templates/dashboard.html was not found.")

content = dashboard.read_text()

marker = "OPAY_TELEGRAM_ANNOUNCEMENT"

if marker in content:
    print("Telegram announcement is already installed.")
    raise SystemExit(0)

backup = dashboard.with_name(
    "dashboard.html.backup_telegram_" + datetime.now().strftime("%Y%m%d_%H%M%S")
)
shutil.copy2(dashboard, backup)

popup = """
<!-- OPAY_TELEGRAM_ANNOUNCEMENT -->
<style>
#opayTelegramOverlay {
    display:none;
    position:fixed;
    inset:0;
    z-index:99999;
    background:rgba(0,0,0,.72);
    align-items:center;
    justify-content:center;
    padding:18px;
}
#opayTelegramBox {
    width:100%;
    max-width:420px;
    background:#fff;
    color:#20252b;
    border-radius:20px;
    padding:25px 20px;
    box-shadow:0 15px 55px rgba(0,0,0,.3);
    font-family:Arial,sans-serif;
    text-align:center;
    animation:opayPop .25s ease-out;
}
@keyframes opayPop {
    from {transform:scale(.88);opacity:0}
    to {transform:scale(1);opacity:1}
}
#opayTelegramBox h2 {
    color:#087b45;
    font-size:21px;
    line-height:1.35;
    margin:5px 0 14px;
}
#opayTelegramBox p {
    font-size:15px;
    line-height:1.65;
    margin:8px 0;
}
.opayTelegramButtons {
    display:flex;
    gap:10px;
    margin-top:20px;
}
.opayTelegramButtons button,
.opayTelegramButtons a {
    flex:1;
    border:0;
    border-radius:12px;
    padding:13px 8px;
    font-size:15px;
    font-weight:bold;
    text-decoration:none;
    cursor:pointer;
}
.opayTelegramCancel {
    background:#edf0f2;
    color:#333;
}
.opayTelegramJoin {
    background:#087b45;
    color:white;
}
.opayTelegramOkay {
    display:block;
    width:100%;
    margin-top:10px;
    background:#e5f5ec;
    color:#087b45;
    border:0;
    border-radius:12px;
    padding:13px;
    font-weight:bold;
    font-size:15px;
    cursor:pointer;
}
</style>

<div id="opayTelegramOverlay" role="dialog" aria-modal="true"
     aria-labelledby="opayTelegramTitle">
    <div id="opayTelegramBox">
        <div style="font-size:38px">🚀💰</div>
        <h2 id="opayTelegramTitle">
            JOIN THE OPAY PRO BIG MONEY-MAKING FAMILY ON TELEGRAM!
        </h2>
        <p>Looking for opportunities to grow and make money? You're in the right place!</p>
        <p>Join our Telegram channel today and become part of the family. 🔥</p>
        <p>👇 Click the link below to join now!</p>
        <p><strong>Let's grow together!</strong></p>

        <div class="opayTelegramButtons">
            <button class="opayTelegramCancel" type="button"
                    onclick="closeOpayTelegram()">Cancel</button>
            <a class="opayTelegramJoin"
               href="https://t.me/Nobelvest"
               target="_blank" rel="noopener noreferrer"
               onclick="closeOpayTelegram()">Join</a>
        </div>
        <button class="opayTelegramOkay" type="button"
                onclick="closeOpayTelegram()">Okay</button>
    </div>
</div>

<script>
(function () {
    function showOpayTelegram() {
        if (!sessionStorage.getItem("opayTelegramAnnouncementSeen")) {
            document.getElementById("opayTelegramOverlay").style.display = "flex";
        }
    }

    window.closeOpayTelegram = function () {
        document.getElementById("opayTelegramOverlay").style.display = "none";
        sessionStorage.setItem("opayTelegramAnnouncementSeen", "yes");
    };

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", showOpayTelegram);
    } else {
        showOpayTelegram();
    }
})();
</script>
<!-- END OPAY_TELEGRAM_ANNOUNCEMENT -->
"""

if "</body>" in content.lower():
    import re
    content = re.sub(r"</body\s*>", popup + "\n</body>", content, count=1, flags=re.I)
else:
    content += popup

dashboard.write_text(content)
print("SUCCESS: Telegram announcement popup installed.")
print("Backup saved to:", backup)
