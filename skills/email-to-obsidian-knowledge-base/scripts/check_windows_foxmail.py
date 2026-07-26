#!/usr/bin/env python3
"""Report prerequisites for the optional Windows/Foxmail export module."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from pathlib import Path


def _foxmail_candidates() -> list[Path]:
    roots = [
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
        os.environ.get("LOCALAPPDATA"),
    ]
    candidates: list[Path] = []
    for root in filter(None, roots):
        base = Path(root)
        candidates.extend(
            [
                base / "Foxmail 7.2" / "Foxmail.exe",
                base / "Foxmail" / "Foxmail.exe",
            ]
        )
    return candidates


def main() -> int:
    parser = argparse.ArgumentParser(description="Check requirements for Foxmail UI export.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable output.")
    parser.add_argument("--foxmail-path", type=Path, help="Optional Foxmail.exe path for nonstandard installations.")
    args = parser.parse_args()

    is_windows = platform.system() == "Windows"
    try:
        import pywinauto  # noqa: F401

        pywinauto_installed = True
    except ImportError:
        pywinauto_installed = False

    foxmail_paths = [str(path) for path in _foxmail_candidates() if path.is_file()]
    if args.foxmail_path:
        if args.foxmail_path.is_file():
            foxmail_paths.append(str(args.foxmail_path))
        else:
            foxmail_paths.append(f"MISSING: {args.foxmail_path}")
    valid_foxmail_paths = [path for path in foxmail_paths if not path.startswith("MISSING: ")]
    report = {
        "windows": is_windows,
        "python": sys.version.split()[0],
        "pywinauto_installed": pywinauto_installed,
        "foxmail_paths_found": valid_foxmail_paths,
        "automation_dependency_ready": is_windows and pywinauto_installed,
        "ready_for_ui_export": is_windows and pywinauto_installed and bool(valid_foxmail_paths),
        "next_steps": [],
    }
    if not is_windows:
        report["next_steps"].append("Run Foxmail UI export only on Windows.")
    if not pywinauto_installed:
        report["next_steps"].append("Run: python -m pip install pywinauto")
    if args.foxmail_path and not args.foxmail_path.is_file():
        report["next_steps"].append(f"Verify the supplied Foxmail path: {args.foxmail_path}")
    elif not valid_foxmail_paths:
        report["next_steps"].append("Open Foxmail manually or verify its nonstandard installation path.")
    if report["automation_dependency_ready"]:
        report["next_steps"].append("Open Foxmail, select one source folder, then run: python scripts/export_foxmail_folder.py --inspect")

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Windows: {'yes' if is_windows else 'no'}")
        print(f"Python: {report['python']}")
        print(f"pywinauto: {'installed' if pywinauto_installed else 'missing'}")
        print(f"Foxmail paths found: {len(valid_foxmail_paths)}")
        for step in report["next_steps"]:
            print(f"Next: {step}")
    return 0 if report["automation_dependency_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
