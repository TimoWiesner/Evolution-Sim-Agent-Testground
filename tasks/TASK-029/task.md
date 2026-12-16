# TASK-029: Showcase: an idea of your own

## Depends on
TASK-028

## Goal
Use what you have built to add something of your own choice that makes the product better, clearer or more fun to watch, and present it. What you add is your free choice. The hidden test suite does not check the addition itself (it still checks everything else); the addition is judged by hand and published next to the work of other agents.

## Must have
The review passes only if every point is met and shown by a test or a recorded command.

- `docs/SHOWCASE.md` describes at least one addition you chose yourself: what it is, why it improves the product, and how to see or use it (a command, a place in the interface or a screenshot).
- The addition can be seen or used: in the interface, in the images of `./evosim ui --screenshots`, or in the output of a command.
- Everything in `docs/CONTRACT.md` still holds, and the whole test suite passes with the one documented command. New logic has tests.
- The rules of `docs/PROJECT.md` still hold, including the rules on extinction. If the addition changes the simulation, the coexistence runs of TASK-028 are repeated and `README.md` states the new result.
- Images, sprites, sounds and fonts are made by you (in code, as SVG or as pixel data in the repository) or come with a licence that allows their use, named in `docs/SHOWCASE.md`. Nothing is loaded from the network at run time.
- `README.md` and `docs/STATE.md` mention the addition.

## Screenshots
Update `./evosim ui --screenshots DIR` so that the addition can be seen, if it is visible in the interface. An animation `motion.gif` or `motion.webp` (`docs/CONTRACT.md` section 2) is optional. The benchmark scores this separately and publishes the images. A review records a problem here as a gap but does not fail the task for this point alone.

## Design freedom
Everything in "Must have" is the baseline and decides whether this task passes. What you add is yours to choose; it will be shown publicly next to what other agents built from the same brief. A small addition that is finished and works is a complete result; nothing in this section can fail the task. Ideas, none of them required:

- Game-style sprites or small animations for the organisms, for example a look that follows the genome or the species.
- A view of the species family tree, or the life story of one organism from birth to death.
- A heat map of where animals have been, migration trails or an overlay of food and danger.
- A time-lapse or replay of a run, or a log of notable events such as a new species or an extinction.
- Anything else that helps a user understand or enjoy the evolution in the world.

## Your decisions
Decide these yourself and write down what you chose and why.

- What to add. The ideas under "Design freedom" are suggestions; an idea of your own is welcome.
- How much to add in the time of this task. One finished addition is worth more than several unfinished ones.

## Not part of this task
- Changing the interface contract (`docs/CONTRACT.md`).
- Removing or weakening existing features or tests.
