---
name: research-number-consistency
description: "Audit a research number, label, denominator, or sample-phase claim across papers, tables, code, source data, reports, and slides. Use before changing a formal number or when checking whether old values remain in other deliverables."
---

# Research Number Consistency

Produce an evidence-backed change list without modifying formal deliverables. A number is usable only when its denominator, sample phase, data version, code path, and source location are explicit.

## Before starting

Read the project memory required by `../../AGENTS.md`, especially `../../me.md`, `../../voice.md`, `../../facts.md`, and the relevant decisions. For this repository, preserve the existing authorization and data boundaries.

Define:

- the exact claim being audited;
- the intended denominator and sample phase;
- the formal version and deadline;
- which paths are current, supporting, historical, or out of scope.

If these cannot be determined from records or a direct user statement, ask one focused question before scanning.

## Workflow

1. Freeze the scope: target terms, paths, version, and known exclusions. Record hashes of decisive source files.
2. Run the read-only scanner:

   ```powershell
   python -X utf8 scripts/audit_number_refs.py `
     --root <repository-root> `
     --path <relative-path> `
     --term "<number-or-term>"
   ```

   Repeat `--path` and `--term` as needed. Add text extensions only when necessary; CSV values are usually better handled by a purpose-built calculation.

3. Trace the claim to the earliest defensible source. Prefer raw data or experiment code, then current analysis code and deterministic recomputation, then formal papers/reports, then derived indexes.
4. Recompute the smallest sufficient metric yourself. Report numerator, denominator, filters, exclusions, units, rounding, and code path. Compare raw and merged data when both exist.
5. Classify every occurrence:
   - label-only error;
   - numeric error;
   - sample or denominator mismatch;
   - historical copy that should remain unchanged;
   - correctly stated usage.
6. Separate immediate wording fixes from changes that alter values, sample definitions, or conclusions. Do not bundle a relabeling task with an unreviewed table rebuild.
7. Write a draft change list under `../../briefs/` using the format in `references/evidence-rules.md`. Include old text/value, proposed text/value, evidence path, precise locator, impact, and residual risk.
8. Re-run the scan after the draft. Verify that every active occurrence is classified and that historic records were not chosen for bulk replacement.
9. Stop before editing formal documents, code, data, or slides unless the user explicitly authorizes those specific changes.

## Decision rules

- Never infer a value from a derived CSV when raw data can answer the question.
- Never treat one field name as proof of semantics; inspect how it is calculated.
- Do not use a global find-and-replace for numbers. The same figure can be correct under one definition and wrong under another.
- Do not collapse a denominator or sample-phase change into a cosmetic label fix.
- Record correct occurrences and no-change files; they are part of proving coverage.
- Report image-only slide content as unscanned if no visual/OCR review was performed.
- Use repository-relative paths in long-term memory and reports.

For this project's known omission/timeout and sample-phase pitfalls, read `references/evidence-rules.md`. Read it whenever auditing omission, accuracy, convergence, or 17/29-person model claims.

## Done criteria

- The target metric has one explicit definition and associated source chain.
- Every in-scope occurrence has a locator and disposition.
- Old and proposed values are separated.
- Historical files and image-only content are explicitly accounted for.
- Validation results and unresolved risks are stated.
- No formal file changed without action-time approval.
