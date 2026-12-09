#!/usr/bin/env python3
"""Check the live specification and its archived requirements."""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

from spec_history import published_errors


DATED_DOCUMENT = re.compile(r"[0-9]{12}-.+\.md")
TABLE = re.compile(r"(?:^\|[^\n]*\|[ \t]*$(?:\n|\Z))+", re.M)
FIELD = re.compile(r"^\| ([a-z][\w-]*) \| (.*?) \|[ \t]*$", re.M)
HEADING = re.compile(r"^(#{1,6})[ \t]+(REQ-\S*)([^\n]*)$", re.M)
BLOCK_END = re.compile(r"^---[ \t]*$|^#{1,4} ", re.M)
LINK = re.compile(r"\[[^\]\n]*\]\((<[^>]*>|(?:[^()\s]|\([^()\n]*\))+)(?:\s+[\"'][^\n]*?[\"'])?\)")


def table_fields(table):
    return {key: value.strip().strip("`") for key, value in FIELD.findall(table)}


def metadata(text):
    table = TABLE.search(text)
    return table_fields(table[0]) if table else {}


@dataclass
class Requirement:
    path: Path
    id: str
    fields: dict
    body: str

    @property
    def location(self):
        return f"{self.path}: {self.id}"


def read_document(path, errors):
    text = path.read_text(encoding="utf-8")
    fields = metadata(text)
    if fields.get("document-id") != path.stem:
        errors.append(f"{path}: document-id must be {path.stem}")
    blocks = {}
    for heading in HEADING.finditer(text):
        level, identifier, title = heading.groups()
        location = f"{path}: {identifier}"
        if level != "####" or not re.fullmatch(r"REQ-[0-9]{4}", identifier) or not re.fullmatch(r" · \S.*", title):
            errors.append(f"{location}: expected heading '#### REQ-NNNN · name'")
            continue
        if identifier in blocks:
            errors.append(f"{location}: duplicate requirement block")
        end = BLOCK_END.search(text, heading.end())
        section = text[heading.end():end.start() if end else len(text)].lstrip("\n")
        table = TABLE.match(section)
        if not table:
            errors.append(f"{location}: missing requirement metadata table")
            continue
        rows = table_fields(table[0])
        if len(rows) != len(FIELD.findall(table[0])):
            errors.append(f"{location}: duplicate metadata field")
        body = section[table.end():].strip("\n")
        blocks[identifier] = Requirement(path, identifier, rows, body)
    return fields, blocks, text


def artifact_records(spec, directory, pattern, prefix, errors):
    records = {}
    for path in sorted((spec / directory).glob(pattern)):
        fields = metadata(path.read_text(encoding="utf-8"))
        identifier = fields.get("id", "")
        if not re.fullmatch(prefix + r"-[0-9]{4}", identifier):
            errors.append(f"{path}: missing or invalid {prefix} id")
        elif identifier in records:
            errors.append(f"{path}: duplicate {identifier}")
        records[identifier] = fields.get("status", "")
    return records


def identifiers(block, field, prefix, errors):
    value = block.fields.get(field, "")
    if value == "—":
        return []
    values = [token.strip().strip("`") for token in re.split(r"[·,]", value)]
    if any(not re.fullmatch(prefix + r"-[0-9]{4}", token) for token in values):
        errors.append(f"{block.location}: invalid {field} value {value!r}")
        return []
    return values


def check_links(block, root, errors):
    references = block.fields.get("references", "")
    if references == "—":
        return
    for entry in re.split(r"\s+·\s+", references):
        match = LINK.fullmatch(entry)
        if not match:
            errors.append(f"{block.location}: expected a Markdown link in references, got {entry!r}")
            continue
        target = match[1].strip("<>")
        try:
            url = urlsplit(target)
            if url.scheme == "file":
                errors.append(f"{block.location}: references must use repository-relative paths: {target}")
            elif not (url.scheme or url.netloc) and url.path:
                relative = Path(unquote(url.path))
                destination = (root / "specification/requirements" / relative).resolve()
                if relative.is_absolute() or not destination.is_relative_to(root):
                    errors.append(f"{block.location}: references path is outside the repository: {target}")
                elif not destination.exists():
                    errors.append(f"{block.location}: references target does not exist: {target}")
        except (OSError, RuntimeError, ValueError) as exc:
            errors.append(f"{block.location}: invalid references target {target!r}: {exc}")


def check_requirement(block, effective, features, decisions, root, errors):
    fields = block.fields
    status = fields.get("status")
    feat_ids = identifiers(block, "features", "FEAT", errors)
    adr_ids = identifiers(block, "decisions", "ADR", errors)
    if status not in ("ratified", "extracted", "retired"):
        errors.append(f"{block.location}: invalid status {status!r}")
    if status == "ratified" and not (feat_ids or adr_ids):
        errors.append(f"{block.location}: ratified requirement needs a feature or accepted decision")
    if status == "extracted" and (feat_ids or adr_ids):
        errors.append(f"{block.location}: extracted requirement must have no features or decisions")
    current = block is effective.get(block.id) and status != "retired"
    for identifier in feat_ids:
        if identifier not in features:
            errors.append(f"{block.location}: unknown feature {identifier}")
    for identifier in adr_ids:
        if identifier not in decisions:
            errors.append(f"{block.location}: unknown decision {identifier}")
        elif decisions[identifier] != "accepted" and (current or decisions[identifier] != "superseded"):
            errors.append(f"{block.location}: decision {identifier} is {decisions[identifier]!r}, expected accepted")
    references = identifiers(block, "parents", "REQ", errors)
    if status == "retired":
        references += identifiers(block, "retired-by", "REQ", errors)
    for identifier in references:
        if identifier not in effective:
            errors.append(f"{block.location}: unknown requirement reference {identifier}")

    # Published records retain old links. Check file targets for the effective text
    # relative to its original live location, even when its source moved to archive/.
    if current:
        check_links(block, root, errors)


