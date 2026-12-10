# stevenzhu-skills

My personal collection of Claude Code & Codex skills, sourced from various open-source skill repositories.

## Skills Overview

### Skills from 齐云2036's "装上skill的agent就无敌了" Guide
Skills discovered from Douyin author 齐云2036's agent skill installation guide (2026-05-18).

#### Codex Skills (from openai/skills)
| Skill | Source | Description |
|-------|--------|-------------|
| [openai-docs](skills/openai-docs) | openai/skills | Query OpenAI / Codex official documentation |
| [imagegen](skills/imagegen) | openai/skills | Generate and edit raster images |
| [skill-installer](skills/skill-installer) | openai/skills | Install Codex skills from curated list or GitHub |
| [skill-creator](skills/skill-creator) | openai/skills | Create and manage new skills |
| [plugin-creator](skills/plugin-creator) | openai/skills | Create plugin directories for Codex |
| [hatch-pet](skills/hatch-pet) | openai/skills | Create animated Codex pets |

#### Core Agent Skills
| Skill | Source | Description |
|-------|--------|-------------|
| [find-skills](skills/find-skills) | vercel-labs/skills | Discover and install agent skills |
| [karpathy-guidelines](skills/karpathy-guidelines) | community | Andrej Karpathy's coding guidelines |
| [agent-browser](skills/agent-browser) | am-will/codex-skills | Headless browser automation |
| [planner](skills/planner) | am-will/codex-skills | Create comprehensive implementation plans |
| [parallel](skills/parallel) | am-will/codex-skills | Parallel task execution |

#### Claude Code Specialized Agents
| Skill | Maps To | Description |
|-------|---------|-------------|
| [code-reviewer](skills/code-reviewer) | OMC code-reviewer agent | Expert code review specialist |
| [security-audit](skills/security-audit) | OMC security-reviewer agent | Security vulnerability detection |
| [git-workflow](skills/git-workflow) | OMC git-master agent | Git history management & PR workflow |
| [test-engineer](skills/test-engineer) | OMC test-engineer agent | Test strategy & TDD workflows |
| [docs-writer](skills/docs-writer) | OMC writer agent | Technical documentation |
| [api-docs](skills/api-docs) | Custom | OpenAPI/Swagger documentation |
| [release-notes](skills/release-notes) | Custom | Changelog & release notes generation |
| [ui-ux-designer](skills/ui-ux-designer) | OMC designer agent | UI/UX design & implementation |

#### Product & Creative Skills
| Skill | Source | Description |
|-------|--------|-------------|
| [product-design](skills/product-design) | DKeken/codex-skills-alternative | Product discovery, UI/UX, prototype, and design QA workflows |
| [creative-production](skills/creative-production) | DKeken/codex-skills-alternative | Routes ad creative, moodboard, product scene, and campaign asset requests |
| [hyperframes](skills/hyperframes) | heygen-com/hyperframes | Produces animated videos from webpages, copy, and media assets |

#### Superpowers Skills (from obra/superpowers)
| Skill | Description |
|-------|-------------|
| [receiving-code-review](skills/receiving-code-review) | Handle code review feedback effectively |
| [requesting-code-review](skills/requesting-code-review) | Request and prepare for code review |
| [test-driven-development](skills/test-driven-development) | TDD workflow with tests before code |
| [systematic-debugging](skills/systematic-debugging) | Structured debugging methodology |
| [verification-before-completion](skills/verification-before-completion) | Verify before claiming completion |
| [using-git-worktrees](skills/using-git-worktrees) | Isolated workspace management |
| [subagent-driven-development](skills/subagent-driven-development) | Parallel subagent execution |
| [finishing-a-development-branch](skills/finishing-a-development-branch) | Structured branch completion workflow |

#### Matt Pocock Skills

