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

# Or install individual skills
cp -r ~/stevenzhu-skills/skills/find-skills ~/.claude/skills/
```

## Total Skills: 310+
