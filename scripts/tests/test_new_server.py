import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.new_server import ScaffoldError, add_server, remove_server


class NewServerScaffoldTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        (self.root / "templates" / "server").mkdir(parents=True)
        (self.root / "servers").mkdir()
        (self.root / "infrastructure" / "inspector").mkdir(parents=True)
        (self.root / "templates" / "server" / "server.py").write_text(
            "server = '__DISPLAY_NAME__' # __PACKAGE_NAME__",
            encoding="utf-8",
        )
        (self.root / "compose.yaml").write_text(
            """services:
  # BEGIN MCP SERVER SERVICES
  # END MCP SERVER SERVICES
  inspector:
    # BEGIN MCP SERVER DEPENDENCIES
    # END MCP SERVER DEPENDENCIES
""",
            encoding="utf-8",
        )
        (self.root / "infrastructure" / "inspector" / "mcp.json").write_text(
            '{"mcpServers": {}}',
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    @patch("scripts.new_server.subprocess.run")
    def test_creates_project_and_registers_compose_and_inspector(self, run_uv_lock) -> None:
        server_dir = add_server(self.root, "weather-tool")

        self.assertTrue((server_dir / "server.py").is_file())
        self.assertIn(
            "server = 'Weather Tool' # weather_tool",
            (server_dir / "server.py").read_text(encoding="utf-8"),
        )
        compose = (self.root / "compose.yaml").read_text(encoding="utf-8")
        self.assertIn("weather-tool-server:", compose)
        self.assertIn("weather-tool-server:\n        condition: service_healthy", compose)
        config = json.loads(
            (self.root / "infrastructure" / "inspector" / "mcp.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            config["mcpServers"]["weather-tool"]["url"],
            "http://weather-tool-server:8000/mcp",
        )
        run_uv_lock.assert_called_once()

    @patch("scripts.new_server.subprocess.run")
    def test_rejects_non_kebab_case_names_before_writing(self, run_uv_lock) -> None:
        with self.assertRaises(ScaffoldError):
            add_server(self.root, "Weather Tool")

        self.assertEqual(list((self.root / "servers").iterdir()), [])
        run_uv_lock.assert_not_called()

    @patch("scripts.new_server.subprocess.run")
    def test_rejects_duplicate_directory_before_writing(self, run_uv_lock) -> None:
        (self.root / "servers" / "weather").mkdir()

        with self.assertRaises(ScaffoldError):
            add_server(self.root, "weather")

        run_uv_lock.assert_not_called()

    @patch("scripts.new_server.subprocess.run")
    def test_multiple_scaffolds_append_without_replacing_existing_servers(self, run_uv_lock) -> None:
        add_server(self.root, "weather")
        add_server(self.root, "notes")

        compose = (self.root / "compose.yaml").read_text(encoding="utf-8")
        config = json.loads(
            (self.root / "infrastructure" / "inspector" / "mcp.json").read_text(encoding="utf-8")
        )
        self.assertIn("weather-server:", compose)
        self.assertIn("notes-server:", compose)
        self.assertEqual(set(config["mcpServers"]), {"weather", "notes"})

    @patch("scripts.new_server.subprocess.run")
    def test_removes_incomplete_project_when_uv_lock_fails(self, run_uv_lock) -> None:
        run_uv_lock.side_effect = subprocess.CalledProcessError(1, ["uv", "lock"])
        original_compose = (self.root / "compose.yaml").read_text(encoding="utf-8")
        original_config = (self.root / "infrastructure" / "inspector" / "mcp.json").read_text(
            encoding="utf-8"
        )

        with self.assertRaises(subprocess.CalledProcessError):
            add_server(self.root, "weather")

        self.assertFalse((self.root / "servers" / "weather").exists())
        self.assertEqual((self.root / "compose.yaml").read_text(encoding="utf-8"), original_compose)
        self.assertEqual(
            (self.root / "infrastructure" / "inspector" / "mcp.json").read_text(encoding="utf-8"),
            original_config,
        )

    @patch("scripts.new_server.subprocess.run")
    def test_removes_one_server_without_unregistering_others(self, run_uv_lock) -> None:
        add_server(self.root, "weather")
        add_server(self.root, "notes")

        remove_server(self.root, "weather")

        compose = (self.root / "compose.yaml").read_text(encoding="utf-8")
        config = json.loads(
            (self.root / "infrastructure" / "inspector" / "mcp.json").read_text(encoding="utf-8")
        )
        self.assertFalse((self.root / "servers" / "weather").exists())
        self.assertIn("notes-server:", compose)
        self.assertNotIn("weather-server:", compose)
        self.assertIn("depends_on:", compose)
        self.assertEqual(set(config["mcpServers"]), {"notes"})

    @patch("scripts.new_server.subprocess.run")
    def test_removing_last_server_removes_empty_compose_dependency(self, run_uv_lock) -> None:
        add_server(self.root, "weather")

        remove_server(self.root, "weather")

        compose = (self.root / "compose.yaml").read_text(encoding="utf-8")
        config = json.loads(
            (self.root / "infrastructure" / "inspector" / "mcp.json").read_text(encoding="utf-8")
        )
        self.assertNotIn("depends_on:", compose)
        self.assertEqual(config["mcpServers"], {})


if __name__ == "__main__":
    unittest.main()
