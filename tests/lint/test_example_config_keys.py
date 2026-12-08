"""settings.toml.example and .env.example list only keys something reads, and tls_mode matches the Caddyfile snippets (plan 193 BUG-24)."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
READERS = ("apps", "libs", "compose", "infra", "scripts")
SUFFIXES = {".py", ".ts", ".svelte", ".yml", ".yaml", ".toml", ".sh", ""}


def _example_keys() -> set[str]:
    toml = (REPO / "settings.toml.example").read_text(encoding="utf-8")
    env = (REPO / ".env.example").read_text(encoding="utf-8")
    return set(re.findall(r"^([a-z_0-9]+)\s*=", toml, re.MULTILINE)) | set(
        re.findall(r"^#?\s?([A-Z_0-9]+)=", env, re.MULTILINE)
    )


def test_every_example_config_key_is_read() -> None:
    corpus = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for root in READERS
        for path in (REPO / root).rglob("*")
        if path.is_file()
        and path.suffix in SUFFIXES
        and "node_modules" not in path.parts
        and "extracted_skills" not in path.parts
    )
    dead = sorted(k for k in _example_keys() if not re.search(rf"\b{k}\b", corpus, re.IGNORECASE))
    assert dead == []


def test_tls_mode_options_match_caddy_snippets() -> None:
    caddy = (REPO / "infra" / "caddy" / "Caddyfile").read_text(encoding="utf-8")
    toml = (REPO / "settings.toml.example").read_text(encoding="utf-8")
    documented = re.search(r"^tls_mode\s*=.*#\s*(.+)$", toml, re.MULTILINE).group(1)
    assert set(re.findall(r"\w+", documented)) == set(
        re.findall(r"^\(tls_(\w+)\)", caddy, re.MULTILINE)
    )
