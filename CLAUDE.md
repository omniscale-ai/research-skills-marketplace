# skill-marketplace

Omniscale Research Skills — a local Claude Code skill marketplace. A collection of reusable skills shared across projects.

## Registration

Add to Claude Code once (per machine):
```
/plugin marketplace add ~/skill-marketplace
```

Install a skill in any project:
```
/plugin install <skill-name>@omniscale-research-skills
```

## Current Skills

| Skill | Description |
|-------|-------------|
| `/md-to-html` | Convert Markdown to polished self-contained HTML with multiple style templates |
| `/create-marketplace-local` | Scaffold a new local skill marketplace folder with `marketplace.json` |
| `/run-research` | Spawn an agentic team (planner → engineer → runner → analyst) to execute a research roadmap |
| `/critique` | Devil's Advocate — find logical flaws, data leakage, circular reasoning in ideas, code, or papers |
| `/summarize-paper` | Summarize scientific papers from local files or URLs into structured vault notes |
| `/nanobanana-image` | Generate or edit images via Google Gemini API (nanobanana) |
| `/deep-research` | Run Google Deep Research on a topic and save the report |
| `/research-map` | Generate or incrementally update a navigable research map for a project |

## Structure

```
skill-marketplace/
├── CLAUDE.md                        ← this file
├── .claude-plugin/
│   └── marketplace.json             ← marketplace catalog
└── <skill-name>/
    └── SKILL.md                     ← skill definition (+ any supporting files)
```

## Adding a New Skill

1. **Copy the skill folder** into `~/skill-marketplace/`:
   ```bash
   cp -r /path/to/skill-folder ~/skill-marketplace/
   ```

2. **Add a plugin entry** to `.claude-plugin/marketplace.json`:
   ```json
   {
     "name": "<skill-name>",
     "description": "...",
     "source": "./",
     "strict": false,
     "skills": [
       "./<skill-name>"
     ]
   }
   ```

3. **Reload** (if marketplace is already registered):
   ```
   /plugin marketplace update omniscale-research-skills
   ```

## Discourse

- **Topic URL**: https://forum.omniscale.space/t/omniscale-research-skills-shared-claude-code-skill-marketplace/30
- **Base URL**: https://forum.omniscale.space
- **Topic ID**: 30
- **Last read post**: 0
- **Last posted**: 2026-04-18 (description)

## Conventions

- Each skill lives in its own subdirectory named after the slash command (e.g. `md-to-html/`)
- The subdirectory must contain a `SKILL.md` with YAML frontmatter (`name`, `description`, `allowed-tools`)
- All plugins use `"source": "./"` (marketplace root) and `"strict": false` — no per-plugin `plugin.json` needed
- Skill names must be kebab-case; no reserved Anthropic names
- Source of truth for skills is the Obsidian vault at `etc/claudeSync/skills/` — copy from there, keep in sync manually
