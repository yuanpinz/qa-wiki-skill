#!/usr/bin/env python3
"""Build kb-data.js for a file-based QA wiki viewer."""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: sync_viewer_data.py <qa_wiki_dir>", file=sys.stderr)
        return 2

    root = Path(sys.argv[1]).expanduser().resolve()
    conversations_dir = root / "conversations"
    wiki_dir = root / "wiki"
    if not conversations_dir.exists() or not wiki_dir.exists():
        print(f"Missing conversations/ or wiki/ under {root}", file=sys.stderr)
        return 1

    conversations = [p for p in conversations_dir.glob("*.md") if p.is_file()]
    wikis = [p for p in wiki_dir.glob("*.md") if p.is_file()]

    wiki_by_slug = {topic_slug(path): path for path in wikis}
    used_wikis: set[Path] = set()
    entries = []

    for conversation in sorted(conversations):
        conv_text = conversation.read_text(encoding="utf-8")
        slug = topic_slug(conversation)
        wiki = wiki_by_slug.get(slug)
        if wiki:
            used_wikis.add(wiki)
        wiki_text = wiki.read_text(encoding="utf-8") if wiki else ""
        entries.append(build_entry(slug, conversation, conv_text, wiki, wiki_text))

    for wiki in sorted(path for path in wikis if path not in used_wikis):
        wiki_text = wiki.read_text(encoding="utf-8")
        slug = topic_slug(wiki)
        entries.append(build_entry(slug, None, "", wiki, wiki_text))

    payload = {"generatedAt": date.today().isoformat(), "entries": entries}
    output = "window.QA_WIKI_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    (root / "kb-data.js").write_text(output, encoding="utf-8")
    print(f"Wrote {root / 'kb-data.js'} with {len(entries)} entries")
    return 0


def build_entry(slug: str, conversation: Path | None, conv_text: str, wiki: Path | None, wiki_text: str) -> dict:
    title = first_heading(wiki_text) or first_heading(conv_text) or title_from_slug(slug)
    text_for_meta = "\n".join(part for part in [conv_text, wiki_text] if part)
    return {
        "id": slug,
        "title": normalize_title(title),
        "date": extract_date(conv_text) or extract_date_from_name(conversation or wiki) or date.today().isoformat(),
        "tags": infer_tags(title, text_for_meta),
        "summary": summarize(wiki_text or conv_text),
        "conversation": {
            "path": relative_path(conversation),
            "rounds": count_rounds(conv_text),
            "content": conv_text,
        },
        "wiki": {
            "path": relative_path(wiki),
            "content": wiki_text,
        },
    }


def topic_slug(path: Path) -> str:
    stem = path.stem.lower()
    stem = re.sub(r"^\d{4}-\d{2}-\d{2}[_-]+", "", stem)
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", stem).strip("-") or "untitled"


def first_heading(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", title).strip()


def title_from_slug(slug: str) -> str:
    return slug.replace("-", " ").strip().title() or "Untitled"


def extract_date(text: str) -> str:
    match = re.search(r"时间[:：]\s*(\d{4}-\d{2}-\d{2})", text)
    return match.group(1) if match else ""


def extract_date_from_name(path: Path | None) -> str:
    if not path:
        return ""
    match = re.match(r"(\d{4}-\d{2}-\d{2})", path.stem)
    return match.group(1) if match else ""


def count_rounds(text: str) -> int:
    return len(re.findall(r"^##\s+第\s*\d+\s*轮", text, flags=re.MULTILINE)) or text.count("**问：**")


def summarize(text: str) -> str:
    lines = []
    for line in text.splitlines():
        stripped = re.sub(r"^[#*\-\s]+", "", line).strip()
        if len(stripped) >= 18 and not stripped.startswith("|"):
            lines.append(stripped)
        if len(lines) >= 2:
            break
    return " ".join(lines)[:160] or "暂无摘要。"


def infer_tags(title: str, text: str) -> list[str]:
    candidates: list[str] = []
    stopwords = {"时间", "核心判断", "概念区分", "关键原因", "实践启示", "可复用表述"}
    source = title + "\n" + "\n".join(re.findall(r"^#{1,3}\s+(.+)$", text, flags=re.MULTILINE))

    for token in re.findall(r"[A-Z][A-Z0-9+-]{1,}|[A-Za-z][A-Za-z0-9+-]{2,}", source):
        add_tag(candidates, token)

    for heading in re.findall(r"[\u4e00-\u9fff]{2,}", source):
        for token in re.split(r"[与和及：:，,、\s]+", heading):
            if 2 <= len(token) <= 6 and token not in stopwords:
                add_tag(candidates, token)
            if len(candidates) >= 8:
                return candidates
    return candidates


def add_tag(candidates: list[str], token: str) -> None:
    if token and token not in candidates and len(candidates) < 8:
        candidates.append(token)


def relative_path(path: Path | None) -> str:
    if not path:
        return ""
    parent = path.parent.name
    return f"{parent}/{path.name}"


if __name__ == "__main__":
    raise SystemExit(main())
