# Review of the charge sheet

Criterion: S2 in [`SPEC.md`](../../SPEC.md), the charge sheet matches the case pack word for word, apart from fact IDs.

| Check | By | Compared | Result |
|---|---|---|---|
| Human | Shir and Anita, 2026-12-28 | The whole charge sheet in [`case/charge-sheet.md`](../../case/charge-sheet.md) with pages 3 and 4 of the case pack PDF: the case record, the 8 agreed facts, the open questions and the rules for using evidence | No differences in the text |
| Script | Claude Code, 2026-12-28 | Every passage of the charge sheet and the 7 profiles with the text of the PDF | All 202 passages found in the PDF |

The script was a one-time check and is not in the repository. A permanent test for S2 now compares the charge sheet with the text of the PDF: `tests/test_case.py`.
