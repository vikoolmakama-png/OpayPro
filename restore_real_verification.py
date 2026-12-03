from pathlib import Path

app = Path("app.py")
backup = Path("app.py.sqlite_backup")

current = app.read_text()
original = backup.read_text()

def extract_route(source, start_marker, end_marker):
    start = source.index(start_marker)
    end = source.index(end_marker, start)
    return source[start:end]

banks = extract_route(
    original,
    '@app.route("/api/banks")',
    '@app.route("/api/account-name"'
)

account = extract_route(
    original,
    '@app.route("/api/account-name", methods=["POST"])',
    '@app.route("/transfer/bank/amount"'
)

start = current.index('@app.route("/api/banks")')
end = current.index('@app.route("/transfer/bank/amount"', start)

current = current[:start] + banks + account + current[end:]

app.write_text(current)
print("Restored genuine Monnify bank listing and account-name verification.")
