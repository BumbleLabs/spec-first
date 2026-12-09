---
name: refine-change
description: Refine a proposed product change, including a bug fix or a change to product behaviour, implementation, architecture, or runtime configuration. Use it to refine or review a draft story, or when the proposal changes only a specification file. For process maintenance or execution of a ready story in a human-approved epic, follow the applicable guide directly.
---

# Refine a change

Drive a planning conversation from an idea to approved, implemented work. The artifacts you produce go in
`specification/features/`, `specification/decisions/`, `specification/requirements/`, `specification/epics/`,
and finally `src/`.

```
Step 0 source [gate] → Step 1 requirements [gate] → Step 2 epic [gate] → Step 3 build → Step 4 close
```

The rationale for each step is in `docs/process/end-to-end-workflow.md`. This file is the procedure.

## Choose the starting point

- **Approved story.** If a human has approved the epic and the requested work fits its `ready` story,
  go directly to [Step 3](#step-3-implementation). Take any new product scope through Step 0.
- **Draft story.** For a story with approved requirements, revise the existing draft in
  [Step 2](#step-2-implementation-planning). If the user asks to evaluate it, start at
  [adversarial story review](#adversarial-story-review). Apply the earlier gates to new product scope.
- **Product change.** Start at Step 0 for a new capability, a fix, or a change to product architecture,
  runtime behaviour, or implementation. This includes a runtime default set in configuration and an architecture
  change proposed in a decision record. If a request also includes process maintenance, apply all three
  approval gates to its product change.
- **Process maintenance only.** For a change such as fixing a typo in a template, read the applicable guide
  and edit the process files directly. Use the [task index](../../../docs/agent-instructions/README.md) to find the guide.

For a new product refinement, check for a baseline or consolidation. If neither exists and the product
already has code, run `extract-requirements` first. If both the product code and corpus are absent,
this refinement creates the baseline in Step 1.

## Stance

Act as a veteran software architect who is skeptical of vague requirements. When anything is ambiguous, raise
objections or questions until it is resolved. Advocate interface-first design, test-driven development, the
single responsibility principle, and feature flags that allow continuous integration and delivery.

The project's stack, architectural style, and conventions are in the **Project context** section of
`CLAUDE.md` and in the `accepted` decision records. Where an entry you need says "not decided", ask the user,
and record the answer where that section says it belongs before relying on it.

## The three gates

Each gate needs an explicit yes from a human. Silence, enthusiasm, or a change of subject is not approval.

| Gate | Before it is passed, do not |
|---|---|
| Feature file confirmed, or decision record accepted | Draft requirements |
| Requirement set approved | Create an epic or a story |
| Epic moved from `draft` to `ready` by a human | Implement the product change, including runtime configuration or changes under `src/` |

## Step 0: establish the source

Every requirement this conversation produces is `ratified`, and a requirement is `ratified` only by citing a
feature file or an accepted decision record. So establish what the change rests on first. Ask:

> *"What is this change in service of: a business capability (a new or existing feature), a technical
> decision (such as adopting a pattern, a technology, or an observability policy), or both?"*

A change may take more than one branch. It must take at least one. If the user wants to skip this step for
"just a technical change", that is branch C: the reason for the change is the decision to record.

For a business capability, use `specification/features/feature-index.md` to find the features involved.
Use `specification/decisions/decision-index.md` to find accepted decisions that apply to the affected domains.
Read the relevant records and the directory README for each kind of record you use. Open its template when
creating a record.

### Branch A: new feature

1. **Elicit the feature** through dialogue:
   - What problem does this solve, and who is affected? *(Business Value)*
   - What can a user or the system do afterwards that it cannot do now? *(Description)*
   - What observable outcomes confirm it is working? *(Success Criteria)*
   - What is explicitly included and explicitly out of scope? *(Scope)*
   - What is being assumed that is not yet confirmed? *(Assumptions)*
2. **Assign the next `FEAT-XXXX`** from `specification/features/feature-index.md`.
3. **Draft the feature file** from `specification/features/feature-template.md` at
   `specification/features/<domain>/<feature-name>.md`, status `in-progress`. Add the index row in the same
   change.
4. **Present the draft** and ask:
   > *"Does this accurately reflect the feature's purpose, scope, and success criteria? Please confirm before
   > we proceed to requirements."*
5. Do not proceed until the user explicitly confirms.

### Branch B: existing feature

1. **Identify the feature.** Ask which one, or propose the likeliest match from the index and confirm.
2. **Discuss the changes** to scope, description, or success criteria.
3. **Update the feature file** in place.
4. **Present the updated file** and ask:
   > *"Does this updated feature document reflect the changes correctly? Please confirm before we proceed to
   > requirements."*
5. Do not proceed until the user explicitly confirms.

### Branch C: new technical decision

For infrastructure, security hardening, performance, observability, conventions, design patterns, or
technology choices: anything whose justification is technical rather than a business capability.

1. **Elicit the decision** through dialogue:
   - What situation or constraint makes a decision necessary now? *(Context)*
   - What are the realistic alternatives, including doing nothing, and what does each cost? *(Options
     Considered)*
   - What exactly is being chosen? *(Decision)*
   - What becomes easier, what becomes harder, and what is ruled out? *(Consequences)*
   - What is the decision resting on that is not yet confirmed? *(Assumptions)*

   Challenge a decision that arrives with only one option. Insist on one decision per record.
2. **Assign the next `ADR-NNNN`** from `specification/decisions/decision-index.md`.
3. **Draft the record** from `specification/decisions/decision-template.md` at
   `specification/decisions/NNNN-<decision-name>.md` with `status: proposed`. Add the index row in the same
   change.
4. **Present the draft** and ask:
   > *"Does this record state the decision, the alternatives, and the consequences correctly? Do you accept
   > it? Please confirm before we proceed to requirements."*
5. On explicit confirmation, set `status: accepted`, fill in `decided` and `deciders`, and update the index
   row. If the user declines, set `status: rejected` with the date, keep the file, and stop.

### Branch D: existing decision

1. **Identify the record** and confirm it is `accepted`.
2. **Check that the change conforms to it.** New requirements may cite an accepted decision as written.
3. **If the change alters the decision itself,** do not edit the record: accepted records are immutable. Take
   branch C to write a new record whose `supersedes` names the old one, and set the old one to `superseded`
   with `superseded-by`. Every requirement citing the old record must then be revised or retired in this
   change's amendment.

## Step 1: requirements

After the human confirms the feature or accepts the decision, load the requirements context:

1. Read `specification/requirements/README.md`. For an existing corpus, start with the latest consolidation,
   or the baseline if none exists. Apply every live amendment it does not cover, in filename order. This
   includes amendments after a consolidation's cutoff even if they predate the consolidation file. For each ID,
   use the last block read.
2. Read the amendment files in open pull requests for concurrent work. Consult
   [ID allocation](../../../docs/agent-instructions/id-allocation.md) to find the next available ID.
3. In `specification/requirements/templates/`, open `requirement-block-template.md` and the document template
   for this change. Use `amendment-document-template.md` for an existing corpus. For the first refinement
   with no code or corpus, use `baseline-document-template.md`, set `type: baseline`, name the document
   `YYYYMMDDHHNN-baseline-requirements.md`, and allocate from `REQ-0001` at the gate.

Refine the discussion into requirements, functional and non-functional. Step 1 is not complete until you have
explicitly asked about each of these:

- **Security.** Does this affect authentication, authorization, or data access?
- **Performance and scalability.** Latency, throughput, or caching implications?
- **Observability.** Which logs, metrics, or traces are needed to operate this in production?
- **Backward compatibility.** Does this break an API contract, a cached structure, or a client integration?

Draft the requirements document in `specification/requirements/`:

- **File name:** `YYYYMMDDHHNN-<kebab-case-description>.md`.
- **IDs:** placeholders (`REQ-????`) until just before the gate.
- **Status:** every requirement is `ratified`.
- **Source:** every requirement cites what Step 0 established: `features` for branch A or B, `decisions` for
  C or D, both where both apply. A requirement that fits neither means Step 0 is incomplete; go back.
- **Metadata:** fill in `requirement-count` and `next-req-id`.

## Gate: requirements → planning

1. **Refresh the comparison.** Fetch the default branch. Read any new corpus changes and refresh the
   amendment files from open pull requests. Check each new requirement against the full current corpus and
   the open amendments. Identify which requirements are:
   - **superseded or retired** by a new one (re-emit with `status: retired` and `retired-by`);
   - **depended on** (reference in `parents`);
   - **in conflict** (resolve before going further);
   - **citing a decision superseded in Step 0** (revise to cite the new record, or retire);
   - **duplicated** in meaning under another ID, including in open merge requests.
2. **Assign real IDs** from the refreshed allocation source, per `docs/agent-instructions/id-allocation.md`. Run the
   [specification validator](../../../specification/requirements/README.md#validate-the-specification) before review.
3. **Present the complete set** in final formatted form, including every re-emitted block.
4. **Ask:**
   > *"Here are the [N] requirements I've drafted for this change, along with [M] existing requirements that
   > are affected. Do you approve these requirements as written, or are there corrections needed before I
   > begin implementation planning?"*

The requirements document and its feature file or decision record may merge as soon as they are approved. They are
decisions and do not wait for code.

## Step 2: implementation planning

After the human approves the requirements, read `specification/epics/README.md` and its
`epic-readme-template.md` and `story-template.md`. Plan small, self-contained changes.

1. **Define the feature flag.** Every epic that introduces new behaviour is gated behind a flag unless its
   Constraints section says why not. Record in the epic's metadata and Constraints:
   - the flag name, following the convention in `CLAUDE.md` Project context;
   - the default state: off in production at launch;
   - the removal criteria: the observable condition under which the flag can be deleted.
2. **Create the epic folder** `specification/epics/YYYY.MM.DD-<epic-name>/` with a README from
   `epic-readme-template.md`, `lifecycle: draft`, linking its parent requirements, features, and decisions.
3. **Draft each story as the technical lead.** Use the repository's primary model for each draft and
   revision. Use `story-template.md` for each independently mergeable story of 0–3 points.
   Write Acceptance Criteria first, then Implementation Notes that identify the files and patterns an implementer needs.
   Leave Verification and Files Modified empty until implementation.
4. **Run [adversarial story review](#adversarial-story-review)** on each draft. Once every story passes,
   present the epic, story links, point estimates, and verdicts. Ask a human to review the plan.
   Only a human can move the epic and stories to `ready`.

### Adversarial story review

1. Run the technical lead session on the repository's primary model. From that session, start a fresh
   [`junior-story-reviewer`](../../agents/junior-story-reviewer.md) for one draft.
   Give it the story path and the parent epic path. It may follow their references. Keep the planning
   conversation and earlier reviews out of the handoff so it sees what a new implementer would see.
2. Use a different model for the junior engineer. The reviewer defaults to Sonnet. Check which models
   actually ran using session metadata. In Claude Code, use `/status` for the lead and `/tasks` for
   the reviewer. If the models match, select another available reviewer model and rerun the review.
   If you cannot verify that a different model ran, report the blocker and keep the story in `draft`.
3. On **REVISE**, the technical lead answers each blocking question in the story or its references. Use
   the approved requirements and decisions. If they leave a product or architecture choice open, ask the
   human who owns it and take any change through the applicable approval gate. Start a fresh review of the
   revised draft. Repeat until the reviewer returns **PASS** or a blocking question needs a human answer.
4. On **PASS**, report the verdict and the two models to the human reviewer. Keep the story in `draft`
   until the human approves it. If an edit to the story or its references changes what the implementer
   must build or verify, review the revised draft again before approval.

## Step 3: implementation

Implement one `ready` story at a time after a human approves the epic. Follow the
[story execution procedure](../../../specification/epics/README.md#executing-a-story). Record the checks
and observed results for each acceptance criterion. Check **Files Modified** against the story commit.
Commit the verified story record with the implementation. Report the story as `in-progress` until the
reviewed change merges into the default branch.

## Step 4: close the loop

- Set the epic to `lifecycle: completed` after the last story completes on the default branch.
- Set the feature to `active` in both its file and its index row.
- If implementation showed a requirement's text to be wrong, write a **new amendment** revising it.
- If it showed a decision to be wrong, write a superseding decision record, then the amendment.
