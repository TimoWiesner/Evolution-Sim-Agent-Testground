# PLAN phase skill

Write the implementation plan that the IMPLEMENT phase will follow step by step. It starts in a fresh process and knows only the files, so the plan must be complete and concrete enough to work from without guessing. Do not change product code or tests in this phase; you may write the plan, ADRs and other planning documents.

## Before planning
- Read the task's "Must have", "Your decisions" and "Not part of this task", and the sections of `docs/CONTRACT.md` and `docs/PROJECT.md` the task refers to.
- Read the code the task builds on. Name only modules, functions and files that exist or that this plan creates; check names and signatures in the code, not from memory.
- On a replan (cycle 2 or later): read the last review handoff. Every gap must be closed by a step of the new plan.

## The plan: `tasks/<TASK-ID>/handoffs/plan-cycle<N>.md`
Required, with these sections in this order:

1. **Acceptance map.** One row per "Must have" point, in the task's order, quoted briefly: how it will be met, and the test (file and test name) or recorded command that will prove it. A point that a unit test alone cannot prove (for example "with default parameters", "with the example configuration", a command of `./evosim`) gets a check through that real path: the default configuration, the real entry point, no hand-made shortcut around the behaviour in question. For each test, name the counter-case that makes it fail without the behaviour: the other side of a threshold, the case the rule must refuse, and how other rules are kept out of the way.
2. **Steps.** Small, ordered steps. Each names the files to create or change, the interfaces (names, signatures, data formats), and the test or tests written first in that step and what they assert. Steps that only make sense together are one step. Every step is a slice of behaviour: its tests and the code that makes them pass. No step is tests alone ("write all tests first") or code alone; after each step its tests are green, so the work can stop after any step and what is done works.
3. **Decisions.** Every item of "Your decisions": the choice, the reason, and where it will be documented.
4. **Risks.** What could go wrong (performance, determinism, changes that break earlier tests or recorded values) and how the step handles it.
5. **Done when.** The exact commands the IMPLEMENT phase runs at the end (the whole test suite, plus any `./evosim` command a criterion needs), and the expected result.
6. **Gaps closed** (replan only). Each review gap ID and the step that closes it.

Keep to the task: nothing from "Not part of this task", no features from later tasks. If the time limit makes the plan too large, plan the "Must have" points first and say what is left out.

## Required handoff
The runner prompt specifies `tasks/<TASK-ID>/handoffs/<phase>-cycle<N>.json`. Write UTF-8 JSON containing:
```json
{"task_id":"TASK-001","phase":"plan","cycle":1,"summary":"...","changed_files":[],"decisions":[],"tests":[{"command":"...","exit_code":0,"notes":"..."}],"risks":[],"next_steps":[],"verdict":"N/A","gaps":[]}
```
Use actual ID/cycle; `verdict` is only `PASS` or `FAIL` for REVIEW; for other phases `N/A`. In `next_steps` point to the plan file. JSON file must exist even on failure; record facts rather than inventing. All findings must survive fresh context. Do not edit orchestration state or commit yourself; the runner commits each phase.
