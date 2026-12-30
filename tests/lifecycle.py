"""Check the complete patch lifecycle on an unmodified, disposable source checkout."""
from pathlib import Path
import subprocess
import sys
import re
import hashlib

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


captures = {
    "assets/glm-desktop.png": "57e34feb9156feebcb1d390f2a3d8caa127ffd7dbd17395ff7d4c0422938cb75",
    "assets/glm-mobile.png": "ce5549091ba916521deecb616dc524bdc7b0d8fc25910649b1cfc3512b257aae",
}
for path, digest in captures.items():
    if hashlib.sha256((script.parent / path).read_bytes()).hexdigest() != digest:
        raise RuntimeError(f"Unreviewed capture: {path}")
for name in ("README.md", "README.ja.md"):
    text = (script.parent / name).read_text(encoding="utf8")
    if any(text.count(f'<img src="{path}"') != 1 for path in captures):
        raise RuntimeError(f"Missing or repeated capture in {name}")
for doc in ("README.md", "README.ja.md", "assets/header.svg"):
    if re.search(r"\d+%\s*(?:left|残り)|残り\s*\d+%|!\[|<image\b", (script.parent / doc).read_text(encoding="utf8")):
        raise RuntimeError(f"Review quota content in {doc}")
for folder, allowed in (("assets", {"header.svg", "glm-desktop.png", "glm-mobile.png"}), ("tests", {"lifecycle.py"})):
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
