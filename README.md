# Omniscale Research Skills

A collection of reusable Claude Code `/`-commands for research workflows.

## Setup

**Without cloning** — register directly from GitHub:

```bash
/plugin marketplace add omniscale-ai/research-skills-marketplace
```

**From a local clone:**

```bash
/plugin marketplace add ~/skill-marketplace
```

Install a skill in any project:

```bash
/plugin install <skill-name>@research-skills-marketplace
```

## Skills

| Skill | Description |
|-------|-------------|
| `/md-to-html` | Convert Markdown to a polished, self-contained HTML page with multiple style templates |
| `/create-marketplace-local` | Scaffold a new local skill marketplace folder with `marketplace.json` |
| `/run-research` | Spawn an agentic team (planner → engineer → runner → analyst) to execute a research roadmap |
| `/critique` | Devil's Advocate — find logical flaws, data leakage, and circular reasoning in ideas, code, or papers |
| `/summarize-paper` | Summarize scientific papers from local files or URLs into structured vault notes |
| `/nanobanana-image` | Generate or edit images via Google Gemini API |
| `/deep-research` | Run Google Deep Research on a topic and save the report |
| `/research-map` | Generate or incrementally update a navigable research map for a project |
| `/setup-repo` | Scaffold or migrate a research project repo to comply with project guidelines |
| `/discourse-post` | Post a project description or phase status update to a Discourse forum topic |
| `/discourse-read` | Read and summarize a Discourse forum topic thread; saves a last-read watermark |

## Structure

```
skill-marketplace/
├── CLAUDE.md                     ← project instructions for Claude Code
├── README.md                     ← this file
├── .claude-plugin/
│   └── marketplace.json          ← marketplace catalog
└── <skill-name>/
    └── SKILL.md                  ← skill definition (+ any supporting files)
```

## Adding a New Skill

1. Copy the skill folder into `~/skill-marketplace/`:

   ```bash
   cp -r /path/to/skill-folder ~/skill-marketplace/
   ```

2. Add a plugin entry to `.claude-plugin/marketplace.json`:

   ```json
   {
     "name": "<skill-name>",
     "description": "...",
     "source": "./",
     "strict": false,
     "skills": ["./<skill-name>"]
   }
   ```

3. Reload if the marketplace is already registered:

   ```bash
   /plugin marketplace update anaderi-skills
   ```

## Conventions

- Each skill lives in its own subdirectory named after its slash command (e.g. `md-to-html/`)
- The subdirectory must contain a `SKILL.md` with YAML frontmatter (`name`, `description`, `allowed-tools`)
- All plugins use `"source": "./"` and `"strict": false` — no per-plugin `plugin.json` needed
- Skill names must be kebab-case and must not conflict with reserved Anthropic names
- Source of truth is the Obsidian vault at `etc/claudeSync/skills/` — copy from there and keep in sync manually
