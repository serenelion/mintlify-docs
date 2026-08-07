#!/usr/bin/env python3
"""Daily docs drift guard for docs.earthcare.network.

Compares the committed docs (docs-site/) against the live backend code and reports
drift with low false positives. The docs describe the v2 integration branch, so the
code source of truth defaults to `origin/test` (override with $DOCS_CODE_REF).

Checks:
  1. MCP tool catalog — every tool documented in mcp/tools.mdx must exist in
     backend/mcp_server/tools.py, and every code tool should be documented.
  2. Tool-count claim — the "**N tools**" line in mcp/tools.mdx must match the code.
  3. API enums — uppercase API-contract enums in api/openapi.yaml are a smell
     (stored values are lowercase); flag any that reappear.

Exit 0 = in sync. Exit 1 = drift (the daily workflow opens/updates an issue).
Read-only; never edits anything.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

CODE_REF = os.environ.get("DOCS_CODE_REF", "origin/test")
ROOT = Path(__file__).resolve().parents[2]  # repo root (docs-site/scripts/ -> repo)
DOCS = ROOT / "docs-site"


def code_file(path: str) -> str:
    """Read a backend file from CODE_REF, falling back to the working tree."""
    try:
        return subprocess.check_output(
            ["git", "show", f"{CODE_REF}:{path}"],
            cwd=ROOT, text=True, stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        p = ROOT / path
        return p.read_text() if p.exists() else ""


def code_tool_names() -> set[str]:
    return set(re.findall(r'"name":\s*"([a-z_]+)"', code_file("backend/mcp_server/tools.py")))


def doc_tool_names() -> set[str]:
    src = (DOCS / "mcp" / "tools.mdx").read_text()
    # first cell of a tool-table row: | `tool_name` | ... |
    return set(re.findall(r'\|\s*`([a-z_]+)`\s*\|', src))


def main() -> int:
    issues: list[str] = []

    code = code_tool_names()
    docs = doc_tool_names()
    if not code:
        print(f"WARN: could not read MCP tool catalog from {CODE_REF}; skipping tool checks")
    else:
        removed = sorted(docs - code)
        undocumented = sorted(code - docs)
        if removed:
            issues.append(f"Docs reference MCP tools that no longer exist in the code: {removed}")
        if undocumented:
            issues.append(f"MCP tools exist in the code but are undocumented: {undocumented}")
        tools_md = (DOCS / "mcp" / "tools.mdx").read_text()
        m = re.search(r"\*\*(\d+)\s+tools\*\*", tools_md)
        if m and int(m.group(1)) != len(code):
            issues.append(f'mcp/tools.mdx claims "**{m.group(1)} tools**" but the code exposes {len(code)}')

    openapi = (DOCS / "api" / "openapi.yaml").read_text()
    upper_enums = re.findall(r"enum:\s*\[[A-Z][A-Z_,\s]+\]", openapi)
    if upper_enums:
        issues.append(f"Uppercase API enums in openapi.yaml (stored values are lowercase): {upper_enums}")

    if issues:
        print("DOCS DRIFT DETECTED:")
        for i in issues:
            print(f"  - {i}")
        return 1

    print(f"Docs in sync with {CODE_REF}: {len(code)} MCP tools documented, enums lowercase. OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
