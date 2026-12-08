# Feature Name

| Field | Value |
|---|---|
| id | `FEAT-XXXX` |
| name | `kebab-case-name` |
| status | `in-progress` |
| domain | `domain-name` |
| depends-on | FEAT-XXXX · FEAT-XXXX |
| references | [Design](https://example.org/design) · [Epic](../../epics/YYYY.MM.DD-epic-name/README.md) |

## Business Value

<!--
Write all feature prose in Simplified Technical English. Use the same term for each capability throughout the file.
Describe the problem this feature solves and who benefits. Write from the perspective of the business or the
end user, not the implementation. A good entry answers:

  - What pain point, gap, or opportunity does this address?
  - Who is affected (customers, partners, internal operators)?
  - What is the measurable or observable improvement once this feature is live?

Example: "Customers receive a permanent download link by email. They often share the link. The system will
give each customer a download link that expires. This protects sellers' revenue. Customers can still download
their purchases from their accounts."
-->

## Description

<!--
Summarise what this feature does in plain language. Focus on the capability, not the technical approach.

  - What can a user or the system do after this feature exists that it could not do before?
  - What does "done" look like from a user or business perspective?
  - If this changes existing behaviour, what is changing and why?

A few sentences or a short paragraph. Technical details belong in epics and stories.
-->

## Success Criteria

<!--
Observable, business-facing outcomes. Not technical acceptance criteria (those live in stories).
Ask: "Could a non-engineer confirm this is true by using the product or reviewing a metric?"

Example:
  - [ ] A customer can re-download a purchased file from their account page without contacting support
  - [ ] A download link expires 72 hours after the system issues it
  - [ ] Support tickets about "lost download links" fall measurably within one month of launch
-->

- [ ] ...
- [ ] ...

## Scope

<!--
Explicit boundaries prevent scope creep and show reviewers what is intentionally deferred.

Included: the capabilities, user flows, or behaviours that ARE part of this feature.
Not included: related capabilities that are explicitly out of scope, each with a brief reason
("deferred to FEAT-XXXX", "out of scope for this release", "handled by existing behaviour").
-->

**Included:**
- ...

**Not included:**
- ...

## Assumptions

<!--
Anything assumed during planning that is not yet confirmed by implementation or an explicit stakeholder
decision. Flag each so it can be revisited. Write "None." if there are none.

Example:
  > ⚠️ **Assumption:** Each digital product has one file. We may need a separate decision for products with
  > more than one file.
-->

> ⚠️ **Assumption:** ...

## Related Requirements

<!--
REQ-NNNN IDs that implement this feature. Informational: the authoritative link is the `features` field on
each requirement. Keep this list current as requirements are added or retired.
-->

- REQ-XXXX · one-line description
- REQ-XXXX · one-line description
