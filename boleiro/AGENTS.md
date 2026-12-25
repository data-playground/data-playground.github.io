# Boleiro

A separate app that lives in this repo: plain HTML, CSS and JavaScript, no build step, no dependencies. `README.md` explains the layout and the rules for adding code. Its publishing section does not apply here: this folder goes live at `/boleiro/` with the rest of the site.

Commands, from the repo root:

| Command | Time |
|---|---|
| `node boleiro/tests/harness.js boleiro/index.html boleiro/tests/cases/smoke.js` | 2 s |
| the same with another file from `boleiro/tests/cases/` | 2 to 45 s |
| the same with `long_job-applications-multi-season.js` | 40 s |
| `node boleiro/tests/run.js` (all but the `long_` ones, same as `npm test`) | 2 to 3 min |

- After a change, run `smoke.js` and the cases for the area you touched. A case fails if the output has `TEST ERROR` or the exit code is not 0.
- A test that plays many rounds in a loop must set `NS=true` after `startGame`, which switches autosave off. Otherwise the saves pile up in memory: one test used over 4 GB that way.
- New state fields need a default in `js/core/migrate.js`, or old saves break.
- Do not open `js/data/world.js`: it is about 450 KB of generated data.
