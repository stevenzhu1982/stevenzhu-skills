#!/usr/bin/env python3
"""Build an incremental Obsidian knowledge base from an EML export."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import sqlite3
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

from extract_eml import _extract_message


DEFAULT_CONFIG = {
    "paths": {
        "eml_input": "",
        "obsidian_vault": "",
        "state_database": "",
    },
    "models": {
        "low": {"model": "gpt-5.6-terra", "reasoning_effort": "low"},
        "review": {"model": "gpt-5.6-sol", "reasoning_effort": "high"},
    },
    "project_root": "10 Projects",
    "attachment_root": "90 Attachments/Email",
}
REPLY_MARKERS = [
    re.compile(pattern, re.IGNORECASE | re.MULTILINE)
    for pattern in (
        r"^From:\s",
        r"^发件人：",
        r"^On .+ wrote:$",
        r"^-----Original Message-----$",
        r"^_{5,}$",
    )
]
SIGNATURE_MARKERS = [
    re.compile(pattern, re.IGNORECASE | re.MULTILINE)
    for pattern in (
        r"^Regards,?\s*$",
        r"^Best regards,?\s*$",
        r"^Thanks(?: and best regards)?,?\s*$",
        r"^此邮件.*保密.*$",
        r"^The information contained in this email.*$",
        r"^The message represents the personal views.*$",
    )
]
REPLY_PREFIX = re.compile(r"^\s*(?:re|fw|fwd|回复|转发)\s*[:：]\s*", re.IGNORECASE)


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _clean_new_content(body: str) -> str:
    positions = [match.start() for pattern in REPLY_MARKERS if (match := pattern.search(body))]
    if positions:
        body = body[: min(positions)]
    positions = [match.start() for pattern in SIGNATURE_MARKERS if (match := pattern.search(body))]
    if positions:
        body = body[: min(positions)]
    return re.sub(r"\n{3,}", "\n\n", body).strip()


def _canonical_subject(subject: str) -> str:
    value = subject.strip() or "未命名邮件项目"
    while (updated := REPLY_PREFIX.sub("", value)) != value:
        value = updated.strip()
    return value or "未命名邮件项目"


def _slug(value: str) -> str:
    ascii_part = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]
    return f"{ascii_part[:48]}-{digest}" if ascii_part else f"project-{digest}"


def _safe_file_component(value: str) -> str:
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip(" .")
    return (value or "未命名项目")[:120]


def _safe_yaml(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _message_date(value: str) -> str:
    try:
        return parsedate_to_datetime(value).astimezone().date().isoformat()
    except (TypeError, ValueError, IndexError):
        return ""


def _first_nonempty(value: Any) -> str:
    if isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item.strip():
                return item.strip()
    if isinstance(value, str) and value.strip():
        return value.strip()
    return ""


def _default_classification(message: dict[str, Any]) -> dict[str, Any]:
    subject = _canonical_subject(str(message.get("subject", "")))
    body = str(message.get("clean_body", "")).lower()
    document_type = "other"
    if any(token in body for token in ("请", "要求", "request", "requirement", "need")):
        document_type = "requirement"
    elif any(token in body for token in ("决定", "确认", "approve", "confirmed", "agreed")):
        document_type = "decision"
    elif any(token in body for token in ("请完成", "负责", "截止", "due", "action")):
        document_type = "task"
    return {
        "project_candidates": [subject],
        "document_type": document_type,
        "facts": [],
        "people_roles": [],
        "dates": [],
        "tasks": [],
        "conflicts": [],
        "confidence": 0.35,
    }


def _json_from_text(value: str) -> dict[str, Any]:
    value = value.strip()
    if value.startswith("```"):
        value = re.sub(r"^```(?:json)?\s*|\s*```$", "", value, flags=re.IGNORECASE)
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        start, end = value.find("{"), value.rfind("}")
        if start < 0 or end <= start:
            raise
        parsed = json.loads(value[start : end + 1])
    if not isinstance(parsed, dict):
        raise ValueError("Model output must be a JSON object")
    return parsed


def _response_output(payload: dict[str, Any]) -> str:
    if isinstance(payload.get("output_text"), str):
        return payload["output_text"]
    fragments: list[str] = []
    for item in payload.get("output", []):
        for content in item.get("content", []):
            if isinstance(content.get("text"), str):
                fragments.append(content["text"])
    return "\n".join(fragments)


def _call_openai(model: str, effort: str, instructions: str, content: dict[str, Any]) -> dict[str, Any]:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required when --enable-models is used")
    request_body = {
        "model": model,
        "reasoning": {"effort": effort},
        "input": [
            {"role": "developer", "content": [{"type": "input_text", "text": instructions}]},
            {"role": "user", "content": [{"type": "input_text", "text": json.dumps(content, ensure_ascii=False)}]},
        ],
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(request_body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            response_body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"OpenAI request failed ({exc.code}): {detail}") from exc
    return _json_from_text(_response_output(response_body))


def _low_model_classification(message: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    instructions = """Extract facts from one email for a private project knowledge base. Return JSON only with keys project_candidates, document_type, facts, people_roles, dates, tasks, conflicts, confidence. Do not infer unconfirmed facts. Each fact, task, or conflict must be supported by the provided email. Exclude signatures, disclaimers, and quoted history."""
    model_config = config["models"]["low"]
    return _call_openai(model_config["model"], model_config["reasoning_effort"], instructions, message)


def _needs_review(message: dict[str, Any], classification: dict[str, Any]) -> bool:
    if classification.get("conflicts"):
        return True
    if float(classification.get("confidence", 0.0) or 0.0) < 0.6:
        return True
    return any(str(item.get("content_type", "")).lower() in {"application/pdf", "image/png", "image/jpeg"} for item in message.get("attachments", []))


def _review_classification(message: dict[str, Any], classification: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    instructions = """Review a prior email extraction for a project knowledge base. Return JSON only with the same keys. Preserve source-grounded facts, identify unresolved conflicts, and do not invent technical conclusions. Treat attachment metadata as a reason to request human review unless its text is provided."""
    model_config = config["models"]["review"]
    return _call_openai(model_config["model"], model_config["reasoning_effort"], instructions, {"message": message, "prior": classification})


def _connect_state(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS messages (
            file_sha256 TEXT PRIMARY KEY,
            source_path TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            classification_json TEXT NOT NULL,
            project_slug TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )"""
    )
    return connection


