---
DocType: Reference
Feature: Writing
HelpId: document-format
Keyword: DOC_INVALID, DOC_RAW_SCRIPT, raw html, script, sanitize, trust, yaml_error, missing_h1_title, bad_property_name, bad_property_value, frontmatter, date format
Level: basic
Order: 230
Section: Reference
Summary: The rules a source document must follow, the date formats KB4IT reads and the reasons a document is rejected.
---

# Document format

## Files {#files}

| Rule | Detail |
|---|---|
| Location | Directly in the `source/` folder of the knowledge base |
| Extension | `.md` or `.markdown` |
| Encoding | UTF-8, with or without a byte order mark |
| Line endings | LF or CRLF; both give the same page and do not trigger a rebuild when a checkout changes them |
| Published name | Same name with `.html` |
| Other files | `source/resources/` is copied to the website unchanged |

## Structure {#structure}

1. A line with `---`.
2. Properties, one `Key: value` per line, in YAML.
3. A line with `---`.
4. A level 1 heading `# Title`.
5. The body in Markdown.

The title is the first `# ` line outside code blocks: a `# comment` in a fenced or indented code block is never taken for it. That line is shown in the page header, not in the body.

## Property values {#values}

| You write | KB4IT reads |
|---|---|
| `Tag: backup` | one value, `backup` |
| `Tag: backup, postgresql` | two values |
| `Tag:` | no values |
| `Summary: "Backups: how they run"` | one value; the quotes are needed because of `: ` |
| `Summary: One, two` | one value: a `Summary` is a sentence, so its commas do not split it and it gets no property pages |
| `Bookmark: Yes`, `Since: 0.10`, `Chapter: 05` | one value, as written: every value is text, so `Yes` stays `Yes` and `0.10` stays `0.10` |

## Dates {#dates}

`Date` accepts, with an optional time (`14:30` or `14:30:00`):

| Form | Example |
|---|---|
| Year first | `2026-10-03`, `2026/10/03`, `2026.10.03` |
| Day first | `03-10-2026`, `03/10/2026`, `03.10.2026` |
| ISO with `T` | `2026-10-03T14:30:00`, `2026-10-03T14:30:00Z` |
| Compact | `20261003`, `20261003143000` |

A document without a valid date is still published. It is listed after the dated ones, with an empty date.

