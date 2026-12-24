"""Summary is free text: read whole, and never a property with pages."""

import json

import pytest

from kb4it.core.documents import parse_markdown_attributes
from tests.helpers import page, run_kb4it, write_repo


@pytest.mark.parametrize("line,value", [
    ("Summary: 8080,8443 and 1,500 GB", "8080,8443 and 1,500 GB"),
    ("Summary: [One, two]", "One, two"),
    ('Summary: "a: b, c"', "a: b, c"),
    ("Summary: ???", "???"),
])
def test_a_summary_is_read_whole(line, value):
    keys, valid, _reason, _warned = parse_markdown_attributes(f"---\n{line}\nTag: a, b\n---\n\n# T\n", "a.md")
    assert valid and keys["Summary"] == [value] and keys["Tag"] == ["a", "b"]


def test_an_empty_summary_has_no_value():
    keys, valid, _reason, _warned = parse_markdown_attributes("---\nSummary:\n---\n\n# T\n", "a.md")
    assert valid and keys["Summary"] == []


@pytest.mark.parametrize("theme", ["techdoc", "blog", "bookshelf"])
def test_a_summary_gets_no_pages(tmp_path, home, theme):
    # A long sentence without commas used to be a file name too long to write.
    pages = {"a.md": page("Alpha", Summary="word " * 80, Tag="x", Date="2026-01-01"),
             "b.md": page("Beta", Summary="Ports 8080,8443, and 1,500 GB.", Tag="x", Date="2026-01-02")}
    cfg = write_repo(tmp_path / "r", theme, pages)
    result = run_kb4it("build", cfg, cwd=tmp_path, home=home)
    assert result.returncode == 0, result.stdout
    target = tmp_path / "r" / "target"
    assert not list(target.glob("Summary*")) and (target / "Tag_x.html").exists()
    assert "Summary.html" not in (target / "properties.html").read_text(encoding="utf-8")
    assert "Ports 8080,8443, and 1,500 GB." in (target / "b.html").read_text(encoding="utf-8")


def test_a_summary_split_by_an_older_build_is_read_again(tmp_path, home):
    cfg = write_repo(tmp_path / "r", "techdoc", {"a.md": page("Alpha", Summary="Ports 8080,8443.", Tag="x")})
    assert run_kb4it("build", cfg, cwd=tmp_path, home=home).returncode == 0
    cache = next(p for p in (tmp_path / "r").rglob("*.json") if '"file_hash"' in p.read_text(encoding="utf-8"))
    data = json.loads(cache.read_text(encoding="utf-8"))
    data["document"]["a.md"]["keys"]["Summary"] = ["Ports 8080", "8443."]
    data["document"]["a.md"]["metadata_hash"] = "old"
    cache.write_text(json.dumps(data), encoding="utf-8")
    assert run_kb4it("build", cfg, cwd=tmp_path, home=home).returncode == 0
    assert "Ports 8080,8443." in (tmp_path / "r" / "target" / "a.html").read_text(encoding="utf-8")
