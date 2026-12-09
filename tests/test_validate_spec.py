import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
VALIDATOR = REPO / "scripts/validate_spec.py"
BASELINE = "202601010900-baseline-requirements"
AMENDMENT = "202601020900-alert-delivery"
CONSOLIDATION = "202601030900-consolidated-requirements"
FOLLOW_UP = "202601040900-suppress-duplicates"


def table(fields):
    return "| Field | Value |\n|---|---|\n" + "".join(
        f"| {key} | {value} |\n" for key, value in fields.items()
    )


def requirement(number, name, statement, *, status="ratified", revision=1,
                revised="2026-01-01", parents="—", features="FEAT-0001",
                decisions="—", references="—", retired_by=None, source=None):
    fields = {"name": f"`{name}`", "status": f"`{status}`"}
    if retired_by is not None:
        fields["retired-by"] = retired_by
    fields.update({
        "categories": "`functional` `infrastructure`", "revision": revision,
        "revised": revised, "parents": parents, "features": features,
        "decisions": decisions, "references": references,
    })
    if source is not None:
        fields["source"] = f"`{source}`"
    return f"#### REQ-{number:04} · {name}\n\n{table(fields)}\n{statement}\n\n---\n"


ALERT = (1, "send-alert", "The monitor SHALL send an alert when a check fails.")
EVENT = (2, "record-event", "The monitor SHALL record the time of each event.")
DEDUPE = (3, "suppress-duplicates", "The monitor SHALL send one alert per event.")


class SpecificationValidatorTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.spec = self.root / "specification"
        self.requirements = self.spec / "requirements"
        self.features = self.spec / "features"
        self.decisions = self.spec / "decisions"
        for directory in (self.requirements, self.features, self.decisions, self.spec / "epics"):
            directory.mkdir(parents=True)
        self.feature_index = self.features / "feature-index.md"
        self.decision_index = self.decisions / "decision-index.md"
        self.feature_index.write_text(
            "# Feature Index\n\n| ID | Name | Status | Domain | File |\n|---|---|---|---|---|\n")
        self.decision_index.write_text(
            "# Decision Index\n\n| ID | Name | Status | Decided | File |\n|---|---|---|---|---|\n")

    def check(self, error=None, *, base=None):
        args = [sys.executable, str(VALIDATOR), "--root", str(self.root)]
        if base is not None:
            args.extend(["--base", base])
        result = subprocess.run(
            args, cwd=self.root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        self.assertNotIn("Traceback", result.stdout)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn(error.lower(), result.stdout.lower(), result.stdout)

    def feature(self):
        path = self.features / "alerts/send-alert.md"
        path.parent.mkdir()
        path.write_text("# Send alerts\n\n" + table({
            "id": "`FEAT-0001`", "name": "`send-alert`", "status": "`active`",
            "domain": "`alerts`", "depends-on": "—", "references": "—",
        }) + "\n## Business Value\n\nOperators learn when a check fails.\n")
        with self.feature_index.open("a") as index:
            index.write("| FEAT-0001 | `send-alert` | `active` | `alerts` | [Alerts](alerts/send-alert.md) |\n")

    def decision(self, number, name, status, supersedes="—", superseded_by="—"):
        identifier = f"ADR-{number:04}"
        filename = f"{number:04}-{name}.md"
        (self.decisions / filename).write_text(f"# {name}\n\n" + table({
            "id": f"`{identifier}`", "name": f"`{name}`", "status": f"`{status}`",
            "decided": "2026-01-01", "deciders": "A. Reviewer", "domains": "—",
            "supersedes": supersedes, "superseded-by": superseded_by, "references": "—",
        }) + "\n## Decision\n\nThe monitor will send one alert for each event.\n")
        with self.decision_index.open("a") as index:
            index.write(f"| {identifier} | `{name}` | `{status}` | 2026-01-01 | [{name}]({filename}) |\n")

    def document(self, name, kind, counts, next_id, body, *, archive=False, supersedes=()):
        directory = self.requirements / "archive" if archive else self.requirements
        directory.mkdir(exist_ok=True)
        created = f"{name[:4]}-{name[4:6]}-{name[6:8]}"
        fields = {
            "document-id": f"`{name}`", "type": f"`{kind}`", "created": created,
            "created-by": "A. Reviewer", "requirement-count": counts,
            "next-req-id": f"REQ-{next_id:04}", "supersedes": " · ".join(f"`{doc}`" for doc in supersedes) or "—",
            "amended-by": "—",
        }
        path = directory / f"{name}.md"
        path.write_text(f"# {kind.title()} requirements\n\n{table(fields)}\n---\n\n{body}")
        return path

    def baseline(self, *blocks, archive=False):
        return self.document(BASELINE, "baseline", f"{len(blocks)} active · 0 retired",
                             len(blocks) + 1, "## Monitoring\n\n" + "\n".join(blocks), archive=archive)

    def test_empty_scaffold_ignores_templates_and_worked_examples(self):
        template = self.requirements / "templates/requirement-block-template.md"
        template.parent.mkdir()
        template.write_bytes((REPO / "specification/requirements/templates" / template.name).read_bytes())
        example = self.root / "docs/examples/tideline/specification/requirements" / f"{AMENDMENT}.md"
        example.parent.mkdir(parents=True)
        example.write_text("#### REQ-0120 · example-only\n")
        self.check()

    def test_baseline_and_amendment_can_revise_an_extracted_requirement(self):
        self.feature()
        self.decision(1, "alert-routing", "accepted")
        (self.root / "src").mkdir()
        (self.root / "src/monitor.py").touch()
        self.baseline(requirement(*ALERT, references="[monitor](../../src/monitor.py)"),
                      requirement(*EVENT, status="extracted", features="—", parents="REQ-0001"))
        amended = requirement(*EVENT, revision=2, revised="2026-01-02", parents="REQ-0001",
                              features="—", decisions="ADR-0001")
        self.document(AMENDMENT, "amendment", "0 new · 1 revised · 0 retired", 3,
                      "## Revised requirements\n\n" + amended)
        self.check()

    def test_first_revision_cannot_be_allocated_twice(self):
        self.feature()
        self.baseline(requirement(*ALERT))
        self.document(AMENDMENT, "amendment", "1 new · 0 revised · 0 retired", 2,
                      "## New requirements\n\n" + requirement(*ALERT, revised="2026-01-02"))
        self.check("REQ-0001")

    def test_new_requirement_in_an_amendment_needs_ratification(self):
        self.feature()
        self.baseline(requirement(*ALERT))
        added = requirement(*EVENT, status="extracted", features="—", revised="2026-01-02")
        self.document(AMENDMENT, "amendment", "1 new · 0 revised · 0 retired", 3,
                      "## New requirements\n\n" + added)
        self.check("REQ-0002")

    def test_document_counter_tracks_the_highest_allocated_id(self):
        self.feature()
        path = self.baseline(requirement(*ALERT))
        path.write_text(path.read_text().replace("| next-req-id | REQ-0002 |", "| next-req-id | REQ-0001 |"))
        self.check("next-req-id")

    def test_invalid_heading_cannot_hide_a_revision_with_an_unchanged_next_id(self):
        self.feature()
        self.baseline(requirement(*ALERT))
        amended = requirement(*ALERT, revision=2, revised="2026-01-02")
        self.document(AMENDMENT, "amendment", "0 new · 1 revised · 0 retired", 2,
                      "## Revised requirements\n\n" + amended.replace("REQ-0001 ·", "REQ-0001"))
        self.check(AMENDMENT)

    def test_archived_baseline_needs_a_consolidation_that_owns_it(self):
        self.feature()
        self.baseline(requirement(*ALERT), archive=True)
        self.check(BASELINE)

    def test_base_adds_published_history_checks_to_the_cli(self):
        self.feature()
        path = self.baseline(requirement(*ALERT))
        for args in (
            ["init", "-q"], ["add", "."],
            ["-c", "user.name=Reviewer", "-c", "user.email=review@example.org",
             "-c", "commit.gpgSign=false", "commit", "-qm", "Publish baseline"],
        ):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        self.check(base="HEAD")
        path.write_text(path.read_text().replace(ALERT[2], "The monitor SHALL report every error."))
        self.check()
        self.check(BASELINE, base="HEAD")
        self.check("--base", base="")

    def test_provenance_and_references_produce_actionable_errors(self):
        self.feature()
        self.decision(1, "alert-routing", "accepted")
        for fields, error in (
            ({"features": "—"}, "ratified"),
            ({"status": "extracted"}, "extracted"),
            ({"status": "extracted", "features": "—", "decisions": "ADR-0001"}, "extracted"),
            ({"features": "FEAT-0002"}, "FEAT-0002"),
            ({"decisions": "ADR-0002"}, "ADR-0002"),
            ({"parents": "REQ-0099"}, "REQ-0099"),
            ({"references": "[monitor](../../src/missing-monitor.py)"}, "missing-monitor.py"),
            ({"references": "../../src/missing-monitor.py"}, "references"),
        ):
            with self.subTest(fields=fields):
                self.baseline(requirement(*ALERT, **fields))
                self.check(error)

    def test_only_effective_active_revision_needs_currently_accepted_decision(self):
        self.decision(1, "original-routing", "superseded", superseded_by="ADR-0002")
        self.decision(2, "new-routing", "accepted", supersedes="ADR-0001")
        self.baseline(requirement(*ALERT, features="—", decisions="ADR-0001"))
        self.check("ADR-0001")
        amended = requirement(*ALERT, revision=2, revised="2026-01-02", features="—", decisions="ADR-0002")
        self.document(AMENDMENT, "amendment", "0 new · 1 revised · 0 retired", 2,
                      "## Revised requirements\n\n" + amended)
        self.check()

    def test_retirement_must_name_an_existing_replacement(self):
        self.feature()
        self.baseline(requirement(*ALERT))
        retired = requirement(*ALERT, status="retired", retired_by="REQ-0009", revision=2, revised="2026-01-02")
        self.document(AMENDMENT, "amendment", "0 new · 0 revised · 1 retired", 2,
                      "## Retired requirements\n\n" + retired)
        self.check("REQ-0009")

    def test_consolidation_preserves_active_and_retired_ids_before_later_amendment(self):
        self.feature()
        reference = "[Alerts](../features/alerts/send-alert.md)"
        self.baseline(requirement(*ALERT, references=reference), requirement(*EVENT), archive=True)
        retired = requirement(*EVENT, status="retired", retired_by="REQ-0001", revision=2, revised="2026-01-02")
        self.document(AMENDMENT, "amendment", "0 new · 0 revised · 1 retired", 3,
                      "## Retired requirements\n\n" + retired, archive=True)
        manifest_header = (
            "## Manifest\n\n| Document | Type | Created | Added | Revised | Retired |\n"
            "|---|---|---|---|---|---|\n"
        )
        manifest = manifest_header + (
            f"| `{BASELINE}` | baseline | 2026-01-01 | 2 | — | — |\n"
            f"| `{AMENDMENT}` | amendment | 2026-01-02 | 0 | 0 | 1 |\n"
        )
        ledger = (
            "## Retired requirements\n\n| ID | Name | Retired in | Retired by | Last active revision |\n"
            "|---|---|---|---|---|\n"
            f"| REQ-0002 | `record-event` | `{AMENDMENT}` | REQ-0001 | 1 |\n"
        )
        active = requirement(*ALERT, references=reference, source=BASELINE)
        snapshot = self.document(CONSOLIDATION, "consolidation", "1 active · 1 retired", 3,
                                 manifest + "\n## Active requirements\n\n" + active + "\n" + ledger,
                                 supersedes=(BASELINE, AMENDMENT))
        added = requirement(*DEDUPE, parents="REQ-0001", revised="2026-01-04")
        follow_up = self.document(FOLLOW_UP, "amendment", "1 new · 0 revised · 0 retired", 4,
                                  "## New requirements\n\n" + added)
        self.check()

        # The next consolidation carries the original source and retired row through the first snapshot.
        for folded in (snapshot, follow_up):
            folded.rename(self.requirements / "archive" / folded.name)
        second_manifest = manifest_header + (
            f"| `{CONSOLIDATION}` | consolidation | 2026-01-03 | 1 | — | 1 |\n"
            f"| `{FOLLOW_UP}` | amendment | 2026-01-04 | 1 | 0 | 0 |\n"
        )
        second_active = requirement(*DEDUPE, parents="REQ-0001", revised="2026-01-04", source=FOLLOW_UP)
        second = self.document("202601050900-consolidated-requirements", "consolidation", "2 active · 1 retired", 4,
                               second_manifest + "\n## Active requirements\n\n"
                               + active + "\n" + second_active + "\n" + ledger,
                               supersedes=(CONSOLIDATION, FOLLOW_UP))
        self.check()
        second.write_text(second.read_text().replace(ALERT[2], "The monitor MAY send an alert."))
        self.check("REQ-0001")


if __name__ == "__main__":
    unittest.main()
