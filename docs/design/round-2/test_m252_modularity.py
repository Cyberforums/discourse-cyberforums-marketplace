#!/usr/bin/env python3
"""Wave 56 M-252 modularity verification for discourse-cyberforums-marketplace."""
from __future__ import annotations

import importlib
import py_compile
import sys
from pathlib import Path

ROUND2_DIR = Path(__file__).resolve().parent
REPO_ROOT = ROUND2_DIR.parents[2]

passed = 0
failed = 0


def check(cond: bool, msg: str) -> None:
    global passed, failed
    if cond:
        print(f"[PASS] {msg}")
        passed += 1
    else:
        print(f"[FAIL] {msg}")
        failed += 1


def main() -> int:
    entry = ROUND2_DIR / "build_previews.py"
    lib_dir = ROUND2_DIR / "preview_lib"
    check(entry.is_file(), "docs/design/round-2/build_previews.py exists")
    check(lib_dir.is_dir(), "docs/design/round-2/preview_lib/ exists")

    entry_lines = len(entry.read_text(encoding="utf-8").splitlines())
    check(entry_lines <= 350, f"build_previews.py line count ({entry_lines}) <= 350")

    lib_files = sorted(lib_dir.glob("*.py"))
    check(len(lib_files) >= 5, f"preview_lib/*.py count ({len(lib_files)}) >= 5")
    for path in lib_files:
        rel = path.relative_to(REPO_ROOT)
        lines = len(path.read_text(encoding="utf-8").splitlines())
        check(lines <= 450, f"{rel} line count ({lines}) <= 450")

    # py_compile all .py files under docs/design/round-2/
    for path in sorted(ROUND2_DIR.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(REPO_ROOT)
        try:
            py_compile.compile(str(path), doraise=True)
            check(True, f"py_compile {rel}")
        except py_compile.PyCompileError as exc:
            check(False, f"py_compile {rel}: {exc}")

    # Repo-wide <=500L check on non-test .py/.js/.rb files
    for ext in ("*.py", "*.js", "*.rb"):
        for path in sorted(REPO_ROOT.rglob(ext)):
            if any(part in (".git", "node_modules", "__pycache__", "spec", "test", "tests") for part in path.parts):
                continue
            if path.name.startswith("test_"):
                continue
            rel = path.relative_to(REPO_ROOT)
            lines = len(path.read_text(encoding="utf-8").splitlines())
            check(lines <= 500, f"{rel} line count ({lines}) <= 500")

    # Import checks
    if str(ROUND2_DIR) not in sys.path:
        sys.path.insert(0, str(ROUND2_DIR))
    mod = importlib.import_module("build_previews")
    lib_mod = importlib.import_module("preview_lib")
    for sym in ("HERE", "page", "widget", "merchant", "parts1", "parts2", "parts3", "topic_qa", "screen_merchant_qr"):
        check(hasattr(mod, sym), f"build_previews.{sym} exported")
    for sym in ("uid", "order_card", "widget", "merchant", "screen_offline", "topic_product"):
        check(hasattr(lib_mod, sym), f"preview_lib.{sym} exported")

    print(f"\nSummary: {passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
