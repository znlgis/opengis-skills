#!/usr/bin/env python3
"""Generate the machine-readable indexes under index/.

Single source of truth:
- <category>/<skill>/SKILL.md frontmatter: name, description, category, tags.
- <category>/SKILL.md "技能列表" tables: one row per project skill with the
  Chinese one-line summary: | [skill](./skill/SKILL.md) | summary |

Generated files:
- index/CATALOG.md   full catalog grouped by category (browsing only)
- index/TAGS.md      tag -> skills table
- index/skills.json  machine index consumed by scripts/find-skill.py
  (frontmatter plus body keywords: headings, inline code and bold terms)

Usage:
    python scripts/build-index.py .            # (re)write the files
    python scripts/build-index.py . --check    # fail when files are stale (CI)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CATEGORIES = ["3d", "ai", "cad", "csharp", "demos", "gis", "iot", "others"]
ROW_RE = re.compile(r"^\|\s*\[([^\]]+)\]\(([^)]+)\)\s*\|\s*([^|]+?)\s*\|")
BT = chr(96)  # backtick, kept out of source literals for tooling reasons
KEYWORD_LIMIT = 60
HEADING_RE = re.compile(r"^#{2,4}\s+(.+)$", re.M)
CODE_SPAN_RE = re.compile(BT + r"([^" + BT + r"\n]{2,60})" + BT)
BOLD_RE = re.compile(r"\*\*([^*\n]{2,40})\*\*")

# Chinese function words produce bigrams with little retrieval signal ("一个",
# "使用", "方式"); dropping them keeps the 60-term budget for domain words.
# Keep content words such as 文件/数据/处理/开发: they carry real meaning.
CJK_KEYWORD_STOP = {
    "一个", "使用", "可以", "需要", "默认", "支持", "示例", "说明", "方式", "方法",
    "定义", "针对", "如果", "或者", "以及", "所有", "进行", "通过", "当前", "常见",
    "这样", "那样", "如何", "为什么",
}


def keyword_terms(text):
    """Latin words and CJK bigrams from one heading/code/bold fragment."""
    terms = []
    for match in re.finditer(r"[a-z0-9][a-z0-9.+#_-]*", text.lower()):
        term = match.group(0).strip("._-")
        if len(term) >= 2:
            terms.append(term)
    for match in re.finditer(r"[\u3400-\u4dbf\u4e00-\u9fff]+", text):
        run = match.group(0)
        for index in range(len(run) - 1):
            term = run[index:index + 2]
            if term not in CJK_KEYWORD_STOP:
                terms.append(term)
    return terms


def acronym_terms(text):
    """Index common acronyms spelled out in code/examples.

    Readers ask for "nts" while the docs write NetTopologySuite; "tif" while
    the docs write GeoTIFF or ``.tif``; "gdi" while the docs write GDI+.
    Keeping a tiny explicit mapping is predictable and does not broaden the
    matcher to arbitrary substrings.
    """
    lower = text.lower()
    pairs = (
        ("nts", ("nettopologysuite", "net topology suite")),
        ("tif", ("geotiff", ".tif", "tiff")),
        ("gdi", ("gdi+", "gdiplus", "gdi32")),
    )
    terms = []
    for term, needles in pairs:
        if any(needle in lower for needle in needles):
            terms.append(term)
    return terms


def extract_keywords(body, limit=KEYWORD_LIMIT):
    """Two term lists: topics the skill owns, and words it merely mentions.

    Retrieval only sees the index; API names, commands and domain words live in
    the body. Headings, inline code and bold lead-ins name the tool surface, so
    they are "topics" and outrank prose. Prose still contributes so a request
    phrased in domain words ("叠加", "重投影") can reach the right skill, but a
    skill that only mentions a tool in passing must not win the query.
    """
    topic_chunks = HEADING_RE.findall(body) + CODE_SPAN_RE.findall(body) + BOLD_RE.findall(body)
    topics = {}
    for chunk in topic_chunks:
        for term in keyword_terms(chunk):
            topics[term] = topics.get(term, 0) + 1
    for term in acronym_terms(body):
        topics[term] = topics.get(term, 0) + 1
    mentions = {}
    for term in keyword_terms(body):
        if term not in topics:
            mentions[term] = mentions.get(term, 0) + 1
    ranked_topics = sorted(topics.items(), key=lambda item: (-item[1], item[0]))
    ranked_mentions = sorted(mentions.items(), key=lambda item: (-item[1], item[0]))
    return (
        [term for term, _count in ranked_topics[:limit]],
        [term for term, _count in ranked_mentions[:limit]],
    )


class BuildError(Exception):
    pass


def split_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return lines[1:index], "\n".join(lines[index + 1:])
    return None


def parse_scalar(raw):
    value = raw.strip()
    if not value:
        return ""
    if value[0] == '"' and len(value) >= 2 and value[-1] == '"':
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if value[0] == "'" and len(value) >= 2 and value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def parse_frontmatter(lines, path):
    fields = {}
    metadata = {}
    in_metadata = False
    metadata_indent = 0
    seen_top = set()
    seen_metadata = set()
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        match = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):(.*)$", stripped)
        if in_metadata and indent > metadata_indent and match:
            key = match.group(1)
            if key in seen_metadata:
                raise BuildError(str(path) + ": duplicate metadata key " + repr(key))
            seen_metadata.add(key)
            metadata[key] = parse_scalar(match.group(2))
            continue
        if not match:
            raise BuildError(str(path) + ": unparsable frontmatter line: " + repr(line))
        key, raw = match.group(1), match.group(2)
        if key in seen_top:
            raise BuildError(str(path) + ": duplicate frontmatter field " + repr(key))
        seen_top.add(key)
        if key == "metadata":
            in_metadata = True
            metadata_indent = indent
            if raw.strip():
                raise BuildError(str(path) + ": metadata must be a nested map")
            continue
        in_metadata = False
        fields[key] = parse_scalar(raw)
    return fields, metadata


def clean_zh(text):
    return re.sub(r"\*\*", "", text).strip()


def load_category_table(category, root):
    """Return [(name, zh)] in table order for one category index."""
    path = root / category / "SKILL.md"
    if not path.is_file():
        raise BuildError(category + ": missing category index SKILL.md")
    text = path.read_text(encoding="utf-8")
    parsed = split_frontmatter(text)
    if parsed is None:
        raise BuildError(str(path) + ": missing frontmatter")
    _, body = parsed
    rows = []
    seen = set()
    for line in body.splitlines():
        match = ROW_RE.match(line)
        if not match:
            continue
        name, href, zh = match.group(1), match.group(2), clean_zh(match.group(3))
        href = href.split("#", 1)[0].strip()
        expected = "./" + name + "/SKILL.md"
        if href != expected:
            raise BuildError(category + "/SKILL.md: row for " + name + " points at " + href + " (expected " + expected + ")")
        if name in seen:
            raise BuildError(category + "/SKILL.md: duplicate row for " + name)
        seen.add(name)
        rows.append((name, zh))
    return rows


def collect_skills(root):
    entries = []
    for category in CATEGORIES:
        rows = load_category_table(category, root)
        if not rows:
            raise BuildError(category + "/SKILL.md: empty skill table")
        table_names = {name for name, _ in rows}
        on_disk = {p.parent.name for p in (root / category).glob("*/SKILL.md")}
        missing = sorted(on_disk - table_names)
        extra = sorted(table_names - on_disk)
        if missing:
            raise BuildError(category + "/SKILL.md misses skills: " + ", ".join(missing))
        if extra:
            raise BuildError(category + "/SKILL.md lists unknown skills: " + ", ".join(extra))
        for name, zh in rows:
            skill_md = root / category / name / "SKILL.md"
            text = skill_md.read_text(encoding="utf-8")
            parsed = split_frontmatter(text)
            if parsed is None:
                raise BuildError(str(skill_md) + ": missing frontmatter")
            fields, metadata = parse_frontmatter(parsed[0], skill_md)
            if fields.get("name") != name:
                raise BuildError(str(skill_md) + ": frontmatter name " + repr(fields.get("name")) + " != " + name)
            if metadata.get("category") != category:
                raise BuildError(str(skill_md) + ": metadata.category " + repr(metadata.get("category")) + " != " + category)
            tags = [part.strip() for part in metadata.get("tags", "").split(",") if part.strip()]
            if not tags:
                raise BuildError(str(skill_md) + ": metadata.tags is empty")
            description = fields.get("description", "")
            if not description:
                raise BuildError(str(skill_md) + ": description is empty")
            keywords, mentions = extract_keywords(parsed[1])
            entries.append({
                "name": name,
                "category": category,
                "path": category + "/" + name + "/SKILL.md",
                "zh": zh,
                "tags": tags,
                "description": description,
                "keywords": keywords,
                "mentions": mentions,
            })
    return entries


def render_catalog(entries):
    counts = {}
    for entry in entries:
        counts[entry["category"]] = counts.get(entry["category"], 0) + 1
    total = len(entries)
    summary = " · ".join(category + " " + str(counts.get(category, 0)) for category in CATEGORIES)
    lines = [
        "# 技能总目录",
        "",
        "> **生成文件，请勿手工编辑。** 由 " + BT + "scripts/build-index.py" + BT + " 从各分类索引与 SKILL.md frontmatter 生成。",
        "> 更新：" + BT + "python scripts/build-index.py ." + BT + "；CI 使用 " + BT + "--check" + BT + " 校验是否最新。",
        ">",
        "> 技能总数：" + str(total) + "（" + summary + "）。本文件用于浏览与检索兜底，AI 默认不应整篇加载。",
        "",
    ]
    for category in CATEGORIES:
        group = [entry for entry in entries if entry["category"] == category]
        lines.append("## " + category + "（" + str(len(group)) + "）")
        lines.append("")
        lines.append("| 技能 | 简介 | 关键标签 | 路径 |")
        lines.append("|------|------|---------|------|")
        for entry in group:
            tags = " ".join(BT + tag + BT for tag in entry["tags"])
            lines.append("| [" + entry["name"] + "](../" + entry["path"] + ") | " + entry["zh"] + " | " + tags + " | " + entry["path"] + " |")
        lines.append("")
    return "\n".join(lines) + "\n"


def render_tags(entries):
    by_tag = {}
    for entry in entries:
        for tag in entry["tags"]:
            by_tag.setdefault(tag, []).append(entry["name"])
    ordered = sorted(by_tag.items(), key=lambda item: (-len(item[1]), item[0]))
    lines = [
        "# 标签索引",
        "",
        "> **生成文件，请勿手工编辑。** 由 " + BT + "scripts/build-index.py" + BT + " 从 SKILL.md frontmatter 的 " + BT + "metadata.tags" + BT + " 生成。",
        "> 更新：" + BT + "python scripts/build-index.py ." + BT + "；CI 使用 " + BT + "--check" + BT + " 校验是否最新。",
        ">",
        "> 共 " + str(len(ordered)) + " 个标签。优先用 " + BT + "python scripts/find-skill.py <关键词>" + BT + " 检索。",
        "",
        "| 标签 | 相关技能 |",
        "|------|---------|",
    ]
    for tag, names in ordered:
        lines.append("| " + BT + tag + BT + " | " + ", ".join(sorted(names)) + " |")
    return "\n".join(lines) + "\n"


def render_json(entries):
    payload = {
        "version": 1,
        "generatedBy": "scripts/build-index.py",
        "total": len(entries),
        "skills": entries,
    }
    return json.dumps(payload, ensure_ascii=False, indent=1) + "\n"


def render_all(root):
    entries = collect_skills(root)
    return {
        root / "index" / "CATALOG.md": render_catalog(entries),
        root / "index" / "TAGS.md": render_tags(entries),
        root / "index" / "skills.json": render_json(entries),
    }


def main():
    parser = argparse.ArgumentParser(description="Generate index/CATALOG.md, index/TAGS.md and index/skills.json.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--check", action="store_true", help="fail when the generated files are stale")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    try:
        outputs = render_all(root)
    except BuildError as error:
        print("index build failed: " + str(error), file=sys.stderr)
        return 1
    stale = []
    for path, content in outputs.items():
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            stale.append(path)
    if args.check:
        if stale:
            print("index files are stale; run: python scripts/build-index.py .", file=sys.stderr)
            for path in stale:
                print("- " + str(path.relative_to(root)), file=sys.stderr)
            return 1
        print("index files are up to date: " + str(len(outputs)) + " files")
        return 0
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
    print("index written: " + ", ".join(str(path.relative_to(root)) for path in outputs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
