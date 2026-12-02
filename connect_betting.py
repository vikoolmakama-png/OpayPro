from pathlib import Path
import re

p = Path("templates/dashboard.html")
s = p.read_text()

if 'href="/betting"' in s:
    print("Betting button is already connected.")
else:
    # Find the dashboard service containing the word Betting.
    pattern = r'<div\b[^>]*class=["\'][^"\']*service[^"\']*["\'][^>]*>.*?Betting.*?</div>'
    match = re.search(pattern, s, re.I | re.S)

    if not match:
        # Also support a service tile with nested div elements.
        start = s.lower().find("betting")
        if start == -1:
            raise SystemExit("Betting tile text was not found in dashboard.html.")

        opening = s.rfind('<div', 0, start)
        closing = s.find('</div>', start)
        if opening == -1 or closing == -1:
            raise SystemExit("Could not locate Betting tile safely.")

        end = closing + len('</div>')
        tile = s[opening:end]
    else:
        tile = match.group(0)
        opening = match.start()
        end = match.end()

    if tile.lstrip().startswith('<a'):
        print("Betting tile is already a link.")
    else:
        inner = tile[tile.find(">")+1:tile.rfind("</div>")]
        linked = '<a href="/betting" class="service" style="text-decoration:none;color:inherit">' + inner + '</a>'
        s = s[:opening] + linked + s[end:]
        p.write_text(s)
        print("SUCCESS: Betting dashboard button connected to /betting")
