import re
from pathlib import Path

content = Path("rewrite_tmp1.yaml").read_text()

# We need to restructure the architecture/phases outline so it flows as requested:
# 1. Expand and correct current workflow engine (A phases, H phases, I phases)
# 2. Extension approval through it (B, C, D, E, F, G phases)

# Let's fix the comments above phases block
replacement = """
# ─────────────────────────────────────────────────────────────────────────────
# PHASES (Restructured for Architectural Dependency)
# ─────────────────────────────────────────────────────────────────────────────
phases:

  # ── PART 1: Expand and Correct the Workflow Engine (Substrate) ──────────────
"""
content = re.sub(r"# ───────────────*\n# PHASES\n# ───────────────*\nphases:", replacement, content)

content = content.replace(
    "  # ── A. Generic engine additions (reusable, not extension-specific) ──────────",
    "  # ── A. Generic engine additions (Runtime Substrate) ──────────",
)

# Move H phases right after A phases
Path("rewrite_tmp2.yaml").write_text(content)
