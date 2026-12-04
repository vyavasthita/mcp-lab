import tempfile
import unittest
from pathlib import Path

from scripts.new_client import ScaffoldError, remove_client


class RemoveClientTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.clients_dir = self.root / "clients"
        self.clients_dir.mkdir()
        self.client_dir = self.clients_dir / "python-client"
        self.client_dir.mkdir()
        (self.client_dir / "pyproject.toml").write_text("[project]\nname = 'python-client'\n", encoding="utf-8")
        (self.client_dir / "README.md").write_text("client", encoding="utf-8")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_removes_only_the_selected_client_project(self) -> None:
        other_client = self.clients_dir / "other-client"
        other_client.mkdir()
        (other_client / "pyproject.toml").write_text("[project]\n", encoding="utf-8")

        remove_client(self.root, "python-client")

        self.assertFalse(self.client_dir.exists())
        self.assertTrue(other_client.is_dir())

    def test_rejects_non_kebab_case_names(self) -> None:
        with self.assertRaises(ScaffoldError):
            remove_client(self.root, "../python-client")

        self.assertTrue(self.client_dir.is_dir())

    def test_rejects_missing_client(self) -> None:
        with self.assertRaises(ScaffoldError):
            remove_client(self.root, "missing-client")

    def test_rejects_directory_that_is_not_a_client_project(self) -> None:
        not_a_project = self.clients_dir / "not-a-client"
        not_a_project.mkdir()

        with self.assertRaises(ScaffoldError):
            remove_client(self.root, "not-a-client")

        self.assertTrue(not_a_project.is_dir())

    def test_refuses_to_remove_a_symlink(self) -> None:
        link = self.clients_dir / "linked-client"
        link.symlink_to(self.client_dir, target_is_directory=True)

        with self.assertRaises(ScaffoldError):
            remove_client(self.root, "linked-client")

        self.assertTrue(self.client_dir.is_dir())
        self.assertTrue(link.is_symlink())


if __name__ == "__main__":
    unittest.main()
