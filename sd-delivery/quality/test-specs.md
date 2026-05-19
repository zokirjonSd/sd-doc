---
sidebar_position: 2
title: Test specs workflow
---

# Test specs workflow

This is the project's **spec-first** workflow for UI tests:
**write the spec, get sign-off, then write the test code.**

(See memory note [UI test_specs workflow](../../../.claude/projects/-Users-sd-StudioProjects-Projects-sddelivery2/memory/project_test_specs_workflow.md)
for the in-project shorthand; the production version is here.)

## Why spec-first

- Specs are cheap to revise. Test code is not.
- A spec doc forces the test author to think about the happy path
  AND edge cases before writing assertion stubs.
- Reviewers spot missing cases more easily in prose than in code.

## Scope

The workflow covers **54 pages** (the active screens of the app).
Each gets its own spec file.

## Spec file shape

For a screen `OrderManagePage`:

```markdown
# OrderManagePage — test spec

## Preconditions
- User is logged in as Agent
- Today's clients pulled
- Client X selected

## Happy path
1. Tap "+ line"
2. Pick product A, qty 3
3. Tap Save
4. Snackbar "Saved"
5. Floor row exists with pending=true

## Edge cases
| Case | Expected |
|---|---|
| No lines + Save | Save disabled |
| Server 500 on push | Row stays pending, snackbar "Saved" still shown |
| ... | ... |

## Anti-cases (error indicators)
- A red `showErrorSnackBar` MUST NOT fire on the happy path.
- `showErrorSnackBar` IS the error indicator — see
  [error-handling](../architecture/error-handling.md).
```

## Workflow

```mermaid
flowchart LR
  Draft[Draft spec] --> Review[PR review by QA + eng]
  Review --> Approved
  Approved --> Tests[Write test code from spec]
  Tests --> CI
```

## See also

- [Testing](./testing.md)
- [Error handling](../architecture/error-handling.md)
- [Coding standards](./coding-standards.md)

## Gotchas

- A spec that's been sitting unreviewed for a sprint is technical
  debt — review or close.
- Don't update the spec **after** the test code drifts. If the spec
  is wrong, fix the spec first, then the code.
