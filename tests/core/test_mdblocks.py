"""Lists and tables without a blank line before them, "1)" lists, and content under an item by two or three spaces."""

import pytest

from kb4it.core.mdconfig import load_settings


def _html(text, *extensions):
    html = load_settings({"markdown": {"extensions": list(extensions)}}).new_markdown().convert(text)
    return html.replace("\n", "")


@pytest.mark.parametrize("marker", ["-", "*", "+"])
def test_list_after_text(marker):
    assert _html(f"Text:\n{marker} a\n{marker} b\n") == "<p>Text:</p><ul><li>a</li><li>b</li></ul>"


def test_numbered_list_after_text():
    assert _html("Text:\n1. a\n2. b\n") == "<p>Text:</p><ol><li>a</li><li>b</li></ol>"


@pytest.mark.parametrize("line", ["2026. was a year", "-5 degrees", "1.5 GB", "    - code-like"])
def test_wrapped_text_stays_text(line):
    html = _html(f"It ended in\n{line}\n")
    assert "<li>" not in html and html.startswith("<p>It ended in") and html.count("<p>") == 1


def test_table_after_text():
    html = _html("Text:\n| a | b |\n|---|---|\n| 1 | 2 |\n")
    assert html.startswith("<p>Text:</p><table>") and html.count("<td>") == 2


def test_pipe_in_text_is_no_table():
    assert _html("Run\nps | grep x\nnow\n") == "<p>Runps | grep xnow</p>"


def test_inside_an_admonition_and_an_item():
    assert "<p>Text:</p><ul><li>a</li></ul></div>" in _html('!!! note "T"\n    Text:\n    - a\n')
    assert "<p>Text:</p><ul><li>b</li></ul></li></ul>" in _html("- a\n\n    Text:\n    - b\n")


def test_code_is_untouched():
    text = "Text:\n```text\nline\n- a\n1) b\n```\n"
    assert "line- a1) b" in _html(text) and "<li>" not in _html(text)


def test_parenthesis_list():
    assert _html("3) a\n4) b\n") == '<ol start="3"><li>a</li><li>b</li></ol>'
    assert _html("1) a\n    1) b\n2) c\n").count("<ol>") == 2


@pytest.mark.parametrize("indent", [3, 4])
@pytest.mark.parametrize("gap", ["\n", ""])
def test_fence_under_a_step_stays_in_it(indent, gap):
    pytest.importorskip("pymdownx")
    pad = " " * indent
    html = _html(f"1. Update:\n{gap}{pad}```bash\n{pad}dnf update\n{pad}```\n\n2. Reboot\n", "pymdownx.superfences")
    assert html.count("<ol") == 1 and "start=" not in html
    assert '<code class="language-bash">dnf update</code></pre></li><li>' in html


def test_text_under_an_item_stays_in_it():
    assert _html("- a\n\n  more\n\n- b\n") == "<ul><li><p>a</p><p>more</p></li><li><p>b</p></li></ul>"


@pytest.mark.parametrize("indent", [3, 4])
def test_admonition_after_a_nested_list_stays_in_the_item(indent):
    pad = " " * indent
    text = f'1. a\n   - b\n\n{pad}!!! tip "T"\n{pad}    - c\n{pad}      - d\n\n{pad}    e\n\n2. f\n'
    html = _html(text)
    assert "!!!" not in html and html.count("<ol>") == 1 and html.count("<ul>") == 3
    assert html.index("<p>e</p></div>") < html.index("<p>f</p>")


def test_code_that_looks_like_an_admonition_is_untouched():
    html = _html("- a\n  - b\n\n```\n!!! note\n    - x\n      - y\n```\n")
    assert "!!! note    - x      - y" in html


def test_prices_are_no_formula():
    assert _html("Costs $5/$10 and $x^2$.") == '<p>Costs $5/$10 and <span class="kb4it-math">x^2</span>.</p>'
