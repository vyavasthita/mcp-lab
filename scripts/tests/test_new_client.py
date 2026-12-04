import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.new_client import ScaffoldError, add_client


class NewClientScaffoldTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        (self.root / "templates" / "client" / "src" / "__PACKAGE_NAME__").mkdir(parents=True)
        (self.root / "clients").mkdir()
        (self.root / "templates" / "client" / "pyproject.toml").write_text(
            'name = "mcp-learning-client-__CLIENT_NAME__"',
            encoding="utf-8",
        )
        (self.root / "templates" / "client" / "src" / "__PACKAGE_NAME__" / "main.py").write_text(
            'print("__DISPLAY_NAME__ __PACKAGE_NAME__")',
            encoding="utf-8",
        )
        cache_dir = self.root / "templates" / "client" / "src" / "__PACKAGE_NAME__" / "__pycache__"
        cache_dir.mkdir()
        (cache_dir / "main.cpython-310.pyc").write_bytes(b"\x00\xff")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    @patch("scripts.new_client.subprocess.run")
    def test_creates_project_and_substitutes_template_values(self, run_uv_lock) -> None:
        client_dir = add_client(self.root, "python-client")

        self.assertEqual(
            (client_dir / "src" / "python_client" / "main.py").read_text(encoding="utf-8"),
            'print("Python Client python_client")',
        )
        self.assertIn(
            'name = "mcp-learning-client-python-client"',
            (client_dir / "pyproject.toml").read_text(encoding="utf-8"),
        )
        self.assertFalse((client_dir / "src" / "python_client" / "__pycache__").exists())
        run_uv_lock.assert_called_once_with(
            ["uv", "lock", "--project", str(client_dir)],
            cwd=self.root,
            check=True,
        )

    @patch("scripts.new_client.subprocess.run")
    def test_rejects_non_kebab_case_names_before_writing(self, run_uv_lock) -> None:
        with self.assertRaises(ScaffoldError):
            add_client(self.root, "Python Client")

        self.assertEqual(list((self.root / "clients").iterdir()), [])
        run_uv_lock.assert_not_called()

    @patch("scripts.new_client.subprocess.run")
    def test_rejects_existing_client_before_writing(self, run_uv_lock) -> None:
        (self.root / "clients" / "demo").mkdir()

        with self.assertRaises(ScaffoldError):
            add_client(self.root, "demo")

        run_uv_lock.assert_not_called()

    @patch("scripts.new_client.subprocess.run")
    def test_removes_incomplete_project_when_lock_fails(self, run_uv_lock) -> None:
        run_uv_lock.side_effect = subprocess.CalledProcessError(1, ["uv", "lock"])

        with self.assertRaises(subprocess.CalledProcessError):
            add_client(self.root, "demo")

        self.assertFalse((self.root / "clients" / "demo").exists())


if __name__ == "__main__":
    unittest.main()
