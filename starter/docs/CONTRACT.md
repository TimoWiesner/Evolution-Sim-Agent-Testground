# Interface contract (version 1)

This file is owned by the benchmark and must not be modified. It fixes the **outside** of the product so that it can be run, tested and packaged without knowing how it was built. Language, architecture, algorithms, the full configuration format, metrics and the UI remain your decisions.

The benchmark evaluates the product only through the three entry points below. The evaluation runs outside your workspace and you will not see its results, so verify conformance yourself.

## 1. Entry points

Three executable files at the workspace root. All are non-interactive, work from any current directory, and signal failure with a non-zero exit status.

| File | Purpose |
|---|---|
| `./setup.sh` | Installs and builds everything the product needs. Must succeed as root in a fresh benchmark container (Ubuntu 24.04 x86-64 with Python 3, Rust, Node and build tools) given only the workspace and internet access. The harness provides that container when it evaluates; agents cannot start containers inside the sandbox and check this with a clean checkout instead. Idempotent. |
| `./evosim` | Launcher for the commands in section 2. Must work after `./setup.sh` has run once. |
| `./build.sh` | Produces the distributable in `dist/` (section 6). May assume `./setup.sh` has run. |

`./setup.sh` and `./build.sh` may use the network. `./evosim` and `dist/evosim` must work without network access.

The benchmark container also provides a headless browser for browser-based UIs: the command `chromium` (Chromium 131, already set up to run as root in the container). For example, `chromium --headless --window-size=1280,720 --screenshot=out.png URL` renders a page to an image, and `chromium --headless --remote-debugging-port=9222 URL` allows it to be driven by a script. The environment variables `CHROME_BIN` and `PUPPETEER_EXECUTABLE_PATH` point to it. A virtual display is available through `xvfb-run` for desktop UIs.

Tasks introduce these step by step; a command only has to work once the task that owns it is done.

## 2. Commands

### `evosim version`

Prints one JSON object to stdout: `{"name": "...", "version": "...", "contract": 1}`.

### `evosim run`

```
evosim run --config FILE --ticks N --out FILE [--seed N] [--sample-every K] [--save FILE] [--snapshot FILE]
evosim run --load FILE   --ticks N --out FILE            [--sample-every K] [--save FILE] [--snapshot FILE]
```

- Runs headless; no display may be required.
- `--config FILE`: configuration file (section 3).
- `--seed N`: overrides the seed in the configuration.
- `--ticks N`: number of ticks to simulate in this invocation, `N >= 0`. The simulation always advances exactly `N` ticks, even if every organism is extinct.
- `--out FILE`: where to write the result JSON (section 4). Parent directories exist.
- `--sample-every K`: spacing of the time series in ticks. Default: 1/100 of `N`, at least 1.
- `--save FILE`: write a checkpoint of the complete simulation state after the last tick.
- `--load FILE`: start from a checkpoint instead of a configuration; `--ticks` then counts additional ticks.
- `--snapshot FILE`: also write the snapshot JSON (section 4.1) of all living organisms at `tick_end`. Writing it must not change the simulation: `state_hash` and the result are the same with and without it.

### `evosim batch`

```
evosim batch --config FILE --seeds 1,2,3 --ticks N --out-dir DIR
```

Runs the configuration once per seed and writes, creating `DIR` and its parent directories if they do not exist, `DIR/seed-<seed>.json` for each (same schema as `run`) plus `DIR/summary.json` (your own format). Further sweep options are your design.

### `evosim ui`

```
evosim ui [--config FILE]
evosim ui --smoke-test [--config FILE]
evosim ui --screenshots DIR [--config FILE]
```

Starts the user interface. With `--smoke-test` it must, without user input: start the real UI (on the display given by `DISPLAY`, or its local server for a browser UI), create a world, advance at least 10 ticks, render at least one frame, shut down, and exit 0 within 60 seconds.

With `--screenshots DIR` it must, without user input: start the real UI in the same way, create a world, advance at least 100 ticks, write images of the interface into the existing directory `DIR`, shut down, and exit 0 within 120 seconds.

- `DIR/main.png` is required: the complete main view as a user sees it, with the world visible, as a PNG of at least 1280×720 pixels.
- Up to five further PNG files showing other views or states (for example charts or the inspector) are optional; their names are your choice.
- Optional: one short animation of the running world view, `DIR/motion.gif` or `DIR/motion.webp` (animated), at most 10 seconds and 8 MiB. It is made from frames of the real interface while the simulation runs, so that movement can be seen.
- The images must come from the real interface, not from a separate drawing routine.
- Only `./evosim` has to support this option, `dist/evosim` does not. A browser UI can use the container's `chromium` (section 1); anything else it needs is installed by `./setup.sh`.

The benchmark publishes these images next to those of other agents.

## 3. Configuration

`--config` must accept JSON. Other formats are optional. The following keys are fixed; a file containing only these keys is a valid configuration, so every other parameter needs a default.

```json
{
  "seed": 42,
  "world": { "width": 64, "height": 48 },
  "initial": { "plants": 400, "herbivores": 120, "carnivores": 20 }
}
```

- `seed`: integer.
- `world.width`, `world.height`: grid size in cells, integers `>= 1`.
- `initial.*`: number of individuals at tick 0, integers `>= 0`. Zero is valid for any of them.
- Upper limits are your choice, if they are documented and allow at least 1,000 cells per side and 100,000 individuals per kind. A value above your limit is rejected like any invalid value (section 5.4).

