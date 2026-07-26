---
name: email-to-obsidian-knowledge-base
description: Convert exported email folders into a local, source-traceable Obsidian knowledge base. Use when exporting a selected Windows Foxmail folder to EML, ingesting EML exports or IMAP-synced mail, extracting attachments, grouping email threads into projects, routing model effort by confidence, and generating linked Markdown notes with frontmatter, decisions, requirements, timelines, tasks, and source indexes.
---

# Email To Obsidian Knowledge Base

Build a local-first, incremental knowledge base. Preserve source mail and attachments; produce concise, linked Obsidian notes rather than replacing source evidence.

## First-Run Setup on Windows

After cloning this repository, make the skill discoverable without copying it into a second location. Replace `<repo-path>` with the local clone path:

```powershell
$repoPath = "<repo-path>"
$source = Join-Path $repoPath "skills\email-to-obsidian-knowledge-base"
$target = Join-Path $env:USERPROFILE ".codex\skills\email-to-obsidian-knowledge-base"
if (Test-Path -LiteralPath $target) { throw "Skill target already exists: $target" }
New-Item -ItemType Directory -Path (Split-Path $target) -Force | Out-Null
New-Item -ItemType Junction -Path $target -Target $source | Out-Null
```

Restart Codex after creating the junction so it discovers the skill. Updating the cloned repository later updates the installed skill automatically.

Check the Windows/Foxmail prerequisites before the first export:

```powershell
python scripts/check_windows_foxmail.py
```

The checker reports missing requirements and does not install packages or start Foxmail. Install only the reported optional dependency when Foxmail UI export is needed:

```powershell
python -m pip install pywinauto
```

If Foxmail is installed outside the usual Windows locations, pass its executable path so the checker can verify it:

```powershell
python scripts/check_windows_foxmail.py --foxmail-path "G:\Foxmail7\Foxmail.exe"
```

## Local Pipeline Setup

On the first run, use the setup wizard. It prompts for the EML export directory, an existing Obsidian Vault directory, and a local SQLite state path. These paths are user-defined. It writes a local configuration outside the Vault:

```powershell
python scripts/setup_pipeline.py
```

Run the pipeline with the generated configuration. It uses Python's standard library, SQLite, and no model call by default:

```powershell
python scripts/run_pipeline.py --config "<local-config.json>"
```

Keep `OPENAI_API_KEY` in the operating-system environment, never in the config file or an Obsidian note.

Enable model routing only after setting the environment variable:

```powershell
$env:OPENAI_API_KEY = "<api-key>"
python scripts/run_pipeline.py --config "<local-config.json>" --enable-models
```

Use `--dry-run` to inspect message and project counts without changing the state database or vault. The pipeline always performs deterministic parsing first. With models enabled, it uses `gpt-5.6-terra` at low reasoning for new-message extraction and only routes conflicts, technical attachments, or low-confidence items to `gpt-5.6-sol`.

### Obsidian Vault Layout

Obsidian does not impose a fixed folder structure, but this skill writes only standard Markdown and attachments inside the selected Vault using this layout:

```text
<vault>/
  10 Projects/
    <project-slug>/
      00 项目索引 - <project>.md
      01 技术要求与配置矩阵.md
      02 决策记录.md
      03 时间线与待办.md
      04 原始邮件索引.md
  90 Attachments/
    Email/
      <hash>-<attachment-name>
```

Keep raw `.eml` exports, the SQLite state database, local configuration, and run manifests outside the Vault. This keeps search results focused on useful notes while every note continues to reference its source file name and attachment hash.

## Input Gate

Accept either:

- An `.eml` export directory, preferably preserving the original folder hierarchy.
- A normalized IMAP export that provides individual RFC 822 messages.

Do not parse Foxmail `Storage/.../Mails/...` files directly. They use a private binary format. Ask the user to export the selected folders as `.eml` or use IMAP.

Confirm the input scope, intended Obsidian vault path, and exclusions before processing. Treat account configuration files, credentials, and unrelated private folders as out of scope.

## Windows Foxmail Export

Use `scripts/export_foxmail_folder.py` only on Windows and only after the user has opened Foxmail and selected the intended account folder. The module does not read Foxmail's private storage, launch Foxmail, send mail, sync mail, or delete mail.

Inspect the detected Foxmail window before any UI action:

