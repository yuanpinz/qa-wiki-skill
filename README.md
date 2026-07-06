# QA Wiki Codex Skill

QA Wiki is a Codex skill for turning Codex conversations into a local Markdown knowledge base.

It helps Codex:

- save selected Q&A turns as raw Markdown records;
- organize multi-turn conversations into durable wiki pages;
- maintain a human-readable index;
- install or refresh a static read-only viewer for history and wiki search.

## Repository Layout

```text
skills/
└── qa-wiki/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── scripts/sync_viewer_data.py
    └── assets/viewer-template/
```

The actual installable skill is `skills/qa-wiki/`.

## Install

Copy the skill folder into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R skills/qa-wiki ~/.codex/skills/qa-wiki
```

After installation, start a new Codex session so the skill can be discovered.

## Example Prompts

```text
Use $qa-wiki to save the last two Q&A turns and organize them into a wiki.
```

```text
Use $qa-wiki to refresh the viewer for my qa_wiki knowledge base.
```

```text
Use $qa-wiki to search whether my knowledge base has notes about SaaS.
```

## Viewer

The skill includes a static viewer template. Codex can copy it into a `qa_wiki/` knowledge base and regenerate `kb-data.js` with:

```bash
python3 ~/.codex/skills/qa-wiki/scripts/sync_viewer_data.py /path/to/qa_wiki
```

Then open `/path/to/qa_wiki/viewer.html` in a browser.
