"""Check the complete patch lifecycle on an unmodified, disposable source checkout."""
from pathlib import Path
import subprocess
import sys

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
subprocess.run(
    ["node", str(script.parent / "tests/probe.mjs"), str(root)], check=True, timeout=30
)
run("restore")
run("check")