def _load_records(connection: sqlite3.Connection) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    for row in connection.execute("SELECT file_sha256, payload_json, classification_json, project_slug FROM messages"):
        records[row[0]] = {"message": json.loads(row[1]), "classification": json.loads(row[2]), "project_slug": row[3]}
    return records


def _save_record(connection: sqlite3.Connection, message: dict[str, Any], classification: dict[str, Any], project_slug: str) -> None:
    connection.execute(
        """INSERT INTO messages(file_sha256, source_path, payload_json, classification_json, project_slug, updated_at)
           VALUES(?, ?, ?, ?, ?, ?)
           ON CONFLICT(file_sha256) DO UPDATE SET source_path=excluded.source_path, payload_json=excluded.payload_json,
             classification_json=excluded.classification_json, project_slug=excluded.project_slug, updated_at=excluded.updated_at""",
        (
            message["file_sha256"],
            message["source_path"],
            json.dumps(message, ensure_ascii=False),
            json.dumps(classification, ensure_ascii=False),
            project_slug,
            _now(),
        ),
    )


def _manual_section(path: Path) -> str:
    if not path.exists():
        return "## 手工补充\n\n"
    text = path.read_text(encoding="utf-8")
    marker = "## 手工补充"
    index = text.find(marker)
    return text[index:] if index >= 0 else "## 手工补充\n\n"


