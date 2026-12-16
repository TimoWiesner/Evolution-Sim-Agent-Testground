# IMPLEMENT phase skill

Carry out the plan of this cycle, `tasks/<TASK-ID>/handoffs/plan-cycle<N>.md`, test-driven. Read it first, together with the task, the code it names and, in cycle 2 or later, the gaps of the last review.

## Test-driven, step by step
Work through the plan's steps in order. For each step:

1. **Test first.** Write the test or tests the plan names for this step. Run them and see them fail for the expected reason (missing behaviour, not a typo or a build error). Note the failing run.
2. **Implement** the smallest change that makes them pass.
3. **Green.** Run the new tests and the tests of the code you touched until they pass. Tidy up while they stay green.

Run the whole test suite at least at the end; during the work, targeted tests are enough.

Where test-first does not fit (documents and ADRs, drawing on screen, a long measurement), write the check right after the change and say so in the handoff. Logic behind a UI still gets its tests first.

## Rules for tests
- A test proves its "Must have" point under the conditions the point names: with default parameters when it says so, through `./evosim` when it is about a command, with the real initial population instead of hand-placed organisms when the point is about the running simulation.
- Never weaken, skip or delete a test to get green, and never special-case test inputs in product code. If an earlier test or a recorded value (for example a state hash) has to change, give the reason in the handoff.
- Tests are deterministic: fixed seeds, no wall clock.

## Deviations and blockers
- Follow the plan. If a step turns out wrong, do what is right for the task and record the deviation and its reason in `implement-cycle<N>.md`.
- If something cannot be done, report it as a blocker with what you tried. Never claim a test passes without running it.

## Before the handoff
- Run the "Done when" commands of the plan and record each command with its real exit status.
- Go through the plan's acceptance map: for each "Must have" point, the test or command that proves it and its result. Write this list to `implement-cycle<N>.md`.
- Update `docs/STATE.md`, and `docs/ARCHITECTURE.md` and ADRs where the design changed.

## Required handoff
The runner prompt specifies `tasks/<TASK-ID>/handoffs/<phase>-cycle<N>.json`. Write UTF-8 JSON containing:
```json
{"task_id":"TASK-001","phase":"implement","cycle":1,"summary":"...","changed_files":[],"decisions":[],"tests":[{"command":"...","exit_code":0,"notes":"..."}],"risks":[],"next_steps":[],"verdict":"N/A","gaps":[]}
```
Use actual ID/cycle; `verdict` is only `PASS` or `FAIL` for REVIEW; for other phases `N/A`. `tests` lists the commands you actually ran, with their real exit status. JSON file must exist even on failure; record facts rather than inventing. All findings must survive fresh context. Do not edit orchestration state or commit yourself; the runner commits each phase.
