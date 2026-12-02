from pathlib import Path
import re

p = Path("templates/dashboard.html")

if not p.exists():
    raise SystemExit("dashboard.html was not found.")

html = p.read_text()

Path("backup").mkdir(exist_ok=True)
Path("backup/dashboard.html.before_history").write_text(html)

# Connect existing Transaction or History links.
pattern = re.compile(
    r'<a\b([^>]*?)href=["\'][^"\']*["\']([^>]*)>(.*?)</a>',
    re.I | re.S
)

def fix_link(match):
    before, after, content = match.groups()
    if re.search(r'history|transaction', content, re.I):
        return f'<a{before}href="/history"{after}>{content}</a>'
    return match.group(0)

updated = pattern.sub(fix_link, html)

# Add a visible history button if the dashboard has no history link.
if not re.search(r'href=["\']/history["\']', updated, re.I):
    button = """
    <a href="/history" style="
      display:block;
      margin:18px 0;
      padding:17px 20px;
      background:#ffffff;
      color:#08a77a;
      border-radius:15px;
      text-decoration:none;
      font-weight:bold;
      box-shadow:0 2px 12px #00000008;">
      ↗ &nbsp; Transaction History
      <span style="float:right">›</span>
    </a>
    """
    updated = updated.replace("</body>", button + "\n</body>")

p.write_text(updated)
print("Dashboard transaction history connected successfully.")
