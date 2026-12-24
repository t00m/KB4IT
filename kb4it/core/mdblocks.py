"""Lists and tables right after a line of text, as GitHub and most editors read them.

python-markdown needs a blank line before a list or a table; without one, the whole block
is a paragraph. `BlockBreakExtension` ends the paragraph where the list or the table starts,
also inside admonitions and list items, and before a code block a fence extension has stashed.
It also reads "1)" as a numbered item.
As in CommonMark, only an item with text ends a paragraph, and a numbered one only when it
is number 1, so a wrapped line that starts with "2026. " stays text.
"""

from __future__ import annotations

import re
from xml.etree.ElementTree import Element, SubElement

from markdown import Markdown, util
from markdown.blockprocessors import BlockProcessor
from markdown.extensions import Extension

BREAK_RE = re.compile(r"^ {0,3}(?:[*+-]|1[.)]) +\S")
# A whole line that stands for stashed HTML, such as the code block of pymdownx.superfences.
STASH_RE = re.compile(rf"^ *{util.HTML_PLACEHOLDER_RE.pattern} *$")


class _BlockBreakProcessor(BlockProcessor):
    """Splits a paragraph before the line where a list or a table starts."""

    def _break(self, parent: Element, block: str) -> int:
        """Index of the line that starts a list or a table; 0 when the block is one paragraph."""
        lines = block.split("\n")
        registry = self.parser.blockprocessors
        table = registry["table"] if "table" in registry else None
        for index in range(1, len(lines)):
            if BREAK_RE.match(lines[index]) or STASH_RE.match(lines[index]):
                return index
            if table is not None and "|" in lines[index] and table.test(parent, "\n".join(lines[index:])):
                return index
        return 0

    def test(self, parent: Element, block: str) -> bool:
        return self._break(parent, block) > 0

    def run(self, parent: Element, blocks: list[str]) -> None:
        block = blocks.pop(0)
        index = self._break(parent, block)
        lines = block.split("\n")
        rest = lines[index:]
        self.parser.parseBlocks(parent, ["\n".join(lines[:index])])
        if STASH_RE.match(rest[0]):
            # Its own paragraph, which the stashed HTML replaces; in a tight item it would join the text.
            SubElement(parent, "p").text = rest.pop(0).strip()
        if rest:
            blocks.insert(0, "\n".join(rest))


class BlockBreakExtension(Extension):
    """python-markdown extension: a list or a table may follow a line of text without a blank line."""

    def extendMarkdown(self, md: Markdown) -> None:
        # 12: after every block that is not a paragraph, before the paragraph (10).
        md.parser.blockprocessors.register(_BlockBreakProcessor(md.parser), "kb4it_block_break", 12)
        ordered = md.parser.blockprocessors["olist"]
        for name in ("RE", "CHILD_RE", "INDENT_RE"):
            pattern = getattr(ordered, name).pattern
            setattr(ordered, name, re.compile(pattern.replace(r"\d+\.", r"\d+[.)]")))
