import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.spec_history import published_errors


class PublishedHistoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.requirements = self.root / "specification/requirements"
        self.archive = self.requirements / "archive"
        self.archive.mkdir(parents=True)
        self.baseline = self.requirements / "202601010900-baseline-requirements.md"
        self.newest = self.requirements / "202601020900-first-amendment.md"
        self.archived = self.archive / "202512311200-older-amendment.md"
        self.guide = self.requirements / "README.md"
        for path in (self.baseline, self.newest, self.archived, self.guide):
            path.write_text(f"{path.stem}\n")
        self.git("init", "-q")
        self.git("add", ".")
        self.commit("Published documents")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def commit(self, message):
        self.git(
            "-c", "user.name=Author", "-c", "user.email=author@example.com",
            "-c", "commit.gpgSign=false", "commit", "-qm", message,
        )

    def test_new_amendments_and_guide_changes_are_allowed(self):
        self.guide.write_text("New instructions.\n")
        (self.requirements / "202601030900-new-amendment.md").write_text("New.\n")
        self.git("add", ".")
        self.assertEqual([], published_errors(self.root, "HEAD"))

    def test_unstaged_edit_to_newest_document_is_rejected(self):
        self.newest.write_bytes(self.newest.read_bytes().replace(b"\n", b"\r\n"))
        errors = published_errors(self.root, "HEAD")
        self.assertEqual(1, len(errors))
        self.assertIn(self.newest.name, errors[0])
        self.assertIn("working tree", errors[0])

    def test_staged_edit_is_rejected_even_when_worktree_is_restored(self):
        original = self.baseline.read_bytes()
        self.baseline.write_text("Changed.\n")
        self.git("add", str(self.baseline))
        self.baseline.write_bytes(original)
        errors = published_errors(self.root, "HEAD")
        self.assertEqual(1, len(errors))
        self.assertIn("index", errors[0])
        self.assertNotIn("working tree", errors[0])

    def test_identical_archive_move_is_allowed_before_and_after_staging(self):
        self.baseline.rename(self.archive / self.baseline.name)
        self.assertEqual([], published_errors(self.root, "HEAD"))
        self.git("add", "-A")
        self.assertEqual([], published_errors(self.root, "HEAD"))

    def test_edited_archive_move_is_rejected(self):
        moved = self.archive / self.baseline.name
        self.baseline.rename(moved)
        moved.write_text("Edited during consolidation.\n")
        self.git("add", "-A")
        errors = published_errors(self.root, "HEAD")
        self.assertEqual(1, len(errors))
        self.assertIn("index and working tree", errors[0])

    def test_published_documents_cannot_be_deleted_or_renamed(self):
        self.newest.unlink()
        self.baseline.rename(self.requirements / "202601010900-renamed.md")
        errors = published_errors(self.root, "HEAD")
        self.assertEqual(2, len(errors))
        for path in (self.newest, self.baseline):
            self.assertTrue(any(path.name in error for error in errors))

    def test_archived_document_must_stay_at_its_published_path(self):
        self.archived.rename(self.requirements / self.archived.name)
        errors = published_errors(self.root, "HEAD")
        self.assertEqual(1, len(errors))
        self.assertIn(f"archive/{self.archived.name}", errors[0])

    def test_committed_archive_edit_is_compared_to_the_selected_base(self):
        self.archived.write_text("Changed after publication.\n")
        self.git("add", ".")
        self.commit("Edit archived requirements")
        errors = published_errors(self.root, "HEAD~1")
        self.assertEqual(1, len(errors))
        self.assertIn(self.archived.name, errors[0])

    def test_an_unknown_base_has_a_git_diagnostic(self):
        errors = published_errors(self.root, "no-such-commit")
        self.assertEqual(1, len(errors))
        self.assertIn("no-such-commit", errors[0])
        self.assertIn("git rev-parse", errors[0])