`Modified` is optional and takes the same forms. It is the date the document last changed, for search engines and link previews (see [Language and structured data](reference-repo-json.md#seo)). Without it, KB4IT uses the date of the last git commit of the file, or the time the file was saved. Like `Date`, it gets no property page. `kb4it verify` reports a `Modified` value it cannot read as `bad_modified_date`; the build then ignores it.

## Markdown {#markdown}

KB4IT uses [Python-Markdown](https://python-markdown.github.io/) with these extensions:

| Extension | Gives you |
|---|---|
| `extra` | tables, fenced code, footnotes, definition lists, attributes |
| `admonition` | `!!! note` blocks |
| `toc` | heading anchors; `## Heading {#my-anchor}` sets your own |
| `sane_lists` | lists that behave as you expect |

Add more extensions with the [`markdown` setting](reference-repo-json.md#markdown).

### Lists {#lists}

A nested item is indented by two, three or four spaces more than its parent; all three nest. A numbered item may be written `1.` or `1)`:

```markdown
- Linux
  - RHEL
    - RHEL 9
- Windows

1. Prepare
   1. Back up
2. Upgrade
```

Python-Markdown on its own nests only by four spaces. When a list nests an item by two or three, KB4IT moves each level to four spaces before the conversion, and the text, code and notes under an item move with it: indent them from the start of the item's text, as GitHub does. Text or code under an item moves the same way when it is indented to the item's text, such as three spaces under `1. `. A list with everything four spaces deep is never changed.

A list or a table may start right after a line of text; no blank line is needed:

```markdown
Before the change:
- Tell the users
- Check the backup
```

A numbered list does so only when it starts with 1, so a wrapped line that begins with "2026. " stays text.

A task list needs `pymdownx.tasklist`, which the sample repositories of every theme turn on. Add it to the [`markdown` setting](reference-repo-json.md#markdown) of an older repository:

```markdown
- [x] Kernel downloaded
- [ ] Kernel installed
```

Each item shows a checkbox in place of the bullet. The checkboxes are read-only.

### Code inside a note or a list {#code-in-blocks}

A fenced block inside an admonition or a list item needs `pymdownx.superfences`, which the sample repositories of every theme turn on. Indent the fence like the text around it:

````markdown
1. Update the package:

   ```bash
   dnf update kernel
   ```

2. Reboot.
````

An older repository may not have it; add it to the [`markdown` setting](reference-repo-json.md#markdown). Without it, a fence works only at the start of a line, `kb4it verify` warns with `MD_FENCE_IN_BLOCK doc=... lines=...`, and code in an item or a note is indented by four more spaces instead of fenced:

```markdown
!!! note
    Run:

        kb4it build config/repo.json
```

### Strikethrough {#strikethrough}

`~~text~~` is struck through with `pymdownx.tilde`, which the sample repositories also turn on.

### Diagrams {#diagrams}

A fenced block named `mermaid`, with the fence at the start of a line, becomes a [Mermaid](https://mermaid.js.org/) diagram. A `mermaid` fence inside another fence, an admonition or a list item stays code. Colouring from `markdown.highlight` does not touch it.

The browser draws the diagram, from files KB4IT copies to `resources/render/` in the site when at least one page has a diagram or a formula; a site without any gets no such folder. They work from disk and need no network. Only pages with a diagram load them. A diagram Mermaid cannot read shows an error in the page; the build does not fail. The diagram uses dark colours when the page background is dark (for example apphelp in dark mode), and light colours otherwise, as the page looks when it loads. The theme does not frame a diagram as a code block.

### Formulas {#formulas}

TeX between dollar signs is drawn by [KaTeX](https://katex.org/) in the browser, with the same offline files and the same rules as diagrams.

| You write | You get |
|---|---|
| `$x^2$` | A formula inside the line |
| `$$x^2$$` inside a paragraph or a list item | A display formula |
| `$$` alone on a line, TeX on the next lines, `$$` alone again | A display formula; the block may span lines |
| `\$` | A literal dollar sign |

Rules for `$...$`:

- A non-space character must follow the opening `$` and come before the closing `$`. No digit may follow the closing `$`. The text between cannot hold another `$`.
- So "costs $5 and $10" and "$5/$10" stay text, but "\$HOME/bin:\$PATH" is a formula. Write `\$HOME/bin:\$PATH` for the text.
- The formula stays inside one paragraph.

Fenced, indented and inline code never change, so a `$` in code is safe. A `$` inside an HTML tag, an autolink such as `<https://...>` or the address of an image is not a formula either.

If `pymdownx.arithmatex` or `markdown_katex` is in [`markdown.extensions`](reference-repo-json.md#markdown), KB4IT leaves `$` to that extension and its own formula handling is off. Diagrams still work.

With `"sanitize": true` diagrams and formulas are kept. The search index and the feed hold the diagram or formula source as text. See [Text between dollar signs shows as a formula](troubleshooting.md#dollar-sign) if a price turns into a formula.

## Raw HTML {#raw-html}

Markdown lets a document hold HTML, and KB4IT keeps it: a `<div>`, an embedded video, or a `<script>` reach the page as written, and a script runs for every reader. That is useful when you write alone, and a risk when others contribute: review their documents, or turn on [`"sanitize": true`](reference-repo-json.md#markdown) in the `markdown` block. It keeps what Markdown makes (text, links, images, tables, code, admonitions, task lists) and removes scripts, styles, event handlers such as `onclick`, and `javascript:` links. Titles and property values are always shown as text, whatever the setting.

While `sanitize` is off, `kb4it verify` lists the documents that hold a `<script>` or an `on...=` handler outside code, as information: `DOC_RAW_SCRIPT doc=... lines=...`.

## Why a document is rejected {#invalid}

A document KB4IT cannot read is left out of the site. The build logs `DOC_INVALID` with a reason, counts it as `invalid=` in the summary, and `kb4it verify` lists it.

| Reason | Meaning | Fix |
|---|---|---|
| `missing_frontmatter` | The file does not start with `---` | Add the property block |
| `missing_frontmatter_close` | The second `---` is missing | Close the property block |
| `invalid_frontmatter` | The block is not a list of properties | Write one `Key: value` per line |
| `yaml_error line=2 col=17 ...` | YAML cannot read a line | Look at that line; usually a value with `: ` that needs quotes |
| `missing_h1_title` | No `# Title` after the properties | Add the title line |
| `bad_property_name key=...` | A property name has no letter, digit, `-` or `_`, such as `...`, so it cannot name a page | Rename the property |
| `bad_property_value key=...` | A value of that property has none either, such as `???` | Change the value |
| `bad_modified_date value=...` | Only from `kb4it verify`: the `Modified` value is not a date KB4IT reads. The build publishes the document and ignores the value | Use a [date form KB4IT reads](#dates) |
| `reserved_name` | The file is named like a Windows device (`con`, `prn`, `aux`, `nul`, `com1` to `com9`, `lpt1` to `lpt9`), so its page cannot exist on Windows | Rename the file |

Two files whose pages differ only by letter case or extension (`Note.md` and `note.md`, or `note.md` and `note.markdown`) overwrite each other's page on macOS and Windows. The build logs `DOC_NAME_CLASH` as a warning, and `kb4it verify` reports the second file as `name_clash_with=<first>`. Rename one of them.

Set `"fail_on_invalid": true` in `repo.json` to make such a document, or a name clash, stop the build instead.
