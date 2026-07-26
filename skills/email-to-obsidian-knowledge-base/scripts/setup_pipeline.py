#!/usr/bin/env python3
"""Create a local configuration for the email-to-Obsidian pipeline."""

from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path

from run_pipeline import DEFAULT_CONFIG


def _default_config_path() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local")) / "EmailToObsidian"
    return root / "pipeline.config.json"


def _ask(label: str, supplied: str | None, default: Path | None = None) -> Path:
    if supplied:
        return Path(supplied).expanduser()
    hint = f" [{default}]" if default else ""
    value = input(f"{label}{hint}: ").strip()
    if value:
        return Path(value).expanduser()
    if default:
        return default
    raise ValueError(f"{label} is required")


def main() -> int:
    parser = argparse.ArgumentParser(description="Interactively configure the email-to-Obsidian pipeline.")
    parser.add_argument("--config", type=Path, default=_default_config_path(), help="Local configuration file path")
    parser.add_argument("--input", help="EML export directory")
    parser.add_argument("--vault", help="Existing Obsidian vault directory")
    parser.add_argument("--state", help="SQLite state database path")
    parser.add_argument("--non-interactive", action="store_true", help="Require all paths as arguments")
    parser.add_argument("--force", action="store_true", help="Replace an existing configuration file")
    args = parser.parse_args()

    if args.config.exists() and not args.force:
        parser.error(f"Configuration already exists: {args.config}. Use --force to replace it.")
    if args.non_interactive and not (args.input and args.vault and args.state):
        parser.error("--non-interactive requires --input, --vault, and --state")

    try:
        eml_input = _ask("EML export directory", args.input)
        vault = _ask("Existing Obsidian vault directory", args.vault)
        state_default = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "EmailToObsidian" / "email-state.sqlite"
        state = _ask("Local SQLite state database", args.state, state_default)
    except ValueError as exc:
        parser.error(str(exc))

    if not eml_input.is_dir():
        parser.error(f"EML export directory does not exist: {eml_input}")
    if not vault.is_dir():
        parser.error(f"Obsidian vault directory does not exist: {vault}")

    config = copy.deepcopy(DEFAULT_CONFIG)
    config["paths"] = {
        "eml_input": str(eml_input),
        "obsidian_vault": str(vault),
        "state_database": str(state),
    }
    args.config.parent.mkdir(parents=True, exist_ok=True)
    args.config.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote local configuration: {args.config}")
    print("Obsidian layout: 10 Projects/<project>/ and 90 Attachments/Email/")
    print(f"Next: python scripts/run_pipeline.py --config \"{args.config}\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