def _write_note(path: Path, generated: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{generated.rstrip()}\n\n{_manual_section(path).rstrip()}\n", encoding="utf-8")


def _citation(message: dict[str, Any]) -> str:
    name = Path(str(message.get("source_path", ""))).name
    date = _message_date(str(message.get("date", ""))) or "日期未知"
    return f"{name}，{date}"


def _list_items(messages: list[dict[str, Any]], key: str) -> list[str]:
    items: list[str] = []
    for record in messages:
        for item in record["classification"].get(key, []):
            if isinstance(item, dict):
                text = _first_nonempty(item.get("claim") or item.get("action") or item.get("meaning") or item.get("description"))
            else:
                text = str(item).strip()
            if text:
                items.append(f"- {text}（来源：{_citation(record['message'])}）")
    return list(dict.fromkeys(items))


def _render_project(vault: Path, project_slug: str, title: str, messages: list[dict[str, Any]], config: dict[str, Any]) -> None:
    project_dir = vault / config["project_root"] / project_slug
    dates = sorted(filter(None, (_message_date(str(record["message"].get("date", ""))) for record in messages)))
    frontmatter = "\n".join(
        [
            "---",
            f"title: {_safe_yaml(title)}",
            f"aliases: [{_safe_yaml(_canonical_subject(title))}]",
            "tags: [邮件知识库, 项目]",
            "status: 进行中",
            f"source-period: {_safe_yaml(f'{dates[0]} 至 {dates[-1]}' if dates else '日期未知')}",
            f"source-count: {len(messages)}",
            "---",
        ]
    )
    requirements = _list_items(messages, "facts")
    decisions = [item for record in messages if record["classification"].get("document_type") == "decision"]
    decision_lines = _list_items(decisions, "facts")
    task_lines = _list_items(messages, "tasks")
    conflict_lines = _list_items(messages, "conflicts")
    timeline = []
    for record in sorted(messages, key=lambda item: str(item["message"].get("date", ""))):
        message = record["message"]
        timeline.append(f"- {_message_date(str(message.get('date', ''))) or '日期未知'}：{message.get('subject') or '无主题'}（来源：{_citation(message)}）")
    source_lines = []
    for record in messages:
        message = record["message"]
        source_lines.append(f"- `{Path(str(message.get('source_path', ''))).name}`：{message.get('from') or '发件人未知'}；{_message_date(str(message.get('date', ''))) or '日期未知'}")
    attachment_lines = []
    for record in messages:
        for attachment in record["message"].get("attachments", []):
            name = attachment.get("name", "unnamed-attachment")
            copied_to = attachment.get("copied_to")
            if copied_to:
                try:
                    relative = Path(copied_to).relative_to(vault).as_posix()
                    attachment_lines.append(f"- [[../../{relative}|{name}]]")
                except ValueError:
                    attachment_lines.append(f"- {name}（SHA-256：{attachment.get('sha256', '')[:12]}）")
            else:
                attachment_lines.append(f"- {name}（SHA-256：{attachment.get('sha256', '')[:12]}）")
    attachment_lines = list(dict.fromkeys(attachment_lines))

    _write_note(project_dir / f"00 项目索引 - {_safe_file_component(title)}.md", f"{frontmatter}\n\n# {title}\n\n## 概览\n\n本项目由 {len(messages)} 封邮件构成。\n\n## 导航\n\n- [[01 技术要求与配置矩阵]]\n- [[02 决策记录]]\n- [[03 时间线与待办]]\n- [[04 原始邮件索引]]")
    _write_note(project_dir / "01 技术要求与配置矩阵.md", f"{frontmatter}\n\n# 技术要求与配置矩阵\n\n## 已提取事实\n\n" + ("\n".join(requirements) if requirements else "- 尚未提取到明确技术要求。") + "\n\n## 附件\n\n" + ("\n".join(attachment_lines) if attachment_lines else "- 无附件。"))
    _write_note(project_dir / "02 决策记录.md", f"{frontmatter}\n\n# 决策记录\n\n" + ("\n".join(decision_lines) if decision_lines else "- 尚未识别到已确认决策。") + "\n\n## 待确认\n\n" + ("\n".join(conflict_lines) if conflict_lines else "- 无已识别冲突。"))
    _write_note(project_dir / "03 时间线与待办.md", f"{frontmatter}\n\n# 时间线与待办\n\n## 时间线\n\n" + "\n".join(timeline) + "\n\n## 待办\n\n" + ("\n".join(task_lines) if task_lines else "- 尚未识别到待办。"))
    _write_note(project_dir / "04 原始邮件索引.md", f"{frontmatter}\n\n# 原始邮件索引\n\n" + "\n".join(source_lines))


def _validate_vault(vault: Path, projects: dict[str, list[dict[str, Any]]], config: dict[str, Any]) -> dict[str, Any]:
    expected_names = [
        "01 技术要求与配置矩阵.md",
        "02 决策记录.md",
        "03 时间线与待办.md",
        "04 原始邮件索引.md",
    ]
    notes = list((vault / config["project_root"]).rglob("*.md")) if (vault / config["project_root"]).exists() else []
    missing_files: list[str] = []
    broken_links: list[str] = []
    for slug in projects:
        project_dir = vault / config["project_root"] / slug
        if not list(project_dir.glob("00 项目索引 - *.md")):
            missing_files.append(str(project_dir / "00 项目索引 - <project>.md"))
        for name in expected_names:
            if not (project_dir / name).is_file():
                missing_files.append(str(project_dir / name))
    for note in notes:
        text = note.read_text(encoding="utf-8")
        for match in re.finditer(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", text):
            target = match.group(1).strip().replace("/", os.sep)
            candidate = note.parent / target
            if not candidate.suffix:
                candidate = candidate.with_suffix(".md")
            if not candidate.exists():
                broken_links.append(f"{note}: {match.group(1)}")
    return {"note_count": len(notes), "missing_files": missing_files, "broken_links": broken_links}


def _load_config(path: Path, write: bool) -> dict[str, Any]:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2), encoding="utf-8")
    return json.loads(json.dumps(DEFAULT_CONFIG))


