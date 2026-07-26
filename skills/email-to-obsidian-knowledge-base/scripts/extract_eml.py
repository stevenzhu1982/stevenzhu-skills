#!/usr/bin/env python3
"""Normalize EML exports into JSON without an LLM or external packages."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from datetime import UTC, datetime
from email import policy
from email.header import decode_header, make_header
from email.parser import BytesParser
from html.parser import HTMLParser
from pathlib import Path


class _HtmlTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _decode_header(value: str | None) -> str:
    if not value:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except (UnicodeError, ValueError):
        return value


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _clean_text(value: str) -> str:
    return re.sub(r"[ \t]+", " ", value).strip()


def _html_to_text(value: str) -> str:
    parser = _HtmlTextExtractor()
    parser.feed(value)
    return _clean_text(" ".join(parser.parts))


def _safe_filename(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    return name or "unnamed-attachment"


def _extract_message(path: Path, attachment_dir: Path | None, max_body_chars: int) -> dict[str, object]:
    raw = path.read_bytes()
    message = BytesParser(policy=policy.default).parsebytes(raw)
    plain_parts: list[str] = []
    html_parts: list[str] = []
    attachments: list[dict[str, object]] = []

    for part in message.walk():
        filename = _decode_header(part.get_filename())
        disposition = part.get_content_disposition()
        content_type = part.get_content_type()
        payload = part.get_payload(decode=True) or b""

        if filename or disposition == "attachment":
            attachment: dict[str, object] = {
                "name": filename or "unnamed-attachment",
                "content_type": content_type,
                "size": len(payload),
                "sha256": _sha256(payload),
            }
            if attachment_dir and payload:
                attachment_dir.mkdir(parents=True, exist_ok=True)
                saved_name = f"{attachment['sha256'][:12]}-{_safe_filename(str(attachment['name']))}"
                destination = attachment_dir / saved_name
                if not destination.exists():
                    destination.write_bytes(payload)
                attachment["copied_to"] = str(destination)
            attachments.append(attachment)
            continue

        if content_type == "text/plain":
            try:
                plain_parts.append(part.get_content())
            except (LookupError, UnicodeError):
                pass
        elif content_type == "text/html":
            try:
                html_parts.append(_html_to_text(part.get_content()))
            except (LookupError, UnicodeError):
                pass

    body = "\n".join(plain_parts) if plain_parts else "\n".join(html_parts)
    body = body[:max_body_chars]
    return {
        "source_path": str(path),
        "file_sha256": _sha256(raw),
        "message_id": _decode_header(message.get("Message-ID")),
        "in_reply_to": _decode_header(message.get("In-Reply-To")),
        "references": _decode_header(message.get("References")),
        "date": _decode_header(message.get("Date")),
        "from": _decode_header(message.get("From")),
        "to": _decode_header(message.get("To")),
        "cc": _decode_header(message.get("Cc")),
        "subject": _decode_header(message.get("Subject")),
        "body": body,
        "body_sha256": _sha256(body.encode("utf-8")),
        "attachments": attachments,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract EML metadata, text, and attachment manifests.")
    parser.add_argument("--input", type=Path, required=True, help="EML export directory")
    parser.add_argument("--output", type=Path, required=True, help="JSON manifest path")
    parser.add_argument("--copy-attachments", type=Path, help="Optional attachment output directory")
    parser.add_argument("--max-body-chars", type=int, default=50_000)
    args = parser.parse_args()

    if not args.input.is_dir():
        parser.error(f"Input directory does not exist: {args.input}")
    if args.max_body_chars < 1:
        parser.error("--max-body-chars must be positive")

    messages: list[dict[str, object]] = []
    failures: list[dict[str, str]] = []
    for path in sorted(args.input.rglob("*.eml")):
        try:
            messages.append(_extract_message(path, args.copy_attachments, args.max_body_chars))
        except (OSError, ValueError, UnicodeError) as exc:
            failures.append({"source_path": str(path), "error": str(exc)})

    manifest = {
        "generated_at": datetime.now(UTC).isoformat(),
        "input_directory": str(args.input),
        "message_count": len(messages),
        "attachment_count": sum(len(message["attachments"]) for message in messages),
        "messages": messages,
        "failures": failures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(messages)} messages and {manifest['attachment_count']} attachments to {args.output}")
    if failures:
        print(f"Skipped {len(failures)} unreadable messages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