Synced from [mattpocock/skills](https://github.com/mattpocock/skills) at commit [`6654f6b`](https://github.com/mattpocock/skills/commit/6654f6b60cd9d5be8b54c6fafe44346dabeb3b76) on 2026-09-01. The upstream category folders are flattened so every skill remains directly installable from `skills/<name>`. See the upstream [MIT license](licenses/mattpocock-skills-LICENSE).

- **Engineering:** [ask-matt](skills/ask-matt), [code-review](skills/code-review), [codebase-design](skills/codebase-design), [diagnosing-bugs](skills/diagnosing-bugs), [domain-modeling](skills/domain-modeling), [grill-with-docs](skills/grill-with-docs), [implement](skills/implement), [improve-codebase-architecture](skills/improve-codebase-architecture), [prototype](skills/prototype), [research](skills/research), [resolving-merge-conflicts](skills/resolving-merge-conflicts), [setup-matt-pocock-skills](skills/setup-matt-pocock-skills), [tdd](skills/tdd), [to-spec](skills/to-spec), [to-tickets](skills/to-tickets), [triage](skills/triage), [wayfinder](skills/wayfinder), [wizard](skills/wizard)
- **Productivity:** [grill-me](skills/grill-me), [grilling](skills/grilling), [handoff](skills/handoff), [teach](skills/teach), [to-questionnaire](skills/to-questionnaire), [wait-what](skills/wait-what), [writing-for-agents](skills/writing-for-agents)
- **Miscellaneous:** [git-guardrails-claude-code](skills/git-guardrails-claude-code), [migrate-to-shoehorn](skills/migrate-to-shoehorn), [scaffold-exercises](skills/scaffold-exercises), [setup-pre-commit](skills/setup-pre-commit)
- **In progress:** [claude-handoff](skills/claude-handoff), [implement-spec](skills/implement-spec), [loop-me](skills/loop-me), [retro](skills/retro), [setup-ts-deep-modules](skills/setup-ts-deep-modules), [writing-beats](skills/writing-beats), [writing-fragments](skills/writing-fragments), [writing-shape](skills/writing-shape)

#### Agency Agents Skills

273 specialist agents converted to standard Agent Skills from [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) at commit [`3c95888`](https://github.com/msitarzewski/agency-agents/commit/3c9588880b7cafaec325a104899fd8bbe27e7d72) on 2026-09-01. The conversion uses the upstream `convert.sh --tool antigravity` implementation, which emits portable `agency-<name>/SKILL.md` packages. The collection covers 18 divisions including engineering, design, marketing, security, testing, research, finance, healthcare, and specialized roles. See the upstream [MIT license](licenses/agency-agents-LICENSE).

Examples: [agency-frontend-developer](skills/agency-frontend-developer), [agency-backend-architect](skills/agency-backend-architect), [agency-code-reviewer](skills/agency-code-reviewer), [agency-application-security-engineer](skills/agency-application-security-engineer), and [agency-agents-orchestrator](skills/agency-agents-orchestrator).

#### OpenMAIC Skills

24 educational and interactive-learning skills synced from [THU-MAIC/OpenMAIC](https://github.com/THU-MAIC/OpenMAIC) at commit [`ebf665f`](https://github.com/THU-MAIC/OpenMAIC/commit/ebf665f316372d6ee875bd50dac1e04662d5a519) on 2026-09-13. The `openmaic` skill is kept under its upstream name. The 23 `agent-runtime` skills use an `openmaic-` prefix to preserve the existing `deep-research` skill and make their source clear. See the upstream [MIT license](licenses/openmaic-LICENSE).

Examples: [openmaic](skills/openmaic), [openmaic-curriculum-planner](skills/openmaic-curriculum-planner), [openmaic-deep-research](skills/openmaic-deep-research), [openmaic-feynman-learning](skills/openmaic-feynman-learning), and [openmaic-slide-craft](skills/openmaic-slide-craft).

#### Agent Reach

[agent-reach](skills/agent-reach) is synced from [Panniantong/Agent-Reach v1.6.1](https://github.com/Panniantong/Agent-Reach/releases/tag/v1.6.1). It adds read-only search and content retrieval for supported platforms. For a new Codex machine, install `skills/agent-reach` and follow its first-time setup to install and verify the CLI. See the upstream [MIT license](licenses/agent-reach-LICENSE).

#### JourniOne Planning Skills

[travel-journal-creator](skills/travel-journal-creator) contains the complete JourniOne Planning Skills package, version 1.0.3, synced from [JourniOne-ai/JourniOne-Planning-Skills](https://github.com/JourniOne-ai/JourniOne-Planning-Skills) at commit [`a39ba38`](https://github.com/JourniOne-ai/JourniOne-Planning-Skills/commit/a39ba380090aba47c6b58e15b792ae3208b2efcd) on 2026-12-10. All upstream files are preserved unchanged, including the scripts, references, playbooks, assets, and [MIT license](licenses/journione-planning-skills-LICENSE).

This sync is a source backup only: it does not install the skill into the local runtime or enable TourMind, Kiwi, MCP servers, external APIs, or telemetry. Before running it, review the package's [privacy policy](skills/travel-journal-creator/PRIVACY.md) and [dependencies](skills/travel-journal-creator/DEPENDENCIES.md), and explicitly choose which services to configure. Generating or uploading a Travel Journal requires user authorization; copying this package is not authorization to send trip or personal data to external services.

### Previously Installed Skills
- [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) - Academic research skills
- [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) - Scientific research skills (137 skills)
- [CanXiangCC/aminer-open-skill](https://github.com/CanXiangCC/aminer-open-skill) - AMiner academic data search
- [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) - Obsidian integration tools
- [Orchestra-Research/AI-research-SKILLs](https://github.com/Orchestra-Research/AI-research-SKILLs) - ML paper writing
- [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills) - Nature journal standard academic skills
- [anthropics/skills](https://github.com/anthropics/skills) - Official Anthropic skills
- [obra/superpowers](https://github.com/obra/superpowers) - Agentic skills framework

## Quick Install

```bash
# Clone this repo
git clone git@github.com:stevenzhu1982/stevenzhu-skills.git ~/stevenzhu-skills

# Install all skills to Claude Code
cp -r ~/stevenzhu-skills/skills/* ~/.claude/skills/

# Install all skills to Codex
cp -r ~/stevenzhu-skills/skills/* ~/.agents/skills/

# Or install individual skills
cp -r ~/stevenzhu-skills/skills/find-skills ~/.claude/skills/
```

## Total Top-Level Skill Directories: 650
