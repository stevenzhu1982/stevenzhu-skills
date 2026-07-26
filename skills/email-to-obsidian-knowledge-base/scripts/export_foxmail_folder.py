#!/usr/bin/env python3
"""Safely open or submit Foxmail's EML export dialog on Windows.

The caller must select the source folder in Foxmail before running this script.
No coordinate clicks, sending, deletion, or synchronization actions are used.
"""

from __future__ import annotations

import argparse
import platform
import re
import sys
import time
from pathlib import Path
from typing import Any


FOXMAIL_TITLE = re.compile(r".*foxmail.*", re.IGNORECASE)
EXPORT_TITLE = re.compile(r"^\s*(?:导出邮件|export emails?)(?:\s*(?:…|\.\.\.))?(?:\s*\(&.\))?\s*$", re.IGNORECASE)
FOLDER_DIALOG_TITLE = re.compile(r".*(导出|export|选择文件夹|浏览文件夹|browse for folder|select folder).*", re.IGNORECASE)
CONFIRM_TITLE = re.compile(r"^(确定|导出|保存|选择文件夹|ok|export|save|select folder)$", re.IGNORECASE)


def _load_desktop() -> Any:
    if platform.system() != "Windows":
        raise RuntimeError("Foxmail UI export is supported only on Windows.")
    try:
        from pywinauto import Desktop
    except ImportError as exc:
        raise RuntimeError("Install the optional dependency first: python -m pip install pywinauto") from exc
    return Desktop(backend="uia")


def _visible_windows(desktop: Any) -> list[Any]:
    return [window for window in desktop.windows() if window.is_visible()]


def _foxmail_window(desktop: Any) -> Any:
    matches = [window for window in _visible_windows(desktop) if FOXMAIL_TITLE.fullmatch(window.window_text() or "")]
    if not matches:
        raise RuntimeError("No visible Foxmail window found. Open Foxmail and select the source folder first.")
    if len(matches) > 1:
        raise RuntimeError("Multiple Foxmail windows found. Keep only the target Foxmail window visible and retry.")
    return matches[0]


def _find_descendant(root: Any, pattern: re.Pattern[str], control_type: str | None = None) -> Any | None:
    for control in root.descendants(control_type=control_type):
        title = control.window_text() or ""
        if pattern.fullmatch(title):
            return control
    return None


def _open_export_dialog(desktop: Any, timeout: float) -> Any:
    main = _foxmail_window(desktop)
    main.set_focus()
    main.type_keys("^a")
    main.type_keys("+{F10}")

    deadline = time.monotonic() + timeout
    export_item = None
    while time.monotonic() < deadline:
        for window in _visible_windows(desktop):
            export_item = _find_descendant(window, EXPORT_TITLE, "MenuItem")
            if export_item:
                break
        if export_item:
            break
        time.sleep(0.2)
    if not export_item:
        raise RuntimeError("Could not identify the '导出邮件' / 'Export Emails' menu item. Export manually instead.")

    export_item.click_input()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for window in _visible_windows(desktop):
            if window.handle != main.handle and FOLDER_DIALOG_TITLE.fullmatch(window.window_text() or ""):
                return window
        time.sleep(0.2)
    raise RuntimeError("The export folder dialog did not appear. No export was submitted.")


def _set_output_path(dialog: Any, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    candidates = dialog.descendants(control_type="Edit") + dialog.descendants(control_type="ComboBox")
    for candidate in candidates:
        try:
            candidate.set_edit_text(str(output))
            return
        except (AttributeError, RuntimeError):
            continue
    raise RuntimeError("Could not find a writable folder-path field. Select the folder manually in the dialog.")


def _submit(dialog: Any) -> None:
    button = _find_descendant(dialog, CONFIRM_TITLE, "Button")
    if not button:
        raise RuntimeError("Could not find a confirm button. Review and submit the export manually.")
    button.click_input()


def _inspect(desktop: Any) -> None:
    windows = _visible_windows(desktop)
    print("Visible windows:")
    for window in windows:
        print(f"- {window.window_text()!r}")
    main = _foxmail_window(desktop)
    print(f"Foxmail window detected: {main.window_text()!r}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Open or submit Foxmail's selected-folder EML export dialog.")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--inspect", action="store_true", help="List visible windows and verify exactly one Foxmail window.")
    action.add_argument("--open-dialog", action="store_true", help="Open the export dialog without submitting it.")
    action.add_argument("--confirm-export", action="store_true", help="Set --output and submit the export dialog.")
    parser.add_argument("--output", type=Path, help="Existing or new EML export directory; required with --confirm-export.")
    parser.add_argument("--timeout", type=float, default=10.0, help="UI discovery timeout in seconds.")
    args = parser.parse_args()

    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if args.confirm_export and not args.output:
        parser.error("--output is required with --confirm-export")
    if args.output and not args.confirm_export:
        parser.error("--output is valid only with --confirm-export")

    try:
        desktop = _load_desktop()
        if args.inspect:
            _inspect(desktop)
            return 0

        dialog = _open_export_dialog(desktop, args.timeout)
        if args.open_dialog:
            print("Foxmail export dialog opened. Review the source folder and complete export manually.")
            return 0

        _set_output_path(dialog, args.output)
        _submit(dialog)
        print(f"Submitted Foxmail export to: {args.output}")
        return 0
    except RuntimeError as exc:
        print(f"Stopped without completing export: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
