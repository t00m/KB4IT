#!/usr/bin/env python3
"""Write kb4it/resources/themes/techdoc/contract.json: what an editor of techdoc documents must agree on with KB4IT.

It holds the properties, their values, the date keys, the skeletons, and Markdown and frontmatter
examples with the result KB4IT gives. Editors such as syspad keep a copy and test against it.
Usage: python scripts/devel/contract.py [--check]   (--check: write nothing, exit 1 when the file is out of date)
"""

import argparse
import json
import logging
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from kb4it.core.dateclass import DOWNTIME_KEY, DOWNTIME_VALUES, RESERVED_DATES  # noqa: E402
from kb4it.core.dates import guess_datetime  # noqa: E402
from kb4it.core.documents import TEXT_KEYS, parse_markdown_attributes  # noqa: E402
from kb4it.core.mdconfig import load_settings  # noqa: E402

TECHDOC = ROOT / "kb4it" / "resources" / "themes" / "techdoc"
SKILL = ROOT / "kb4it" / "resources" / "skills" / "kb4itdoc" / "SKILL.md"
CONTRACT = TECHDOC / "contract.json"
# Raised when a key of the file changes its meaning or goes away; new keys and cases do not raise it.
FORMAT = 1

MARKDOWN = {
    "admonition": '!!! note "Backups"\n    Run the **backup** first.\n\nAfter.\n',
    "admonition after text": "Text.\n!!! tip\n    Do it.\n",
    "admonition in a list item": "- a\n\n    !!! warning \"Risk\"\n        Careful.\n\n- b\n",
    "admonition after a nested list": "1. a\n   - b\n\n    !!! tip \"T\"\n        c\n\n2. d\n",
    "admonition with a nested list": "!!! tip \"T\"\n    - a\n      - b\n",
    "admonition without a title": '!!! note ""\n    Text.\n',
    "code after text": "Run:\n```bash\nls\n```\n",
    "code in a step, three spaces": "1. Update:\n\n   ```bash\n   dnf update\n   ```\n\n2. Reboot.\n",
    "code in a step, four spaces": "1. Update:\n\n    ```bash\n    dnf update\n    ```\n\n2. Reboot.\n",
    "code in a step, no blank line": "1. Update:\n   ```bash\n   dnf update\n   ```\n2. Reboot.\n",
    "code in a task box": "- [ ] Update:\n\n   ```bash\n   dnf update\n   ```\n\n- [ ] Reboot.\n",
    "code in an admonition": "!!! note \"Run\"\n    ```bash\n    ls\n    ```\n",
    "code with list marks": "```text\nline\n- a\n1) b\n!!! note\n```\n",
    "emphasis": "*a* **b** `c` snake_case_word\n",
    "headings": "# One\n\n## Two\n\n### Three\n",
    "image and link": "![Alt](resources/images/a.png) and [Text](20261201_193400-infra.md)\n",
    "indented code": "Text:\n\n    ls\n",
    "list after text": "Before:\n- a\n- b\n",
    "list in an admonition after text": '!!! note "T"\n    Before:\n    - a\n    - b\n',
    "nested list, two spaces": "- a\n  - b\n    - c\n- d\n",
    "nested list, four spaces": "- a\n    - b\n- c\n",
    "numbered list after text": "Before:\n1. a\n2. b\n",
    "numbered list from three": "3. a\n4. b\n",
    "numbered list with parentheses": "1) a\n2) b\n",
    "paragraph in a list item": "- a\n\n  more\n\n- b\n",
    "prices": "It costs $5/$10 or $5 and $10.\n",
    "quote": "> Quoted.\n\nText.\n",
    "strikethrough": "~~old~~ new, in ~/a and ~/b\n",
    "table": "| a | b |\n|---|---|\n| 1 | 2 |\n",
    "table after text": "Values:\n| a | b |\n|---|---|\n| 1 | 2 |\n",
    "task list": "- [ ] a\n- [x] b\n",
    "wrapped text with a number": "It ended in\n2026. It was cold.\n",
}

