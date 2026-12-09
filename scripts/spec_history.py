"""Check published requirements against a base commit."""

import os
import re
import subprocess
from pathlib import Path


REQUIREMENTS = Path("specification/requirements")
PUBLISHED_PATH = re.compile(r"specification/requirements/(?:archive/)?[0-9]{12}-[^/]+\.md")


def _git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, capture_output=True)
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip() or f"exit {result.returncode}"
        raise ValueError(f"git {args[0]}: {detail}")
    return result.stdout


def _published_entries(listing):
    for entry in listing.split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            path = os.fsdecode(name)
            if PUBLISHED_PATH.fullmatch(path):
                yield Path(path), metadata.split()


def published_errors(root: Path, base: str) -> list[str]:
    """Check each published document in the index and on disk, including archived ones."""
    errors = []
    try:
        commit = _git(root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").strip()
        tree = _git(root, "ls-tree", "-rz", commit.decode("ascii"), "--", str(REQUIREMENTS))
        published = dict(_published_entries(tree))
        if not published:
            return []

        listing = _git(root, "ls-files", "--stage", "-z", "--", str(REQUIREMENTS))
        index = {}
        for path, (mode, blob, stage) in _published_entries(listing):
            # A conflict or a symlink cannot stand in for a published document.
            index[path] = blob if stage == b"0" and mode.startswith(b"100") else None

        for path, (mode, _, blob) in published.items():
            if not mode.startswith(b"100"):
                errors.append(f"{path}: expected a regular requirements file in {base}")
                continue
            staged_path = disk_path = path
            archived = REQUIREMENTS / "archive" / path.name
            if path.parent == REQUIREMENTS and archived not in published:
                if path not in index:
                    staged_path = archived
                if not os.path.lexists(root / path):
                    disk_path = archived

            changed = []
            if index.get(staged_path) != blob:
                changed.append("index")
            file = root / disk_path
            if (
                file.is_symlink()
                or not file.is_file()
                or file.read_bytes() != _git(root, "cat-file", "blob", blob.decode("ascii"))
            ):
                changed.append("working tree")
            if changed:
                errors.append(
                    f"{path}: published requirements from {base} changed or missing in "
                    f"{' and '.join(changed)}"
                )
    except (OSError, ValueError) as exc:
        return [f"Cannot check published requirements against {base!r}: {exc}"]
    return errors
