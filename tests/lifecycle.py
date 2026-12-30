"""Check the complete patch lifecycle on an unmodified, disposable source checkout."""
from pathlib import Path
import subprocess
import sys
import re

root = Path(sys.argv[1]).resolve()
script = Path(__file__).resolve().parents[1] / "quota.py"


def run(action, *, rejected=False):
    result = subprocess.run(
        [sys.executable, "-B", str(script), action, str(root)],
        capture_output=True, text=True, timeout=120,
    )
    if rejected:
        if not result.returncode or "Unexpected file state" not in result.stderr:
            raise RuntimeError(result.stderr or "Expected the guard to reject this action.")
        print(action, "rejected as expected")
    elif result.returncode:
        raise RuntimeError(result.stderr)
    else:
        print(result.stdout.strip())


for doc in ("README.md", "README.ja.md", "assets/header.svg"):
    if re.search(r"\d+%\s*(?:left|残り)|残り\s*\d+%|!\[|<image\b", (script.parent / doc).read_text(encoding="utf8")):
        raise RuntimeError(f"Review quota content in {doc}")
for folder, allowed in (("assets", {"header.svg"}), ("tests", {"lifecycle.py"})):
    if {p.name for p in (script.parent / folder).iterdir() if p.is_file()} != allowed:
        raise RuntimeError(f"Review new files in {folder}")
run("check")
run("apply")
run("apply", rejected=True)
source = root / "apps/server/src/provider/Drivers/zaiQuota.ts"
initial = source.read_bytes()
try:
    source.write_bytes(initial + b"\n")
    run("restore", rejected=True)
finally:
    source.write_bytes(initial)
run("restore")
run("check")
if re.findall(rb'"(zai_v4_[^"]+)"', initial) != [b"zai_v4_5h", b"zai_v4_mcp"]:
    raise RuntimeError("Unexpected quota window definitions")
javascript = subprocess.run(
    ["node", "-e", "process.stdout.write(require('node:module').stripTypeScriptTypes(require('node:fs').readFileSync(0,'utf8')))"],
    input=initial, stdout=subprocess.PIPE, check=True, timeout=30,
).stdout
subprocess.run(["node", "--input-type=module", "--check"], input=javascript, check=True, timeout=30)
print("Quota module syntax and window IDs verified")
