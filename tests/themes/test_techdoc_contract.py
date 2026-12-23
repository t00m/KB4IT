"""contract.json, which editors such as syspad copy, says what this KB4IT does."""

import importlib.util
import json

import pytest

from tests.helpers import ROOT, techdoc_module

spec = importlib.util.spec_from_file_location("contract_script", ROOT / "scripts" / "devel" / "contract.py")
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)
CONTRACT = json.loads(script.CONTRACT.read_text(encoding="utf-8"))


def test_the_file_is_up_to_date():
    pytest.importorskip("pymdownx")
    message = "review the change, run python scripts/devel/contract.py and refresh the copy in syspad"
    assert script.render() == script.CONTRACT.read_text(encoding="utf-8"), message


def test_mandatory_properties_are_the_core_keys_and_the_summary():
    assert CONTRACT["properties"]["mandatory"] == sorted({*techdoc_module("quality").CORE_KEYS, "Summary"})


@pytest.mark.parametrize("name", sorted(CONTRACT["markdown"]["cases"]))
def test_no_example_leaves_markdown_marks_in_the_text(name):
    pieces, code = [], False
    for piece in CONTRACT["markdown"]["cases"][name]["outline"]:
        code = piece == "<pre>" or (code and piece != "</pre>")
        if not code:
            pieces.append(piece)
    assert not [p for p in pieces if any(mark in p for mark in ("```", "~~", "!!!", "**", "|", "[ ]"))]


def test_outline_ignores_what_the_renderer_chooses():
    tight = script.outline('<ul class="x">\n<li>a</li>\n</ul>')
    assert tight == script.outline("<ul><li><p>a</p></li></ul>") == ["<ul>", "<li>", "a", "</li>", "</ul>"]
    assert script.outline('<ol start="3"><li>a &amp; b</li></ol>') == ["<ol 3>", "<li>", "a & b", "</li>", "</ol>"]


def test_check_says_when_the_file_is_old(tmp_path, monkeypatch, capsys):
    old = tmp_path / "contract.json"
    old.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(script, "CONTRACT", old)
    assert script.main(["--check"]) == 1
    assert "out of date" in capsys.readouterr().out
    assert old.read_text(encoding="utf-8") == "{}"
