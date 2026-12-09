# Skills

The three procedures of the specification-first process, written for an AI agent to execute.
[Claude Code](https://claude.com/claude-code) loads them from this directory. Each `SKILL.md` is plain
Markdown, so any other agent can be given the file as its instructions.

| Skill | Run it | What it does | Rationale |
|---|---|---|---|
| [`refine-change`](refine-change/SKILL.md) | Propose a change to product behaviour or implementation, or use `/refine-change` | Takes a product change through its feature or decision record, requirements, and implementation plan. A human approves each stage before implementation. | [End-to-end workflow, Part 2](../../docs/process/end-to-end-workflow.md#part-2-the-refinement-loop) |
| [`extract-requirements`](extract-requirements/SKILL.md) | `/extract-requirements` | Once per repository: reads an existing codebase and writes the baseline requirements document | [End-to-end workflow, Part 1](../../docs/process/end-to-end-workflow.md#part-1-bootstrap-a-baseline) |
| [`consolidate-requirements`](consolidate-requirements/SKILL.md) | `/consolidate-requirements [cut-off document ID]` | Folds the baseline and its amendments into one document without changing any requirement's meaning | [Requirements consolidation](../../docs/process/requirements-consolidation.md) |

Product changes include bug fixes and changes to architecture or runtime configuration outside `src/`.
To implement a `ready` story in a human-approved epic, follow the [story execution procedure](../../specification/epics/README.md#executing-a-story).
For maintenance of the process alone, edit the guide, template, skill, or validator directly. Follow its
conventions. If a request includes both kinds of work, apply the refinement gates to the product change.

The skills contain nothing specific to one product. They read the stack and conventions from the Project
context section of [`../../CLAUDE.md`](../../CLAUDE.md), so they can be copied to another repository
unchanged.

New to the process? Start with [`../../docs/getting-started.md`](../../docs/getting-started.md).
