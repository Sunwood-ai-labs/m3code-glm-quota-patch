"""Apply or reverse the pinned M3 Code quota patch in a dedicated checkout."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess

BASE = "b04a1049af3a1d33ac37f7da6d01d90894575278"
PATCH = Path(__file__).resolve().with_name("glm.patch")


def run(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=90)
    if result.returncode:
        raise SystemExit(result.stderr.decode(errors="replace").strip() or "Git check failed")
    return result.stdout.decode(errors="replace").strip()


def verify(root, applied):
    if Path(run(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise SystemExit("Pass the root of the M3 Code checkout.")
    if run(root, "rev-parse", "HEAD") != BASE:
        raise SystemExit(f"Expected M3 Code at {BASE}.")
    if run(root, "diff", "--cached", "--name-only"):
        raise SystemExit("The index contains staged changes.")
    entries = re.findall(
        r"^diff --git a/(\S+) b/\1\n(?:new file mode 100644\n)?index ([0-9a-f]{40})\.\.([0-9a-f]{40})",
        PATCH.read_text(encoding="utf-8"), re.M,
    )
    if len(entries) != 6:
        raise SystemExit("Unexpected patch contents.")
    for name, before, after in entries:
        path = root / name
        if path.is_symlink() or path.resolve() != path:
            raise SystemExit(f"Unexpected link at {name}")
        expected = after if applied else before
        if expected == "0" * 40:
            if path.exists():
                raise SystemExit(f"Already applied or occupied: {name}")
        elif not path.is_file() or run(root, "hash-object", "--", name) != expected:
            raise SystemExit(f"Unexpected file state: {name}")
    if not applied and run(root, "status", "--porcelain", "--untracked-files=normal"):
        raise SystemExit("Use a clean checkout.")
    run(root, "apply", "--check", *(["--reverse"] if applied else []), str(PATCH))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "apply", "restore"])
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    root = args.checkout.resolve(strict=True)
    reverse = args.action == "restore"
    verify(root, reverse)
    if args.action != "check":
        run(root, "apply", *(["--reverse"] if reverse else []), str(PATCH))
        verify(root, not reverse)
    print(args.action, "OK", BASE, hashlib.sha256(PATCH.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