```powershell
python scripts/export_foxmail_folder.py --inspect
```

Open the export dialog for the currently selected folder without submitting it:

```powershell
python scripts/export_foxmail_folder.py --open-dialog
```

Only use automated submission after the user has verified the folder selection and output path:

```powershell
python scripts/export_foxmail_folder.py --output "<eml-export-folder>" --confirm-export
```

The script uses accessible control names for Chinese and English Foxmail. If it cannot identify the `导出邮件` / `Export Emails` command or a standard folder dialog, it stops without coordinate fallback. Complete the export manually, then continue with the normal EML workflow.

## Workflow

1. Normalize the mail source.
2. Classify and group messages.
3. Escalate only uncertain or technically significant material.
4. Render linked Obsidian notes.
5. Validate evidence links, duplicates, and unresolved conflicts.

### 1. Normalize

Run the bundled parser before using a model:

```powershell
python scripts/extract_eml.py --input "<eml-folder>" --output "<work-folder>/messages.json" --copy-attachments "<vault>/附件"
```

The output includes decoded headers, body text, attachment metadata, SHA-256 hashes, and a stable source path. Use `message_id`, `body_sha256`, and attachment hashes for deduplication. Do not send binary attachments or duplicate quoted threads to a model unless required.

`scripts/run_pipeline.py` performs the same normalization internally, removes common reply history, signatures, and disclaimers before model calls, and records source hashes in SQLite. Re-running it skips model extraction for unchanged messages.

### 2. Low-Cost Classification

Use GPT-5.6 Terra with low reasoning for independent message extraction. Require JSON only:

```json
{
  "project_candidates": ["..."],
  "document_type": "requirement|decision|task|status|reference|other",
  "facts": [{"claim": "...", "evidence": "message_id or source path"}],
  "people_roles": [{"person": "...", "role": "..."}],
  "dates": [{"date": "YYYY-MM-DD", "meaning": "..."}],
  "tasks": [{"owner": "...", "action": "...", "due": "YYYY-MM-DD or null"}],
  "conflicts": [],
  "confidence": 0.0
}
```

Use deterministic rules before model calls for file type, hash, dates, message IDs, headers, and basic reply-chain grouping.

### 3. Escalation Rules

Use Terra with higher reasoning to merge a thread or project when messages conflict, contain important decisions, or need a coherent project summary.

Use GPT-5.6 Sol only for:

- Technical or contractual interpretation with material consequences.
- Diagram, scanned PDF, table, or drawing review after text/OCR extraction.
- Conflicting dimensions, requirements, dates, owners, or approvals.
- Final quality review of externally shared or high-value project notes.

Never invent a resolution. Record unresolved items under `待确认` and cite the conflicting sources.

### 4. Obsidian Output

Create one project folder per stable project identity under `10 Projects`:

```text
<vault>/10 Projects/<project-slug>/
  00 项目索引 - <project>.md
  01 技术要求与配置矩阵.md
  02 决策记录.md
  03 时间线与待办.md
  04 原始邮件索引.md
<vault>/90 Attachments/Email/
```

Use YAML frontmatter with `title`, `aliases`, `tags`, `status`, `source-period`, and `source-count`. Include Chinese and English aliases for domain terms. Use wiki links between project notes and Markdown links for extracted attachments.

For every material fact, include a date and source reference in the relevant note. Keep these categories separate:

- Requirements: requested conditions and acceptance criteria.
- Decisions: outcome, date, rationale, effect, and source.
- Timeline: dated events only.
- Tasks: owner, action, due date, status, and source.
- Risks or open questions: unresolved issue, impact, next action, and source.

Do not copy email signatures, disclaimers, contact details, or repeated quotation history into summary notes unless they are essential evidence.

### 5. Incremental Runs

Store the SQLite state database and run manifest outside the Obsidian note folder. On later runs, process only messages whose SHA-256 hash is new or changed. Rebuild only affected project notes; preserve user-authored additions under a `## 手工补充` section.

## Validation

Before handing off:

1. Verify every generated wiki link resolves.
2. Verify each decision, task, and conflict has a source reference.
3. Verify duplicate messages and duplicate attachments are not represented as separate facts.
4. Verify unconfirmed values are marked as pending rather than stated as final.
5. Report message count, attachment count, project count, skipped files, and items escalated for review.