FRONTMATTER = {
    "plain": "Author: Tomas\nTag: a, b",
    "accents": "Author: Tomás",
    "block list": "Tag:\n  - a\n  - b",
    "block list without indent": "Tag:\n- a\n- b",
    "inline list": "Tag: [a, b]",
    "inline list with quotes": "Tag: ['a', \"b c\"]",
    "quoted, with a colon": 'Tag: "a: b"',
    "quoted, with a comma": 'Tag: "a, b"',
    "single quotes": "Tag: 'it''s'",
    "comment": "Tag: a # note",
    "comment line": "# note\nTag: a",
    "hash inside a word": "Tag: a#b",
    "colon inside a word": "Tag: a:b",
    "colon and space": "Tag: a: b",
    "colon at the end": "Tag: a:",
    "colon without a space": "Tag:a",
    "dash": "Tag: -",
    "dash and space": "Tag: - a",
    "dash word": "Tag: -a",
    "question and space": "Tag: ? a",
    "question marks": "Tag: ???",
    "percent": "Tag: %a",
    "star": "Tag: *a",
    "ampersand": "Tag: &a",
    "exclamation": "Tag: '!a'",
    "at": "Tag: '@a'",
    "at, no quotes": "Tag: @a",
    "backquote": "Tag: `a`",
    "closing bracket": "Tag: ]a",
    "open bracket": "Tag: [a",
    "leading comma": "Tag: ',a'",
    "leading comma, no quotes": "Tag: ,a",
    "equals": "Tag: =",
    "text after a quote": 'Tag: "a", b',
    "open quote": 'Tag: "a',
    "tab inside": "Tag: a\tb",
    "tab indent": "Tag: a\n\tb",
    "empty": "Tag:",
    "empty items": "Tag: a,, b",
    "repeated value": "Tag: a, b, a",
    "repeated key": "Tag: a\nTag: b",
    "null": "Tag: null",
    "tilde": "Tag: ~",
    "quoted null": 'Tag: "null"',
    "boolean": "Downtime: Yes",
    "number": "Tag: 007",
    "date": "Date: 2026-12-23 09:30",
    "folded": "Tag: >\n  a\n  b",
    "continued line": "Tag: a\n  b",
    "space before the colon": "Tag : a",
    "text key with commas": "Summary: 8080,8443 and 1,500 GB",
    "text key as a list": "Summary: [One, two]",
    "path": "Filesystem: /var/log, /usr",
}

DOCUMENTS = {
    "good": "---\nTag: a\n---\n\n# T\n",
    "empty metadata": "---\n---\n\n# T\n",
    "no metadata": "# T\n",
    "never closed": "---\nTag: a\n\n# T\n",
    "closed with dots": "---\nTag: a\n...\n\n# T\n",
    "no title": "---\nTag: a\n---\n\nText.\n",
    "blank line after the opening": "---\n\nTag: a\n---\n\n# T\n",
}

DATES = ["2026-12-23", "2026-12-23 09:30", "2026-12-23 09:30:15", "2026/12/23", "2026.12.23", "23.12.2026", "23/12/2026",
         "20261223", "2026-12-23T09:30", "2026-12-23T09:30:15Z", "2026-13-01", "2026-12", "tomorrow", "12/23/2026"]

SKIPPED = {"thead", "tbody", "span", "label", "colgroup", "col", "sup"}
VOID = {"img", "input", "br", "hr"}


