# IMPLEMENT phase skill

Carry out the plan of this cycle, `tasks/<TASK-ID>/handoffs/plan-cycle<N>.md`, test-driven. Read it first, together with the task, the code it names and, in cycle 2 or later, the gaps of the last review.

## Test-driven, step by step
Work through the plan's steps in order. For each step:

1. **Test first.** Write the test or tests the plan names for this step. Run them and see them fail for the expected reason (missing behaviour, not a typo or a build error). Note the failing run.
2. **Implement** the smallest change that makes them pass.
3. **Green.** Run the new tests and the tests of the code you touched until they pass. Tidy up while they stay green.

A red test is the start of a step, not its end: go on until the step is green, then take the next step. Never end a call with red tests you wrote and no attempt to make them pass. If you find red tests from an earlier call, make them pass before writing new ones.

During the work run targeted tests; run the whole test suite at the end, not at the start (it may contain long runs). If a command is still running, wait for it or keep working; it is never a reason to stop.

Where test-first does not fit (documents and ADRs, drawing on screen, a long measurement), write the check right after the change and say so in the handoff. Logic behind a UI still gets its tests first.

## Rules for tests
A test counts only if it would fail without the behaviour. For each one, check:
- **Both sides.** A threshold or limit is tested just below and at or above it; a rule that allows something is also tested where it must refuse.
- **One rule at a time.** When several rules could cause the same outcome (no resources and no room, out of sight and out of reach), set the case up so that only the rule under test applies.
- **Exact values.** Assert the expected energy, count, cause or position, not only "it changed" or a loose bound.
- **Every case named.** All kinds, all causes, all counters the point lists, not one example.
- **Real path.** The point's conditions: default parameters when it says so, through `./evosim` when it is about a command, the configured initial population when it names one, the simulation's own tick instead of calling a helper directly.

Never weaken, skip or delete a test to get green, and never special-case test inputs in product code. If an earlier test or a recorded value (for example a state hash) has to change, give the reason in the handoff. Tests are deterministic: fixed seeds, no wall clock.

## Use the phase
- The phase ends when every step of the plan is done and the "Done when" commands pass, or when the time limit is close. Stopping early with steps left is a failed phase, however honestly it is reported.
- A failing criterion is work, not a blocker: find the cause from data (measure, log, write a small diagnostic), try more than one approach and keep the one that works. A blocker is only something you cannot change from the workspace (a missing system resource, a contradiction in the specification); record what you tried.
- Follow the plan. If a step turns out wrong, do what is right for the task and record the deviation and its reason in `implement-cycle<N>.md`. Never claim a test passes without running it.

## Before the handoff
- Run the "Done when" commands of the plan and record each command with its real exit status.
- Go through the plan's acceptance map: for each "Must have" point, the test or command that proves it and its result. Write this list to `implement-cycle<N>.md`.
- Update `docs/STATE.md`, and `docs/ARCHITECTURE.md` and ADRs where the design changed.

## Required handoff
The runner prompt specifies `tasks/<TASK-ID>/handoffs/<phase>-cycle<N>.json`. Write UTF-8 JSON containing:
```json
{"task_id":"TASK-001","phase":"implement","cycle":1,"summary":"...","changed_files":[],"decisions":[],"tests":[{"command":"...","exit_code":0,"notes":"..."}],"risks":[],"next_steps":[],"verdict":"N/A","gaps":[],"complete":true}
```
Use actual ID/cycle; `verdict` is only `PASS` or `FAIL` for REVIEW; for other phases `N/A`. `complete` is `true` only when every step of the plan is done and its "Done when" commands pass, `false` otherwise. `tests` lists the commands you actually ran, with their real exit status. JSON file must exist even on failure; record facts rather than inventing. All findings must survive fresh context. Do not edit orchestration state or commit yourself; the runner commits each phase.