def _configured_path(value: Any) -> Path | None:
    return Path(value) if isinstance(value, str) and value.strip() else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Incrementally build an Obsidian knowledge base from EML exports.")
    parser.add_argument("--input", type=Path, help="EML export directory")
    parser.add_argument("--vault", type=Path, help="Obsidian vault directory")
    parser.add_argument("--state", type=Path, help="SQLite state database path")
    parser.add_argument("--config", type=Path, help="Optional JSON configuration path")
    parser.add_argument("--enable-models", action="store_true", help="Allow calls to the configured OpenAI models")
    parser.add_argument("--dry-run", action="store_true", help="Report results without writing state or vault files")
    parser.add_argument("--max-body-chars", type=int, default=50_000)
    parser.add_argument("--init-config", type=Path, help="Write a default configuration file and exit")
    args = parser.parse_args()

    if args.init_config:
        if args.init_config.exists():
            parser.error(f"Configuration already exists: {args.init_config}")
        args.init_config.parent.mkdir(parents=True, exist_ok=True)
        args.init_config.write_text(json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote default configuration: {args.init_config}")
        return 0
    config_path = args.config or (args.state.with_suffix(".config.json") if args.state else None)
    if args.config and not args.config.exists():
        parser.error(f"Configuration does not exist: {args.config}. Run scripts/setup_pipeline.py first")
    if config_path:
        config = _load_config(config_path, write=not args.dry_run)
    else:
        config = copy.deepcopy(DEFAULT_CONFIG)
    config_paths = config.get("paths", {})
    input_path = args.input or _configured_path(config_paths.get("eml_input"))
    vault_path = args.vault or _configured_path(config_paths.get("obsidian_vault"))
    state_path = args.state or _configured_path(config_paths.get("state_database"))
    if not input_path or not vault_path or not state_path:
        parser.error("Provide --input, --vault, and --state, or run scripts/setup_pipeline.py and use --config")
    if not input_path.is_dir():
        parser.error(f"Input directory does not exist: {input_path}")
    if args.max_body_chars < 1:
        parser.error("--max-body-chars must be positive")
    if args.enable_models and not os.environ.get("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY must be set before --enable-models is used")

    attachment_dir = vault_path / config["attachment_root"]
    if args.dry_run and state_path.exists():
        connection = sqlite3.connect(f"file:{state_path.as_posix()}?mode=ro", uri=True)
    else:
        connection = _connect_state(state_path) if not args.dry_run else sqlite3.connect(":memory:")
    known = _load_records(connection)
    records: list[dict[str, Any]] = []
    new_count = 0
    review_count = 0

    for path in sorted(input_path.rglob("*.eml")):
        message = _extract_message(path, attachment_dir if not args.dry_run else None, args.max_body_chars)
        message["clean_body"] = _clean_new_content(str(message.get("body", "")))
        known_record = known.get(message["file_sha256"])
        if known_record:
            records.append({"message": known_record["message"], "classification": known_record["classification"], "project_slug": known_record["project_slug"]})
            continue
        new_count += 1
        classification = _default_classification(message)
        if args.enable_models:
            classification = _low_model_classification(message, config)
            if _needs_review(message, classification):
                classification = _review_classification(message, classification, config)
                review_count += 1
        project_title = _first_nonempty(classification.get("project_candidates")) or _canonical_subject(str(message.get("subject", "")))
        project_slug = _slug(project_title)
        record = {"message": message, "classification": classification, "project_slug": project_slug, "project_title": project_title}
        records.append(record)
        if not args.dry_run:
            _save_record(connection, message, classification, project_slug)

    projects: dict[str, list[dict[str, Any]]] = {}
    titles: dict[str, str] = {}
    for record in records:
        slug = record["project_slug"]
        projects.setdefault(slug, []).append(record)
        titles.setdefault(slug, record.get("project_title") or _canonical_subject(str(record["message"].get("subject", ""))))
    if not args.dry_run:
        connection.commit()
        for slug, project_messages in projects.items():
            _render_project(vault_path, slug, titles[slug], project_messages, config)
    connection.close()

    manifest = {
        "generated_at": _now(),
        "input": str(input_path),
        "vault": str(vault_path),
        "state": str(state_path),
        "message_count": len(records),
        "new_message_count": new_count,
        "project_count": len(projects),
        "model_review_count": review_count,
        "models_enabled": args.enable_models,
        "dry_run": args.dry_run,
    }
    if not args.dry_run:
        manifest["validation"] = _validate_vault(vault_path, projects, config)
        manifest_path = state_path.with_suffix(".last-run.json")
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        manifest["run_manifest"] = str(manifest_path)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0 if not manifest.get("validation", {}).get("missing_files") and not manifest.get("validation", {}).get("broken_links") else 3


if __name__ == "__main__":
    raise SystemExit(main())
