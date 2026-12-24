"""Nested lists indented by two or three spaces, as most editors and GitHub write them.

python-markdown nests a list item only when it is indented by four spaces; with two,
the item silently joins its parent's list, and text or code under an item leaves it.
`ListIndentExtension` rewrites, before the block parser runs, every list that nests an
item or its content by fewer than four spaces so that each level sits four spaces deeper
than its parent, and moves the text, code and notes of each item with it. A list with
everything on four spaces is never touched, so a document written for python-markdown
renders exactly as before.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from markdown import Markdown
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

# A list item: indentation, marker, the spaces after it. "- [ ] task" is an item too.
ITEM_RE = re.compile(r"^( *)([*+-]|\d+[.)])( +|$)")
# A thematic break ("- - -", "***") is not an item.
HR_RE = re.compile(r"^ {0,3}([-*_])( *\1){2,} *$")
FENCE_RE = re.compile(r"^ *(`{3,}|~{3,})")
# The head of an admonition or of a pymdownx.details block.
BOX_RE = re.compile(r"^ *(!!!|\?\?\?\+?) *\w")
# python-markdown's indent: one nesting level, and the start of an indented code block.
TAB = 4


@dataclass
class _Item:
    """An open list item: where it starts and where its text starts, in the source and once moved."""

    src: int
    content: int
    dst: int


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _item(line: str) -> tuple[int, int] | None:
    """(indent, content column) of a list item line, or None."""
    match = ITEM_RE.match(line)
    if not match or HR_RE.match(line):
        return None
    spaces = len(match.group(3))
    # Five or more spaces after the marker start indented code; the text then starts after one.
    return len(match.group(1)), match.end(2) + (spaces if 0 < spaces <= TAB else 1)


def _closes(match: re.Match[str] | None, fence: str) -> bool:
    """True when `match` (a fence line) closes `fence`: same character, at least as long."""
    if match is None:
        return False
    mark = match.group(1)
    return mark[0] == fence[0] and len(mark) >= len(fence)


def _list_end(lines: list[str], start: int) -> int:
    """Index after the list that starts at `start`: it ends at an unindented line after a blank one."""
    fence = ''
    for index in range(start + 1, len(lines)):
        line = lines[index]
        match = FENCE_RE.match(line)
        if fence:
            fence = '' if _closes(match, fence) else fence
        elif match:
            fence = match.group(1)
        elif line.strip() and _indent(line) == 0 and _item(line) is None and not lines[index - 1].strip():
            return index
    return len(lines)


def _place(stack: list[int], indent: int) -> str:
    """Close the items an item at `indent` is not nested in; say whether it is a sibling, a child or a root."""
    while stack and indent < stack[-1]:
        stack.pop()
    if stack and indent < stack[-1] + 2:  # the same indent, or one space more
        return 'sibling'
    return 'child' if stack else 'root'


def _nests_short(block: list[str]) -> tuple[bool, bool]:
    """Whether the list nests an item, and text or code under an item, by fewer than four spaces."""
    short_content = False
    parents: list[int] = []
    contents: list[int] = []  # the content column of each parent
    fence = ''
    after_blank = False
    for line in block:
        blank, after_blank = after_blank, not line.strip()
        match = FENCE_RE.match(line)
        if fence:
            fence = '' if _closes(match, fence) else fence
            continue
        item = None if match else _item(line)
        if item is None:
            owners = [src for src, content in zip(parents, contents) if content <= _indent(line)]
            if (match or blank) and line.strip() and owners and _indent(line) - owners[-1] < TAB:
                short_content = True
            fence = match.group(1) if match else ''
            continue
        indent = item[0]
        place = _place(parents, indent)
        if place == 'child' and indent - parents[-1] < TAB:
            return True, short_content
        if place == 'sibling':
            parents.pop()
        parents.append(indent)
        del contents[len(parents) - 1:]
        contents.append(item[1])
    return False, short_content


def _shift(line: str, delta: int) -> str:
    indent = _indent(line)
    return " " * max(0, indent + delta) + line[indent:]


def _box(lines: list[str], start: int, column: int) -> tuple[list[str], int]:
    """The box that starts at `start`, moved to `column` with the lists in its body normalized; and the index after it."""
    body = _indent(lines[start]) + TAB
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or _indent(lines[end]) >= body):
        end += 1
    inner = normalize_lists([line[body:] for line in lines[start + 1:end]])
    pad = " " * (column + TAB)
    return [" " * column + lines[start].lstrip(" "), *(pad + line if line.strip() else line for line in inner)], end


def _rewrite(block: list[str], content_only: bool) -> list[str]:
    """Move every item of the list to python-markdown's four-space grid, with its content.

    content_only: the items are on the grid already, so only the content short of it moves.
    """
    out: list[str] = []
    stack: list[_Item] = []
    fence, fence_delta = '', 0
    index = 0
    while index < len(block):
        line = block[index]
        index += 1
        match = FENCE_RE.match(line)
        if fence:
            out.append(_shift(line, fence_delta) if line.strip() else line)
            fence = '' if _closes(match, fence) else fence
            continue
        item = None if match else _item(line)
        if not line.strip():
            out.append(line)
        elif item is not None:
            indent, content = item
            sources = [entry.src for entry in stack]
            place = _place(sources, indent)
            del stack[len(sources):]
            if place == 'sibling':
                dst = stack.pop().dst
            elif place == 'child':
                dst = stack[-1].dst + TAB
            else:
                dst = indent
            stack.append(_Item(indent, content, dst))
            out.append(_shift(line, dst - indent))
        else:
            indent = _indent(line)
            owners = [entry for entry in stack if entry.content <= indent]
            if not owners:  # a lazy continuation line, as python-markdown reads it
                out.append(line)
                continue
            owner = owners[-1]
            del stack[stack.index(owner) + 1:]
            if BOX_RE.match(line) and indent - owner.content < TAB:
                box, index = _box(block, index - 1, owner.dst + TAB)
                out.extend(box)
                continue
            delta = 0 if content_only and indent - owner.src >= TAB else owner.dst + TAB - owner.content
            out.append(_shift(line, delta))
            if match:
                fence, fence_delta = match.group(1), delta
    return out


def normalize_lists(lines: list[str]) -> list[str]:
    """Return `lines` with every list nested by two or three spaces moved to four."""
    out: list[str] = []
    index = 0
    fence = ''
    while index < len(lines):
        # Fenced code outside a list stays as it is; python-markdown stashes it first, but never rely on that.
        match = FENCE_RE.match(lines[index])
        if fence:
            fence = '' if _closes(match, fence) else fence
        elif match is not None:
            fence = match.group(1)
        if fence or match:
            out.append(lines[index])
            index += 1
            continue
        if BOX_RE.match(lines[index]) and _indent(lines[index]) < TAB:
            box, index = _box(lines, index, _indent(lines[index]))
            out.extend(box)
            continue
        item = _item(lines[index])
        if item is None or item[0] >= TAB:
            out.append(lines[index])
            index += 1
            continue
        end = _list_end(lines, index)
        block = lines[index:end]
        short_items, short_content = _nests_short(block)
        out.extend(_rewrite(block, not short_items) if short_items or short_content else block)
        index = end
    return out


class _ListIndentPreprocessor(Preprocessor):
    def run(self, lines: list[str]) -> list[str]:
        return normalize_lists(lines)


class ListIndentExtension(Extension):
    """python-markdown extension: nested lists may be indented by two, three or four spaces."""

    def extendMarkdown(self, md: Markdown) -> None:
        # 15: after the tabs are expanded (30), the fences (25) and the raw HTML blocks (20) are stashed.
        md.preprocessors.register(_ListIndentPreprocessor(md), "kb4it_list_indent", 15)
