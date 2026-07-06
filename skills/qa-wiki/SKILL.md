---
name: qa-wiki
description: Save Codex conversations into a local Markdown Q&A knowledge base, organize selected multi-turn Q&A into topic wiki pages, maintain an index, and install or refresh a searchable static viewer. Use when the user asks to save a conversation, store Q&A, organize or update a wiki from dialogue, search the saved knowledge base, create a QA knowledge base for Codex chats, or add a page for viewing historical conversations and corresponding wiki entries.
---

# QA Wiki

Use this skill to maintain a local, file-based knowledge base for Codex conversations.

The knowledge base is a directory with:

- `conversations/`: raw saved Q&A Markdown.
- `wiki/`: organized topic wiki Markdown.
- `index.md`: human-readable index.
- `viewer.html`, `viewer.css`, `viewer.js`, `kb-data.js`: optional read-only searchable viewer.

## Locate Or Create The Knowledge Base

If the user names a location, use it. Otherwise prefer an existing `qa_wiki/` directory in the current workspace. If none exists, create `qa_wiki/` in the current workspace.

When initializing, create:

```text
qa_wiki/
├── conversations/
├── wiki/
├── index.md
└── README.md
```

Initialize `index.md` with sections:

```markdown
# 知识库索引

## 原始问答记录

暂无。

## Wiki 条目

暂无。
```

## Save Q&A

When the user asks to save one or more turns:

1. Identify the requested turns from the current conversation. If the scope is ambiguous, make a conservative best effort and mention the scope in the final answer.
2. Create a Markdown file under `conversations/` using `YYYY-MM-DD_topic-slug.md`.
3. Preserve original questions and answers. Light cleanup is acceptable; do not rewrite the raw record into a summary.
4. Include date, title, and numbered turns.
5. Update `index.md` under `原始问答记录`.

Preferred raw record format:

```markdown
# Topic Title

时间：YYYY-MM-DD

## 第 1 轮

**问：** ...

**答：**

...
```

## Organize Wiki

When the user asks to整理 wiki,生成 wiki,更新 wiki, or summarize saved Q&A into a wiki:

1. Read the relevant raw conversation files if they already exist.
2. Create or update a topic Markdown file under `wiki/` using `topic-slug.md`.
3. Convert dialogue into durable knowledge: definitions, distinctions, causes, frameworks, examples, reusable phrasing, open questions, and next steps when present.
4. Avoid keeping chat scaffolding in the wiki unless it is useful evidence.
5. Update `index.md` under `Wiki 条目`.

Preferred wiki sections:

- `# Title`
- `## 核心判断`
- `## 概念区分` or other topic-specific framework
- `## 关键原因`
- `## 实践启示`
- `## 可复用表述`

Adjust headings to the topic; do not force irrelevant sections.

## Search Existing Knowledge

When asked whether the knowledge base contains a topic:

1. Use `rg` over `index.md`, `conversations/`, and `wiki/`.
2. Return matching files and concise findings.
3. Read the most relevant files before answering with substance.

## Install Or Refresh The Viewer

When the user asks for a page to view history/wiki, or after saving/updating entries if a viewer exists:

1. Copy files from `assets/viewer-template/` into the knowledge base root if missing or stale:
   - `viewer.html`
   - `viewer.css`
   - `viewer.js`
2. Run `scripts/sync_viewer_data.py <knowledge-base-dir>` to regenerate `kb-data.js`.
3. Tell the user to open `viewer.html` directly in a browser.

The viewer is read-only. Codex remains responsible for saving conversations and organizing wiki files.

## Data Sync Script

Use:

```bash
python3 /path/to/qa-wiki/scripts/sync_viewer_data.py /path/to/qa_wiki
```

The script reads Markdown files from `conversations/` and `wiki/`, pairs likely matching files by slug, and writes `kb-data.js` for the static viewer.

If the script pairing is imperfect, patch `kb-data.js` or adjust file slugs so related conversation and wiki files share a topic slug.
