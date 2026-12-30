# LESSONS - auto-maintained by scripts/lessons.py

> Machine-owned. Do NOT hand-edit. Changes are overwritten on the next `lessons.py` write.
> Canonical state lives in `.specs/lessons.json`. Edit lessons only via the script.
> promote_threshold=2 distinct features · window_days=45 · quarantine_threshold=2

## Confirmed (load these at Specify/Design)

Corroborated across multiple features. Safe to apply as guidance.

_none_

## Candidates (under observation - do NOT load as guidance yet)

Seen once or not yet corroborated. Tracked, not trusted.

### L-001 - To pin a 'not adjacent to a digit' rule, test a digit on each side separately; a number with digits on both sides lets either lookaround alone pass.
- signal: `surviving_mutant` · recurrence: 1 feature(s) · scope: `tests` · harmful: 0
- features: opportunity-watch
- evidence: tests/test_validate.py:248 (M07/M08) (tests)
- last seen: 2026-12-30T14:20:25Z

### L-002 - When a rule reads 'X or Y whose ...', state whether X and Y are judged together or separately, and test a case where the two readings differ.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `spec` · harmful: 0
- features: opportunity-watch
- evidence: P1-AC33 (M12) (spec)
- last seen: 2026-12-30T14:20:25Z

## Quarantined (failed when applied - ignore)

A confirmed lesson that recurred alongside failure. Kept for the maintainer to review.

_none_