class _Outline(HTMLParser):
    """The structure of a fragment, without what depends on the renderer: attributes, wrappers, tight or loose lists."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack = [], []

    def _hidden(self, tag):
        return tag in SKIPPED or (tag == "p" and "li" in self.stack) or (tag == "code" and "pre" in self.stack)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if not self._hidden(tag):
            name = tag
            if tag == "ol" and attrs.get("start", "1") != "1":
                name = f"ol {attrs['start']}"
            elif tag == "input":
                name = "input checked" if "checked" in attrs else "input"
            self.out.append(f"<{name}>")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID or tag not in self.stack:
            return
        while self.stack.pop() != tag:
            pass
        if not self._hidden(tag):
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        text = " ".join(data.split())
        if text:
            self.out.append(text)


def outline(html):
    """Tags and text of an HTML fragment, one string per piece; two renderers that agree give the same list."""
    parser = _Outline()
    parser.feed(html)
    parser.close()
    return parser.out


def _table(heading):
    section = SKILL.read_text(encoding="utf-8").split(heading, 1)[1]
    rows = re.search(r"((?:^\|.*\|\n)+)", section, re.MULTILINE).group(1).splitlines()[2:]
    return [[cell.strip().strip("`") for cell in row.strip("|").split("|")] for row in rows]


def _suggested():
    """The values of Section 12 of the kb4itdoc skill; a note in italics is not a value."""
    found = {key: re.sub(r"\*\(.*?\)\*", "", values).strip() for key, values in _table("## 12. Known Property Vocabulary")}
    return {key: [v.strip() for v in values.split(",")] for key, values in found.items() if values}


def _frontmatter_result(text):
    keys, valid, reason, _warned = parse_markdown_attributes(text, "case.md")
    keys.pop("Title", None)
    return {"valid": valid, "reason": "" if valid else reason.split(" ")[0], "properties": keys}


def build():
    """The contract as a dict."""
    theme = json.loads((TECHDOC / "theme.json").read_text(encoding="utf-8"))
    known = theme["quality"]["known_values"]
    skeletons = {path.name.removesuffix("-SKELETON.md").capitalize(): path.read_text(encoding="utf-8")
                 for path in sorted((TECHDOC / "templates" / "skeletons").glob("*-SKELETON.md"))}
    keys = {name: re.findall(r"^(\w+):", text.split("---")[1], re.MULTILINE) for name, text in skeletons.items()}
    mandatory = sorted(set.intersection(*map(set, keys.values())))
    suggested = _suggested()
    others = {key for group in theme["info_groups"] for key in group["keys"]} | set(suggested) | {"Priority"}
    others |= {key for listed in keys.values() for key in listed} | set(RESERVED_DATES)
    settings = json.loads((TECHDOC / "apps" / "default" / "config" / "repo.json").read_text(encoding="utf-8"))["markdown"]
    markdown = load_settings({"markdown": settings})
    logging.disable(logging.CRITICAL)
    try:
        frontmatter = {name: {"text": f"---\n{text}\n---\n\n# T\n"} for name, text in FRONTMATTER.items()}
        frontmatter |= {name: {"text": text} for name, text in DOCUMENTS.items()}
        for case in frontmatter.values():
            case.update(_frontmatter_result(case["text"]))
    finally:
        logging.disable(logging.NOTSET)
    return {
        "about": "Generated by scripts/devel/contract.py of KB4IT. Do not edit.",
        "format": FORMAT,
        "theme": theme["id"],
        "properties": {"mandatory": mandatory, "other": sorted(others - set(mandatory)),
                       "text": list(TEXT_KEYS)},
        "values": {"closed": known, "suggested": suggested | {DOWNTIME_KEY: list(DOWNTIME_VALUES)}},
        "work_categories": theme["quality"]["work_categories"],
        "dates": {
            "keys": {name: {"group": key.group, "closes": key.closes} for name, key in RESERVED_DATES.items()},
            "values": {value: (found.isoformat() if (found := guess_datetime(value)) else None) for value in DATES},
        },
        "skeletons": skeletons,
        "markdown": {
            "settings": settings,
            "cases": {name: {"text": text, "outline": outline(markdown.new_markdown().convert(text))}
                      for name, text in MARKDOWN.items()},
        },
        "frontmatter": frontmatter,
    }


def render():
    """The text of the file."""
    return json.dumps(build(), indent=2, ensure_ascii=False) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when the file is out of date")
    args = parser.parse_args(argv)
    text = render()
    if args.check:
        same = CONTRACT.is_file() and CONTRACT.read_text(encoding="utf-8") == text
        print("contract.json is up to date" if same else "contract.json is out of date: run python scripts/devel/contract.py")
        return 0 if same else 1
    CONTRACT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {CONTRACT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
