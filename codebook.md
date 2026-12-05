# Codebook: sentiment toward Zephyr documentation

Unit of coding: one issue or pull request (title, description, and, for pull requests, the comments).
All records carry the label "area: Documentation".

## Step 1: sentiment label (`sentiment` / `final_label`)

Label what the record says about the documentation itself.

| Label | Use when |
|---|---|
| positive | Someone praises or approves the documentation or the documentation change (for example "Nice cleanup", "this looks good now"). A bare "thanks" to the author counts only if it is clearly about the docs. |
| negative | The author or a reviewer states that documentation is missing, incorrect, unclear, outdated, or inconsistently formatted. |
| both | The record contains both a positive and a negative statement about the documentation. |
| neither | Nothing is said about the quality of the documentation. This includes remarks about code, CI, build errors, review delays, commit messages, or a PR that only adds or edits documentation without stating a problem. |

Boundary rules:
- Complaints about code, CI failures, review speed, or merge process do not count, even in a documentation PR.
- A PR that only adds documentation or release notes, with no stated problem, is neither.
- A PR that fixes a stated documentation problem (wrong path, broken link, markup that hid content, a missing description) is negative, even if the fix is small.
- If the stated problem is about something else (for example Python package conflicts) and the docs change is only the vehicle, it is neither.
- Decide from the title, description, and comments together. Comments alone are not enough.

## Step 2: cause category (`final_cause_code`), for negative and both only

One main category per record.

| Group | Category | Definition |
|---|---|---|
| Content | Missing | The documentation lacks information the reader needed (a step, an API, a note, a process). |
| Content | Incorrect | The documentation states something wrong or broken (wrong path, version, or number; a broken link or rendering). |
| Presentation | Unclear | The information is there but confusing, ambiguous, or hard to follow or find. |
| Presentation | Inconsistent formatting | Formatting or wording differs from the rest of the documentation or its guidelines. |
| Other | Other | A documentation complaint that fits none of the above (for example redundant content). |

"Outdated" (once correct, now stale) was considered but no record needed it. If one appears, add it to Content.

## How the final labels were decided (`final_method`)

- unanimous: all three labelers chose the same label.
- majority: two of three chose the same label.
- adjudicated: no majority, or a majority label that conflicted with this codebook, decided by one team member using the rules above.
