# BLT-64 — EOD summary disagrees with the PB statement

**Reporter:** Middle office · **Priority:** High · **Component:** fxblotter · **Affects:** 1.1.0

Since the 1.1 release, the evening reconciliation against the prime broker
statement keeps breaking. Example: fill **F-1007** (EURUSD buy 2,000,000)
executed on Friday 2024-03-08 at 21:30 New York time. The PB statement has it on
2024-03-08, but our summary puts it on **2024-03-09, a Saturday**.
`fills --date 2024-03-08` doesn't list it either.

To reproduce:

```sh
.venv/bin/python -m fxblotter.cli summary data/fills.jsonl
.venv/bin/python -m fxblotter.cli fills data/fills.jsonl --date 2024-03-08
```

## Acceptance criteria

1. Every fill is assigned to its trading date per README "Summary rules" rule 1,
   in both winter (EST) and summer (EDT).
2. `summary` and `--date` agree: the fills counted under date D in `summary` are
   exactly the fills that `fills --date D` lists.
3. Nothing else in the output changes: row totals, ordering, columns, and the
   UTC times shown by `fills`.

## Out of scope

The feed format, the FX 5 pm value-date rollover convention, and other desks or
time zones.
