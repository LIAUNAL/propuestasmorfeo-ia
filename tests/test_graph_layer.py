#!/usr/bin/env python3
"""The pipeline's graph layer must be served by codebase-memory-mcp (issue #14).

The dispatcher (`.claude/commands/propuesta.md`) indexes two Markdown corpora per
run with `index_repository`, `get_architecture`, `search_graph`, `query_graph`,
`index_status`, `check_index_coverage` and `delete_project`. Those are the tools
of codebase-memory-mcp, which indexes Markdown files as `document` nodes with one
node per heading. `.mcp.json` used to launch `codegraph serve --mcp` instead: a
different server that exposes neither those tools nor Markdown support, so both
indexes ended up empty ("No supported source files found ... .md").
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SERVER = "codebase-memory"
PACKAGE = re.compile(r"^codebase-memory-mcp@\d+\.\d+\.\d+$")
DISPATCHER_TOOLS = (
    "index_repository",
    "get_architecture",
    "search_graph",
    "query_graph",
    "index_status",
    "check_index_coverage",
    "delete_project",
)
MCP_CONFIGS = (
    REPO / ".mcp.json",
    REPO / ".pi" / "mcp.json",
    REPO / "src" / "morfeo" / "_kit" / ".mcp.json",
)


def _servers(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["mcpServers"]


class TestGraphLayerServer(unittest.TestCase):
    def test_mcp_json_declares_codebase_memory_pinned(self):
        server = _servers(REPO / ".mcp.json").get(SERVER)
        self.assertIsNotNone(server, f".mcp.json no declara el servidor '{SERVER}'")
        self.assertEqual(server.get("command"), "npx")
        args = server.get("args", [])
        self.assertIn("-y", args)
        self.assertTrue(
            any(PACKAGE.match(arg) for arg in args),
            f"codebase-memory-mcp debe ir con versión fijada, args={args}",
        )

    def test_no_runtime_config_launches_codegraph_for_the_corpora(self):
        for path in MCP_CONFIGS:
            if not path.is_file():
                continue
            for name, server in _servers(path).items():
                launch = " ".join([server.get("command", ""), *server.get("args", [])])
                self.assertNotIn(
                    "codegraph serve", launch,
                    f"{path.relative_to(REPO)}: '{name}' lanza codegraph, que no "
                    "indexa Markdown ni expone index_repository",
                )

    def test_ported_mcp_configs_carry_the_same_server(self):
        source = _servers(REPO / ".mcp.json")[SERVER]
        for path in MCP_CONFIGS[1:]:
            if path.is_file():
                self.assertEqual(_servers(path).get(SERVER), source, str(path))

    def test_dispatcher_names_the_declared_server_and_its_tools(self):
        text = (REPO / ".claude" / "commands" / "propuesta.md").read_text(encoding="utf-8")
        section = text.split("## Cómo usar `codebase-memory`", 1)[1].split("\n## ", 1)[0]
        self.assertIn(f"servidor MCP `{SERVER}`", section)
        self.assertNotIn("servidor MCP `codegraph`", section)
        for tool in DISPATCHER_TOOLS:
            self.assertIn(f"`{tool}", section, tool)

    def test_playbook_names_the_declared_server(self):
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(f"servidor MCP `{SERVER}`", text)
        self.assertNotIn("servidor MCP `codegraph`", text)


if __name__ == "__main__":
    unittest.main()
