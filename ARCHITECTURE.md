# Architecture

Status: draft 3, 2026-12-28. Awaiting approval.

It says how the system is built. What it must do is in [`SPEC.md`](SPEC.md); codes such as S4 refer to the criteria there. If the two disagree, `SPEC.md` wins.

## 1. Overview

One small Python web application. It holds an engine that performs a run, and a few pages that start a run and show its files. There is no database, no user accounts and no separate front end.

```mermaid
flowchart LR
    U[Reader's browser] --> W[Web pages]
    W --> E[Engine]
    F[Charge sheet, prompts, model assignments] --> E
    E --> V[Validator]
    E --> G[Spending guard]
    G --> C{Model client}
    C -->|real run| O[OpenRouter]
    C -->|offline run and tests| P[Prepared responses]
    E --> R[Run folder: protocol.md and budget.json]
    R --> W
```

## 2. Technology

| Choice | Used for | Reason | Considered instead |
|---|---|---|---|
| Python 3.13 | Everything | Already installed, and one language covers engine, site and tests | TypeScript: a second toolchain to install |
| FastAPI with Uvicorn | Web server | Small, asynchronous, and easy to test without a browser | Django: brings a database and accounts we do not need |
| Jinja2 templates, plain CSS | Pages | Escapes text by default (section 7). No front-end build | React: more code for 4 simple pages |
| Pydantic | Shape of agent responses | The same definition produces the requested schema and checks the reply | Hand-written checks: easy to miss a field |
| HTTPX | Calls to OpenRouter | Clear timeouts, and replaceable in tests | A provider's own library: hides details we must record |
| markdown-it-py | Showing `protocol.md` | Can refuse raw HTML | Keeping a second copy of the results for the screen |
| Files in the repository | Storing runs | A run is 2 files, and the files are the evidence | Supabase: a service to run for a handful of runs |
| pytest, Ruff, mypy | Tests, lint, types | The course's automatic checks | |
| GitHub Actions | Checks on every pull request | Needed to block a merge when a check fails | |

These are the only planned dependencies. Any other needs an engineer's approval.

## 3. Components

| Component | Responsibility | Must not | Serves |
|---|---|---|---|
| Case loader | Reads the charge sheet, prompts, formats and model assignments. Stops if the question or a fact is missing | Change any text | S2, S16 |
| Message builder | Builds the exact input of one agent | Receive judges' rulings or model names | S3, S4, S13, S19 |
| Engine | Order of calls, attempts, status of the run | Check content or talk to OpenRouter itself | S1, S7, S11 |
| Validator | Accepts or rejects a response and names the broken rule | Repair a response | S5, S6 |
| Spending guard | Allows or refuses each call | Be skipped by any real call | S12 |
| Model client | Sends one request and returns the reply, model, tokens and cost. Has a real and an offline version | Retry on its own | S9, S14 |
| Run writer | Writes `protocol.md` and `budget.json` | Combine or count verdicts | S8, S9, S10, S16 |
| Run uploader | Commits and pushes the 2 files of a finished real run | Touch any other file, force a push, or change a run's status | S21 |
| Web pages | Start a run, show progress, show saved files | Call a model | S10, S14, S15 |

### Folders

```text
case/          charge sheet
prompts/       7 agent prompts and 2 output formats, each prompt with a version
config/        model assignments, prices and limits
tribunal/      the components above
tests/         tests and prepared responses
runs/          one folder per real run, committed as evidence
docs/design/   approved examples of the output
```

Offline runs go to a separate folder that Git ignores, so they cannot be mistaken for evidence.

## 4. Flow of a run

1. The page sends the mode, and for a real run the access code. The engine starts in the background and the page shows its progress by refreshing.
2. The case loader reads and checks all files. Any problem stops the run before the first call.
3. The engine calls the 4 advocates one after another.
4. When all 4 arguments are valid, it calls the 3 judges one after another.
5. The run writer saves the final files, and the page shows them.
6. After a real run, complete or not, the run uploader sends its 2 files to GitHub.

Calls run one at a time. `SPEC.md` allows them to run in parallel, but a single line of calls keeps the spending check simple and the log easy to read. The price is a slower run, probably a few minutes. Only one real run can be active at a time.

### One attempt

1. The spending guard computes the highest possible cost and records it in `budget.json`.
2. The client sends the request.
3. The actual tokens and cost replace the highest possible cost.
4. The validator checks the response. If it fails, the next attempt states the broken rule. An agent has at most 3 attempts.

### Automatic upload