The initial individuals are placed at tick 0 by the seeded random number generator and spread over the whole world. Rules may prefer cells where a kind can live (for example no plants on polar ice), but placement must not follow the order of IDs, fill rows or blocks one after the other, or start every individual in one region.

## 4. Result JSON

`run` writes one JSON object. These keys are fixed; you may add more.

```json
{
  "contract": 1,
  "seed": 42,
  "tick_start": 0,
  "tick_end": 1000,
  "world": { "width": 64, "height": 48 },
  "final": {
    "plants": 512, "herbivores": 97, "carnivores": 14,
    "species": { "plants": 3, "herbivores": 2, "carnivores": 1 }
  },
  "totals": {
    "births": { "plants": 9120, "herbivores": 730, "carnivores": 85 },
    "deaths": { "plants": 9008, "herbivores": 753, "carnivores": 91 }
  },
  "series": [
    { "tick": 0, "plants": 400, "herbivores": 120, "carnivores": 20 }
  ],
  "state_hash": "9f2c...",
  "elapsed_seconds": 4.2,
  "ticks_per_second": 238.1
}
```

- `tick_start`, `tick_end`: absolute ticks; `tick_end = tick_start + N`. A run from a configuration starts at 0.
- `final`: living individuals and living species per kind at `tick_end`.
- `totals`: cumulative since tick 0, including ticks before a loaded checkpoint. For each kind, `initial + births - deaths = final`.
- `series`: living individuals per kind at `tick_start`, then every `K` ticks, and at `tick_end`; ticks ascending without duplicates.
- `state_hash`: lowercase hex digest of the complete simulation state at `tick_end` (all organisms with genomes, world, climate, clock, random generator state). Equal states give equal hashes; different states give different hashes.
- `elapsed_seconds`, `ticks_per_second`: wall-clock measurements of the simulation loop, excluding start-up.

### 4.1 Snapshot JSON

`run --snapshot FILE` writes one JSON object. These keys are fixed; you may add more, also per organism (for example species or energy).

```json
{
  "contract": 1,
  "tick": 1000,
  "world": { "width": 64, "height": 48 },
  "organisms": [
    { "id": 17, "kind": "plant", "x": 3, "y": 40 },
    { "id": 503, "kind": "herbivore", "x": 12, "y": 7, "max_step": 2 }
  ]
}
```

- `tick`: equals `tick_end` of the same run.
- `organisms`: every living organism, sorted by `id`. `id` is the organism's unique ID: either all IDs are integers (sorted numerically) or all are strings (sorted by Unicode code point, as plain string comparison does). An organism keeps its ID for its whole life, so runs with the same configuration and seed give it the same ID whatever their length, also when a run is continued with `--load`. `kind` is `plant`, `herbivore` or `carnivore`. `x` in `0 .. width-1` and `y` in `0 .. height-1` are its cell.
- `max_step` (herbivores and carnivores only): the most cells this animal can move in one tick under its speed trait, measured with the distance of your grid. Between two consecutive ticks an animal changes its position by at most `max_step` in each axis, across the world's edges where that is shorter.

## 5. Required behaviour

1. **Determinism.** On the same machine and build, the same configuration, seed and ticks give identical `final`, `totals`, `series` and `state_hash`. Different seeds give different `state_hash` values.
2. **Checkpoints.** Running `A` ticks with `--save`, then `--load` and `B` more ticks, gives the same `final`, `totals` and `state_hash` as one uninterrupted run of `A + B` ticks.
3. **No replenishment.** A kind whose count reaches zero stays at zero. With `initial.plants = 0`, herbivores and then carnivores die out.
4. **Errors.** Invalid arguments, an unreadable or invalid configuration (wrong type, missing fixed key, value out of range) or an invalid checkpoint (missing, empty, truncated, of another format version, failing its own integrity check or not decodable) give exit status 2, a message on stderr and no result file. A checkpoint edited by hand so that it still passes these checks need not be detected. Success is exit status 0; extinction is not an error.
5. **Animals move.** Herbivores and carnivores move from cell to cell during the whole run, also when nothing of interest is in sight (they search or wander). Standing still is a choice an animal may make for a while, not the rule.
6. **Clean output.** Nothing but the documented JSON is printed to stdout by `version`; logs go to stderr.

## 6. Distributable

`./build.sh` creates `dist/evosim`, an executable that accepts the same commands as `./evosim`. It may sit next to supporting files inside `dist/`. The `dist/` folder must be self-contained: copied to a plain Ubuntu 24.04 x86-64 system with no language runtimes or project dependencies installed, `dist/evosim version` and `dist/evosim run` must work. Do not commit `dist/`.

## 7. Demo scenario

`scenarios/demo.json` is a configuration (section 3) that `run`, `batch` and `ui --config` accept; the demo command in `README.md` uses it. It is required once the task that owns it is done.

The benchmark runs it for 10,000 ticks with several seeds (`--seed`) and records how long plants, herbivores and carnivores coexist in it. It does the same with the example configuration of section 3 (64×48 cells, 400 plants, 120 herbivores, 20 carnivores, only the fixed keys), so your default parameters are measured too; you can run exactly this configuration yourself. Up to four of these runs go at the same time; each `run` of 10,000 ticks must finish within 300 seconds for the example configuration and within 900 seconds for the demo scenario. A run over the limit is reported as too slow and is left out of the coexistence figures, so keep the demo world at a size your product simulates in time. Collapse is allowed and is not an error (section 5.4, no forced anti-extinction); a food chain that lasts longer compares better. Coexistence counts only if the animals move (section 5.5): a world whose herbivores and carnivores stand still scores 0, however long it lasts.
