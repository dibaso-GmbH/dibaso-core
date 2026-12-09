"""check_markdown_links excludes directories by their path inside the root only."""

from scripts.check_markdown_links import check_links


def test_root_below_an_excluded_dir_name_is_still_checked(tmp_path):
    root = tmp_path / "target" / "repo"
    (root / "node_modules").mkdir(parents=True)
    (root / "a.md").write_text("[ok](a.md) [x](missing.md) [web](https://x)\n")
    (root / "node_modules" / "b.md").write_text("[x](missing.md)\n")
    assert [(p.name, text) for p, _, text, _ in check_links(root)] == [("a.md", "x")]