- Real runs are made on one branch, `experiments`, and uploaded there. `main` stays protected, and the results reach it through a reviewed pull request.
- A real run starts only on that branch, with no uncommitted changes and with everything from GitHub already pulled. All runs are then present, so the spending sum is complete, and each run can be traced to the exact code and prompts it used.
- The uploader checks the 2 files for secrets, then makes 1 commit that names the run, its mode and its status.
- Incomplete runs are uploaded too, so that no result can be left out quietly.
- If the upload fails, the run stays saved on the computer and the page says so. The next real run waits until the upload succeeds.
- Offline runs are never uploaded.
- The other engineer sees new runs on her own site after `git pull` on that branch.

## 5. How judges stay isolated

- Each call is a new conversation. No history is kept between calls.
- The function that builds a judge's input accepts only the judge's prompt, the charge sheet, the 4 arguments and the format. It has no parameter for a ruling, so passing one is not possible by mistake.
- Advocates' inputs are built by a separate function that has no parameter for arguments.
- A retry contains the agent's own rejected response and the broken rule, and nothing from another agent.
- Tests inspect the recorded input of every agent.

## 6. Failures and spending

| Failure | Detected by | Result |
|---|---|---|
| Error, timeout, empty answer | Client | The attempt fails |
| Another model answered | Client compares the reported model with the requested one | The attempt fails |
| A rule is broken | Validator | The attempt fails |
| An advocate fails 3 times | Engine | `INCOMPLETE`, no judge is called |
| A judge fails 3 times | Engine | `NOT GIVEN`, other judges continue, `INCOMPLETE` |
| A limit could be passed | Spending guard | No call, `INCOMPLETE` |
| The program stops in the middle | The unfinished run folder found at the next start | Marked `INCOMPLETE`, never resumed |

### Keeping under 5 US dollars

- **Highest possible cost of a call:** a safe over-estimate of the input tokens, plus the maximum output tokens, at the prices in the configuration.
- **Money already spent:** the sum of all `budget.json` files of real runs.
- **Unknown cost:** a call with no reported cost, such as a timeout, stays counted at its highest possible cost.
- **Price changes:** each request states the highest price we accept, so a more expensive provider is refused.
- **Two computers:** each one sees only the runs in its own copy. Real runs are therefore made from one computer, after `git pull`, and uploaded automatically. The 5 dollar limit on the OpenRouter key protects both.

## 7. Security

| Risk | Protection | Serves |
|---|---|---|
| The API key leaks | Read on the server from `.env`, which Git ignores. Never logged or sent to a page. A check blocks commits that contain a key | S14 |
| An argument carries instructions | Sent between clear markers as claims to weigh. Agents have no tools, and every response is validated | S13 |
| Model text changes the page | Escaped in the protocol, and raw HTML is refused when it is shown | Section 7 of `SPEC.md` |
| Model text imitates part of the protocol | Markdown symbols in model text are escaped, so it cannot add a heading or a verdict row | S10 |
| A stranger spends our money | A real run needs the access code. Without a code or key in the settings, real runs are off | Section 6 of `SPEC.md` |
| A crafted address opens other files | Only run IDs of the expected form are accepted | S15 |

## 8. Tests and gates

- Every "Auto" criterion in `SPEC.md` has at least 1 test that names it.
- Tests use the offline client. A test fails if anything tries to reach the network.
- GitHub Actions runs tests, lint, types and a search for secrets on every pull request. No key is stored there.
- `main` is protected: a failing check blocks the merge.

## 9. Where it runs

The application runs only on the engineers' own computers and accepts connections only from the computer it runs on. All real runs are made from one of them. The saved runs are in the public repository, so anyone can read them without the application. The site itself is not published on the internet.

## 10. What OpenRouter provides

Read in the OpenRouter documentation on 2026-12-28. Confirm each with the chosen models before the first real run.

| We need | OpenRouter feature |
|---|---|
| Cost of each call | `usage.cost` in the response |
| Which model answered | `model` in the response |
| Structured responses | `response_format` with a strict `json_schema`, for models that support it |
| Refuse providers that ignore our settings | `provider.require_parameters` |
| Refuse higher prices | `provider.max_price` |
| No replacement model | We send 1 model and no list of fallbacks |
| A limit outside our code | A credit limit on the API key |

A different provider may serve the same model. That is allowed.

## 11. Open questions

- The 7 models, their prices, the cost limit of a run, the maximum output and the time limit of a call. Decide together before the first real run. Only models that support structured responses can be chosen.
