#!/usr/bin/env python3
"""Versioned MCP configs must not carry personal data or credentials.

The repository is public. `.mcp.json` used to set `OPENALEX_API_KEY` to a
personal email address, which every clone, the Pi port and the packaged kit
then republished. The OpenAlex server starts and answers without that variable;
an operator who wants OpenAlex's polite pool exports it in their own shell, and
the stdio server inherits it.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MCP_CONFIGS = (
    REPO / ".mcp.json",
    REPO / ".pi" / "mcp.json",
    REPO / "src" / "morfeo" / "_kit" / ".mcp.json",
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


class TestMcpConfigsCarryNoPersonalData(unittest.TestCase):
    def test_no_email_address_in_versioned_mcp_configs(self):
        for path in MCP_CONFIGS:
            if not path.is_file():
                continue
            servers = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]
            for name, server in servers.items():
                for text in _strings(server):
                    self.assertIsNone(
                        EMAIL.search(text),
                        f"{path.relative_to(REPO)}: '{name}' publica un correo",
                    )

    def test_openalex_reads_its_key_from_the_operator_environment(self):
        for path in MCP_CONFIGS:
            if not path.is_file():
                continue
            server = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["openalex"]
            self.assertNotIn(
                "OPENALEX_API_KEY", server.get("env", {}),
                f"{path.relative_to(REPO)}: la clave de OpenAlex va en el entorno "
                "del operador, no en un archivo versionado",
            )


if __name__ == "__main__":
    unittest.main()