def check_snapshot(path, fields, blocks, text, pending, errors):
    """Replay only the documents this snapshot folds, including earlier snapshots."""
    expected = {}
    sources = [name.strip().strip("`") for name in fields.get("supersedes", "").split("·")]
    if set(sources) != set(list(pending)[:len(sources)]) or len(set(sources)) != len(sources):
        errors.append(f"{path}: supersedes must list consecutive documents from the start of the current corpus")
    for name in sorted(set(sources) - pending.keys()):
        errors.append(f"{path}: supersedes refers to unknown or previously folded document {name!r}")
    for name in list(pending):
        if name not in sources:
            continue
        source_path, changes = pending.pop(name)
        if source_path.parent.name != "archive":
            errors.append(f"{path}: move superseded document {source_path.name} to archive/")
        expected.update(changes)

    seen = set(blocks)
    for identifier, block in blocks.items():
        original = expected.get(identifier)
        if original is None:
            errors.append(f"{block.location}: missing source requirement in superseded documents")
            continue
        fields_copy = block.fields.copy()
        source = fields_copy.pop("source", None)
        # An optional appendix can reproduce the original retired blocks in full.
        if source != original.path.stem and not (source is None and fields_copy.get("status") == "retired"):
            errors.append(f"{block.location}: source must be {original.path.stem}")
        if fields_copy != original.fields or block.body != original.body:
            errors.append(f"{block.location}: consolidated block differs from {original.path.name}")

    # Retired IDs normally appear as five-column ledger rows instead of blocks.
    ledger = re.search(r"^## Retired requirements[ \t]*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if ledger:
        for row in re.findall(r"^\|[ \t]*(?:`)?REQ-[^\n]*$", ledger[1], re.M):
            cells = [cell.strip().strip("`") for cell in row.strip().strip("|").split("|")]
            identifier = cells[0]
            original = expected.get(identifier)
            if identifier in seen or not original or original.fields.get("status") != "retired":
                errors.append(f"{path}: unexpected or duplicate retired ID {identifier}")
            else:
                expected_row = [
                    identifier, original.fields.get("name"), original.path.stem,
                    original.fields.get("retired-by"), str(int(original.fields["revision"]) - 1),
                ]
                if cells != expected_row:
                    errors.append(f"{path}: retired ledger for {identifier} differs from {original.path.name}")
            seen.add(identifier)
    for identifier in sorted(expected.keys() - seen):
        errors.append(f"{path}: consolidation is missing {identifier}")
    return expected


def validate(root):
    root = root.resolve()
    errors = []
    spec = root / "specification"
    folder = spec / "requirements"
    if not folder.is_dir():
        return [f"{folder}: missing requirements directory"]
    features = artifact_records(spec, "features", "*/*.md", "FEAT", errors)
    decisions = artifact_records(spec, "decisions", "[0-9][0-9][0-9][0-9]-*.md", "ADR", errors)
    document_ids = set()
    pending = {}  # Documents in the effective read set, in application order.
    effective = {}
    originals = []
    paths = [p for directory in (folder, folder / "archive") for p in directory.glob("*.md")
             if DATED_DOCUMENT.fullmatch(p.name)]
    for path in sorted(paths, key=lambda p: p.name):
        fields, blocks, text = read_document(path, errors)
        if path.stem in document_ids:
            errors.append(f"{path}: duplicate document ID {path.stem}")
            continue
        document_ids.add(path.stem)
        if fields.get("type") == "consolidation":
            state = check_snapshot(path, fields, blocks, text, pending, errors)
            # With a cut-off, the snapshot comes before the amendments it left live.
            pending = {path.stem: (path, state), **pending}
        else:
            if fields.get("type") not in ("baseline", "amendment"):
                errors.append(f"{path}: expected document type baseline, amendment, or consolidation")
            changes = {}
            for identifier, block in blocks.items():
                previous = effective.get(identifier)
                revision = block.fields.get("revision", "")
                expected = int(previous.fields["revision"]) + 1 if previous else 1
                if previous and revision == "1":
                    errors.append(f"{block.location}: duplicate initial revision from {previous.path.name}")
                    continue
                if revision != str(expected):
                    errors.append(f"{block.location}: invalid revision {revision!r}, expected {expected}")
                    continue
                if not previous and fields.get("type") == "amendment" and block.fields.get("status") != "ratified":
                    errors.append(f"{block.location}: a new requirement in an amendment must be ratified")
                effective[identifier] = block
                changes[identifier] = block
                originals.append(block)
            pending[path.stem] = (path, changes)
            state = effective
        highest = max((int(identifier[4:]) for identifier in state), default=0)
        next_id = f"REQ-{highest + 1:04d}"
        if fields.get("next-req-id") != next_id:
            errors.append(f"{path}: next-req-id must be {next_id}")
    for block in originals:
        check_requirement(block, effective, features, decisions, root, errors)
    for path, _ in pending.values():
        if path.parent.name == "archive":
            errors.append(f"{path}: archived document is missing from consolidation supersedes")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root (default: current directory)")
    parser.add_argument("--base", help="Git revision to compare for edits to published requirements")
    args = parser.parse_args()
    if args.base is not None and not args.base.strip():
        parser.error("--base requires a nonempty Git revision")
    try:
        errors = validate(args.root)
        if args.base is not None:
            errors.extend(published_errors(args.root, args.base))
    except (OSError, UnicodeError) as exc:
        errors = [str(exc)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Specification validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
