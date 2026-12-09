# Source

The software that [`../specification/`](../specification/README.md) describes. There is no code here yet.

New to the repository? Start with [`../docs/getting-started.md`](../docs/getting-started.md).

## How code arrives

Code is added only by executing a story from an epic that a human has moved to `ready`
(see [Executing a story](../specification/epics/README.md#executing-a-story)). Commit the story file with
the implementation. **Files Modified** lists the other paths in that commit. **Verification** records how
the author checked the acceptance criteria and what happened.

## Layout

Top-level directories under `src/` are the solution's modules. Each one corresponds to a `domain:` tag in the
table in [`../specification/requirements/README.md`](../specification/requirements/README.md#domain-tags-prefixed-domain),
so a requirement's tags point at a place in this tree. When a story introduces a new top-level module, the
same change adds its row to that table.
