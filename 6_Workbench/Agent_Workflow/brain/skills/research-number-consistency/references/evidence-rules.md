# Evidence and Change-List Rules

Read this reference for the project's known number-consistency hazards or when preparing the final draft.

## Evidence order

1. Raw experiment files and experiment program fields.
2. Current analysis code and a deterministic recomputation from the raw source.
3. Formal paper or authoritative report.
4. Derived CSV, index, slide, or historical document.

A lower layer never replaces a higher layer merely because it is newer or easier to quote.

## Project-specific traps

### Omission versus `1−ACC`

- In the old raw CSVs, `Correct == 0` includes both incorrect responses and non-responses.
- Identify non-response from missing `Response`/`RT`, not from `Correct == 0`.
- Filter `stage == formal` before calculating research-result percentages.
- Do not call `1−ACC` a timeout rate or omission rate.
- `85.8%` is the all-trial incorrect rate `1−ACC` (incorrect responses plus non-responses).
- `71.6%→5.2%` is the G1→G6 true non-response proportion.
- The G6 formal-only `1−ACC` is `10.9%`; `12.9%` came from a derived file that included practice rows.
- The old derived `spe_subject_level_old.csv.omit_rate` was produced without a formal-only filter and is not a valid omission measure.

Reference case:

- `../../../briefs/20261207_85.8标签修订变更清单.md`

### Sample phase

- Paper v5.3 model results use the 17-person stage sample.
- The 29-person analysis is project progress unless explicitly approved as the paper result.
- Never merge 17-person and 29-person claims in one answer without saying which is which.

### Fit and identifiability

- Positive-definite Hessian does not make every parameter interpretable.
- Higher ELPD does not establish a psychological mechanism.
- M-T1's free `ρ` remains unidentifiable; do not quote M-T1 vs M-T3 ELPD as a model-selection result.
- M-T2 cannot enter formal model comparison without its production likelihood.

## Required change-list structure

```markdown
# <Topic> change list
> Date / status / scope / authority

## Decision summary
## Definitions and denominators
## Source chain and recomputation
## Change list
| ID | Priority | Locator | Old | New | Evidence | Impact |

## Code and derived-data actions
## Correct or unchanged locations
## Historical or out-of-scope locations
## Residual risks
## Reproduction and validation
## File fingerprints
```

Each row must answer:

- What exactly is wrong or stale?
- What should replace it?
- What is the strongest evidence and locator?
- Which files and conclusions are affected?
- Is it a wording fix, a numeric change, or a sample-definition change?
- What remains unverified?

## Validation

- Scan active and historical scopes separately.
- Check all concrete file references.
- Verify exact counts and percentages independently.
- Confirm that no formal file changed.
- State limits such as image-only slides or unavailable document renderers.
