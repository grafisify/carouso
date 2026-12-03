#!/usr/bin/env python3
"""
test_design_gates.py: proves the checkers still catch what they are meant to catch.

Renders tests/fixtures/bad-carousel, where every slide breaks design rules on
purpose, and expects the render to fail on each design gate. Then runs the
static carousel check on the same folder and expects the variety and
provenance rules to fail. Exit 1 when a gate stays silent.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests/fixtures/bad-carousel"
EXPECT_RENDER = ["[contrast]", "[safe-zone]", "[collision]", "[hierarchy]", "[copy]",
                 "[photo]", "[color]", "[fonts]", "em dash", "banned phrase", "busy photo",
                 'banned phrase "yuk"', 'banned phrase "simak"', "bukan hanya X, tetapi juga Y",
                 "large use needs"]
EXPECT_STATIC = ["share pattern", "not logged in provenance.log"]


def main() -> int:
    missing = []
    with tempfile.TemporaryDirectory() as out:
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts/render_carousel.py"), "--html", str(FIXTURE / "index.html"),
             "--out", out, "--slides", "5", "--check-fonts", "Baloo 2,Quicksand"],
            capture_output=True, text=True)
    log = r.stdout + r.stderr
    if r.returncode == 0:
        missing.append("render passed, expected a failure")
    missing += [f"render gate silent: {e}" for e in EXPECT_RENDER if e not in log]

    sys.path.insert(0, str(ROOT / "scripts"))
    import check_templates
    errs = " | ".join(check_templates.check_carousel(FIXTURE))
    missing += [f"static check silent: {e}" for e in EXPECT_STATIC if e not in errs]

    if missing:
        print(log)
        print("static check said: " + errs)
        for m in missing:
            print("FAILED: " + m)
        return 1
    print(f"OK: every design gate fired on the fixture ({len(EXPECT_RENDER)} render, {len(EXPECT_STATIC)} static)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
