# Epics and Stories

An epic states **how**: an implementation plan made of small stories. Digest of `specification/epics/README.md`.
Templates: `specification/epics/epic-readme-template.md`, `specification/epics/story-template.md`. Example:
`docs/examples/tideline/specification/epics/2026.03.10-license-key-delivery/`.

Epics and stories are point-in-time documents. Edit them in place so they say what was understood and what
was done.

## Before planning

The requirements must be approved. An epic drafted before that plans the wrong thing.

## Define the feature flag first

Every epic that introduces new behaviour ships behind a flag. Before writing stories, decide and record in
the epic README:

- **name**, following the project's existing convention;
- **default state**: off in production at launch;
- **removal criteria**: the observable condition under which the flag is deleted.

If there is no flag, the Constraints section says why. Flag removal is itself a story, usually the last.

## Create the epic

1. Create `specification/epics/YYYY.MM.DD-kebab-name/`, dated when the epic was created or refined.
2. Copy the epic template to `README.md`.
3. Fill the metadata:

   | Field | Value |
   |---|---|
   | `name` | kebab-case |
   | `refined-by` | Who refined it |
   | `lifecycle` | `draft` |
   | `parent-requirements` | REQ IDs separated by ` · `. At least one |
   | `features` | FEAT IDs separated by ` · `, or `—` |
   | `decisions` | ADR IDs the epic implements or must conform to, separated by ` · `, or `—` |
   | `feature-flags` | Flag names separated by ` · `, or `—` with the reason in Constraints |
   | `references` | Links to the feature, decision records, the amendment, designs |

4. Write **Goal** (one or two sentences), **Scope** (Included / Not included), **Constraints** (limits,
   dependencies, assumptions, story sequencing, flag default and removal criteria), **Stories** (links).

## Write stories

File: `NN[letter]-kebab-name.md`, zero-padded. Insert a missed step as `01a`, `01b` rather than renumbering.

Each story must be:

- **0–3 points.** More than a few hundred changed lines, or more than one layer touched for more than one
  reason, means two stories.
- **Independently mergeable.** The main branch stays deployable after each one.
- **Behind the flag.** New behaviour ships dark.
- **Self-contained.** Implementation Notes plus the referenced files are enough to do the work.

Order: pure additions and structural refactors first, behaviour switched on later. A typical sequence:

1. Schema or migration, additive only
2. Repository or data access
3. Domain service with tests
4. API surface, flagged off
5. Wire-up and flag enablement criteria

Write the sections in this order:

1. **Acceptance Criteria.** A checklist specific enough that the implementer knows when to stop and a
   reviewer can verify it. Cite the REQ ID a criterion satisfies. Include "all existing tests pass" and "lint
   passes" when they apply.
2. **Implementation Notes.** Written for a reader with no memory of the planning conversation and a limited
   context window: file paths, signatures, order of edits, existing code to copy the pattern from.
3. **Verification.** Leave empty until you check the implementation.
4. **Files Modified.** Leave empty until you stage the story changes.

Metadata: `name`, `description` (one sentence), `lifecycle: draft`, `story-points`, `references` (the files to
open first).

## Gate

Run [adversarial story review](../../.claude/skills/refine-change/SKILL.md#adversarial-story-review) on
each draft. The primary model refines it as the technical lead. A different model reviews it as a junior
engineer. Resolve its blocking questions and repeat the review before seeking approval.

When each story passes, present the epic README, story links, point estimates, and verdicts.
Only a human moves the epic and stories from `draft` to `ready`.

## Execute a story

Start only when the epic and story are `ready`. Follow the [story execution procedure](../../specification/epics/README.md#executing-a-story).

1. Set `lifecycle: in-progress`.
2. Read the story, its references, and the decision records its epic lists; the implementation must conform
   to them. You should not need the planning conversation; if you do, the story is
   underspecified. Stop and say so.
3. Implement the story. Run the required tests and lint checks. In **Verification**, record the exact command
   or repeatable manual steps for each acceptance criterion and the result you observed. Tick a criterion
   when the result confirms it. If a required check fails or has not run, report the story as `in-progress`.
4. Run `git status --short`. Stage only the files for this story, including new files and deletions.
   Run `git diff --cached --name-status --find-renames` and check that every staged path belongs to this
   story. In **Files Modified**, list each changed path except this story record. Include deleted paths and
   both paths for each rename.
5. When all criteria are met and all required checks pass, propose `lifecycle: completed` in the story file.
   Stage the updated record. Commit it with the implementation in one commit. Compare Files Modified with
   `git show --format= --name-status --find-renames <story-commit>`. If review changes the implementation,
   rerun the affected checks, update the record, and check the revised commit.
6. Report the story as `in-progress` until the implementation merges into the default branch. The merge
   makes `completed` effective.

Stay inside the story. Work it did not describe goes in a new story.

## Lifecycle

| State | Meaning | Who moves it there |
|---|---|---|
| `draft` | Being planned | Author |
| `ready` | Reviewed and approved | A human reviewer |
| `in-progress` | Implementation begun | Implementer |
| `completed` | Required checks passed, criteria verified, file inventory checked, and implementation merged into the default branch | Implementer proposes the change in the story commit |
| `abandoned` | Stopped by decision; kept for audit with a one-line reason | Whoever decides |

When the last story completes, set the epic to `completed` and the feature to `active`.
