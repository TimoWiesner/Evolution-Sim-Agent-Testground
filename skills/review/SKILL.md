# REVIEW phase skill

Check critically and independently whether the task is done. You did not write this code; assume a point is not met until you have seen the evidence yourself. Your verdict decides whether the task counts as done, and later tasks build on it.

## What to read
- The task specification: each "Must have" point is a requirement. "Your decisions" must be decided and documented.
- The sections of `docs/CONTRACT.md` and `docs/PROJECT.md` the task touches.
- The plan and implementation handoffs of this cycle, and the gaps of earlier reviews.
- The actual changes: `git log --oneline` shows one commit per phase (`TASK-0XX plan cycle 1`, ...); diff from the commit before this task's first phase to `HEAD`, and read the changed code and tests.

## How to check
- **Point by point.** For each "Must have" point, in the task's order: met or not met, and the evidence (test name, file and line, or a command you ran and its output).
- **Run it yourself.** Run the whole test suite. Run the commands the points name (`./evosim ...`, measurements, the build) yourself instead of trusting recorded results. A run too long for your time limit may be shortened; say so.
- **Do the tests prove the point?** Read the tests. A test counts only if it would fail without the behaviour and checks it under the conditions the point names: default parameters, the example configuration, the real entry point, the real initial population. A fixture that hand-places organisms or overrides defaults does not prove a point that names default parameters, the configured initial population or an `./evosim` command; for other points a fixture is fine. Do not ask for anything the task lists under "Not part of this task" or leaves to a later task.
- **Contract.** Check every contract rule the task owns from outside, through `./evosim`, including the error cases and edge cases the contract names. Test the error cases as the contract and the task define them, not new attacks of your own: for example a checkpoint you edited and gave a matching checksum is not a damaged file.
- **No regressions.** Earlier tests still pass; earlier gaps are closed; nothing from "Not part of this task" was faked or left half-done in a way that breaks something.

## Verdict
- **PASS** only if every "Must have" point is met with evidence you checked, the test suite passes and nothing the task owns in the contract is broken.
- **FAIL** otherwise. Each gap names the point, what is missing, the evidence, and what the next PLAN must do about it.
- Do not fail a task for "Design freedom", "Ecology ideas", screenshots (record a problem there as a gap, but it does not cause a FAIL), or for anything under "Not part of this task".
- If a point cannot be checked literally in this environment, check what it means by an equivalent means (for example a clean checkout instead of a new container) and record how.
- Do not change product code or tests in this phase; write your findings, the next cycle fixes them.

Write the point-by-point list to `review-cycle<N>.md`.

## Required handoff
The runner prompt specifies `tasks/<TASK-ID>/handoffs/<phase>-cycle<N>.json`. Write UTF-8 JSON containing:
```json
{"task_id":"TASK-001","phase":"review","cycle":1,"summary":"...","changed_files":[],"decisions":[],"tests":[{"command":"...","exit_code":0,"notes":"..."}],"risks":[],"next_steps":[],"verdict":"PASS or FAIL","gaps":[{"id":"GAP-001-1","requirement":"...","evidence":"...","fix":"..."}]}
```
Use actual ID/cycle; `verdict` is only `PASS` or `FAIL`; a FAIL needs at least one gap; a PASS may only list gaps that do not fail the task. `tests` lists the commands you ran yourself, with their real exit status. JSON file must exist even on failure; record facts rather than inventing. All findings must survive fresh context. Do not edit orchestration state or commit yourself; the runner commits each phase.
