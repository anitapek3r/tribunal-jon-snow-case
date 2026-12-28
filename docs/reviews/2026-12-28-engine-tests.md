# Check of the engine's tests

Done by Claude Code on 2026-12-28. The engineers have not reviewed the engine yet.

The tests were written from `SPEC.md` and committed before the code. To learn whether they notice a fault, the code was broken on purpose in 14 ways, each in its own copy of the project. A fault counts as caught when at least 1 test failed.

| Fault put in on purpose | Failed tests |
|---|---|
| Any text is accepted as a verdict | 4 |
| A reason or point may cite no fact | 2 |
| A closing may have 121 words | 2 |
| 4 attempts instead of 3 | 6 |
| An answer from a different model is accepted | 1 |
| A failed judge is not reported | 3 |
| The trial continues after an advocate failed | 4 |
| Text in an argument can close its data block | 1 |
| The project cap is ignored | 3 |
| The run limit is ignored | 3 |
| An unknown cost counts as 0 | 1 |
| Model text is not escaped in the protocol | 1 |
| Saved files can be overwritten | 1 |
| A charge sheet with a missing fact is accepted | 1 |

All 14 were caught. Without a fault, all 112 tests passed.

## What went wrong on the way

- On the first run of the code, 2 of the 112 tests failed. One found a real fault: the offline label was written in capitals and did not match the required text. The other was a fault in the test: it did not remove the page header of page 4 of the PDF, because a page break stands before it. Only the removal of that header was corrected. The comparison is still word for word.
- The install command failed in a fresh copy, because Python could not tell which folder is the program. `pyproject.toml` now names it.

## What this does not show

No real model was called. The tests use prepared answers, so they say nothing about how well a model argues or how often it breaks the format.
