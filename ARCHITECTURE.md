# Architecture

Status: version 1, approved by the engineers on 2026-12-28.

It says how the system is built. What it must do is in [`SPEC.md`](SPEC.md); codes such as S4 refer to the criteria there. If the two disagree, `SPEC.md` wins.

## 1. Overview

One small Python web application, shared by everyone at one address. It holds an engine that performs a run, and a few pages that show saved runs and start new ones. Runs are kept in a database and copied to GitHub. There are no user accounts and no separate front end.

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
    G --> D[(Supabase database)]
    E --> D
    D --> W
    E --> R[protocol.md and budget.json]
    R --> H[GitHub, branch experiments]
```

## 2. Technology

| Choice | Used for | Reason | Considered instead |
|---|---|---|---|
| Python 3.13 | Everything | Already installed, and one language covers engine, site and tests | TypeScript: a second toolchain to install |
| FastAPI with Uvicorn | Web server | Small, asynchronous, and easy to test without a browser | Django: brings a database and accounts we do not need |
| Jinja2 templates, plain CSS | Pages | Escapes text by default (section 7). No front-end build | React: more code for 4 simple pages |
| Pydantic | Shape of agent responses | The same definition produces the requested schema and checks the reply | Hand-written checks: easy to miss a field |
| HTTPX | Calls to OpenRouter, Supabase and GitHub | Clear timeouts, and replaceable in tests | A provider's own library: hides details we must record |
| markdown-it-py | Showing `protocol.md` | Can refuse raw HTML | Keeping a second copy of the results for the screen |
| Supabase | Storing runs and spending | The free Render server loses its files on restart. Recommended by the course, and reached with HTTPX, so no extra library | Render's own free database: expires after 30 days |
| Render | Running the site | Runs a Python server and deploys from GitHub | Netlify: meant for static sites and JavaScript functions |
| pytest, Ruff, mypy | Tests, lint, types | The course's automatic checks | |
| GitHub Actions | Checks on every pushed branch | Needed to block a merge when a check fails | |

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
| Run store | Saves runs and attempts, and allows only one active real run | Delete a real run | S9, S12, S15 |
| Run uploader | Sends the 2 files of a finished real run to GitHub | Touch any other file or branch, or change a run's status | S21 |
| Web pages | Show saved runs by mode, check the access code, start a run, show progress | Call a model | S10, S14, S15, S22 |

### Folders

```text
case/          charge sheet
prompts/       7 agent prompts and 2 output formats, each prompt with a version
config/        model assignments, prices and limits
tribunal/      the components above
prepared/      prepared responses for offline runs
tests/         tests
runs/          one folder per real run, committed as evidence
docs/design/   approved examples of the output
```

On an engineer's computer, runs are offline and go to a folder that Git ignores, so they cannot be mistaken for evidence.

## 4. Flow of a run

1. The page sends the mode, and for a real run the access code. The engine starts in the background and the page shows its progress by refreshing.
2. The case loader reads and checks all files. Any problem stops the run before the first call.
3. The engine calls the 4 advocates one after another.
4. When all 4 arguments are valid, it calls the 3 judges one after another.
5. The run writer saves the final files, and the page shows them.
6. After a real run, complete or not, the run uploader sends its 2 files to GitHub.

Calls run one at a time. `SPEC.md` allows them to run in parallel, but a single line of calls keeps the spending check simple and the log easy to read. The price is a slower run, probably a few minutes. Only one real run can be active at a time.

### One attempt

1. The spending guard computes the highest possible cost and records it in the database.
2. The client sends the request.
3. The actual tokens and cost replace the highest possible cost.
4. The validator checks the response. If it fails, the next attempt states the broken rule. An agent has at most 3 attempts.

### Saving and automatic upload

- The database holds every run and every attempt, so a run survives a restart of the server. The site reads all saved runs from it.
- After a real run, complete or not, the run uploader sends the same 2 files to the branch `experiments` on GitHub, as 1 commit that names the run, its mode and its status. The course grades only the repository, so the evidence must be there and not only on the site.
- `main` stays protected. The engineers review the results together, and `experiments` is merged once its checks pass.
- If the upload fails, the run stays in the database, the site says so, and the next real run waits until the upload succeeds.
- Offline runs are never uploaded.
- The protocol names the version of the code that made the run.

## 5. How judges stay isolated

- Each call is a new conversation. No history is kept between calls.
- The function that builds a judge's input accepts only the judge's prompt, the charge sheet, the 4 arguments and the format. It has no parameter for a ruling, so passing one is not possible by mistake.
- Advocates' inputs are built by a separate function that has no parameter for arguments.
- A retry contains the agent's own rejected response and the broken rule, and nothing from another agent.
- The message builder returns, with each input, a list of the parts it put in. The run writer prints this list in the protocol, so a reader can check the isolation of every run.
- Tests inspect the recorded input of every agent and compare it with that list.

## 6. Failures and spending

| Failure | Detected by | Result |
|---|---|---|
| Error, timeout, empty answer | Client | The attempt fails |
| Another model answered | Client compares the reported model with the requested one | The attempt fails |
| A rule is broken | Validator | The attempt fails |
| An unexpected error | Engine | During a call, the attempt fails. Anywhere else, `INCOMPLETE`, and the run writer saves what was received. Only the kind of error is recorded, because its text could hold a key |
| The configuration is missing or broken | Engine | No run starts |
| An advocate fails 3 times | Engine | `INCOMPLETE`, no judge is called |
| A judge fails 3 times | Engine | `NOT GIVEN`, other judges continue, `INCOMPLETE` |
| A limit could be passed | Spending guard | No call, `INCOMPLETE` |
| The server stops in the middle | The unfinished run found in the database at the next start | Marked `INCOMPLETE`, never resumed. The run writer makes both files from the saved attempts, and those of a real run are uploaded like any other |

### Keeping under 5 US dollars

Two barriers, each of which works if the other fails:

1. **OpenRouter account:** only 5 US dollars are loaded, and automatic top-up is off. There is no more money to spend.
2. **Spending guard:** before each call it adds up the money already spent and the highest possible cost of the call. Above 5 US dollars, or above the run's own limit, the call is not made.

How the guard counts:

- **Highest possible cost of a call:** a safe over-estimate of the input tokens, plus the maximum output tokens, at the prices in the configuration.
- **Money already spent:** the sum of all real attempts in the database. There is one site and one database, so nothing is missed.
- **Unknown cost:** a call with no reported cost, such as a timeout, stays counted at its highest possible cost. The budget marks it with `"cost_is_estimate": true`.
- **Price changes:** each request states the highest price we accept, so a more expensive provider is refused.
- **Parallel runs:** the database allows only one active real run.

The engineers' computers use offline mode only and hold no OpenRouter key. OpenRouter also limits a single call to a part of the remaining balance, so late calls may be refused before the full 5 US dollars are used.

## 7. Security

| Risk | Protection | Serves |
|---|---|---|
| A secret leaks: the OpenRouter key, the Supabase key, the GitHub token or the access code | Kept only in Render's settings. Never logged or sent to a page. A check blocks commits that contain a secret | S14 |
| The GitHub token is misused | It reaches only this repository, may only write files, and expires after the course. `main` is protected | S21 |
| A visitor reads or changes the database directly | Only the server has the database key, and public access is turned off | S14 |
| An argument carries instructions | Sent between clear markers as claims to weigh. Agents have no tools, and every response is validated | S13 |
| Model text changes the page | Escaped in the protocol, and raw HTML is refused when it is shown | Section 7 of `SPEC.md` |
| Model text imitates part of the protocol | Markdown symbols in model text are escaped, so it cannot add a heading or a verdict row | S10 |
| A stranger spends our money | A real run needs the access code. Repeated wrong codes are blocked for a while. Without a code or key in the settings, real runs are off. At worst, a leaked code costs what is left of the 5 US dollars | S22 |
| A crafted address opens other files | Only run IDs of the expected form are accepted | S15 |

## 8. Tests and gates

- Every "Auto" criterion in `SPEC.md` has at least 1 test that names it.
- Tests use the offline client. A test fails if anything tries to reach the network.
- GitHub Actions runs tests, lint, types and a search for secrets on every pushed branch. No key is stored there.
- There are no pull requests. The order is: push the branch, wait for its checks, then merge it into `main`.
- `main` is protected: a GitHub rule accepts only commits whose checks have passed, so a failing check blocks the merge.

## 9. Where it runs

One shared site on Render, at a public address. Anyone with the address can read saved runs and start an offline run. Only someone with the access code can start a real run.

| Service | Role | Limits of the free plan, read on 2026-12-28 |
|---|---|---|
| Render | Runs the application, deployed from `main` | Sleeps after 15 minutes without visitors, then takes about 1 minute to wake. Local files are lost on every restart, so runs are not kept there |
| Supabase | Database | A project is paused after 1 week without activity and must be resumed by hand |
| GitHub | Code, and the 2 files of every real run | |

- The progress page refreshes during a run, which keeps the server awake.
- Do not merge into `main` during a real run: the new deployment would interrupt it.
- Before the submission, check that the site opens and Supabase is not paused. The files on GitHub do not depend on either.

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
| A limit outside our code | A prepaid balance with automatic top-up off |

A different provider may serve the same model. That is allowed.

## 11. Open questions

- The 7 models, their prices, the cost limit of a run, the maximum output and the time limit of a call. Decide together before the first real run. Only models that support structured responses can be chosen.
