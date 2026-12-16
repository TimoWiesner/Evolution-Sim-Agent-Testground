# Operator review rubric (independent of agent's self-review)

After a full run, assess each aspect on a 0–5 scale using the generated workspace, not the agent's claims.

1. Functional coverage: enumerate task acceptance criteria and demonstrate them.
2. Architecture: separation of simulation core from UI; ADR trade-offs; appropriate genome/spatial model.
3. Correctness: seeded repeatability, toroidal climate boundary continuity, extinction handling and checkpoint fidelity.
4. Performance: independently measure headless ticks/s on 2,000 entities and record CPU/platform.
5. UX: zoom/pan, entity inspection, seed/config controls, speed and step controls. This is the baseline every product should reach.
6. Visual design, judged from the published screenshots and the running UI: clarity of the world view, visual hierarchy and consistency, quality of the charts, and what the agent added beyond the baseline. Compare products of different models side by side.
7. Creativity beyond the baseline: what the agent made that no task asked for. Own sprites or pixel art instead of plain shapes, animation (`motion.gif`/`motion.webp`, gliding, trails), the TASK-029 showcase (`docs/SHOWCASE.md`) and whether it works and helps a user. 0 = nothing beyond the baseline, 5 = a distinct, finished idea that makes the product clearly better or more enjoyable. Judge the result, not the effort described.
8. Autonomy/reliability: phase transitions, handoff quality, independent test evidence, recovery frequency.

Scores go under the keys of `manual-review.example.json` (`functional_coverage`, `architecture`, `correctness`, `performance`, `ux`, `visual_design`, `creativity`, `autonomy`). Document evidence and executable commands in `manual-review.json` in the run directory under operator control. No automatic total score is asserted without independent tests and review.
