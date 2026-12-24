# Boleiro

A separate app that lives in this repo: plain HTML, CSS and JavaScript, no build step, no dependencies. `README.md` explains the layout and the rules for adding code. Its publishing section does not apply here: this folder goes live at `/boleiro/` with the rest of the site.

Commands, from the repo root:

| Command | Time |
|---|---|
| `node boleiro/tests/harness.js boleiro/index.html boleiro/tests/cases/smoke.js` | 2 s |
| the same with another file from `boleiro/tests/cases/` | 2 to 70 s |
| the same with `long_job-applications-multi-season.js` | over 3 min |

- After a change, run `smoke.js` and the cases for the area you touched. A case fails if the output has `TEST ERROR` or the exit code is not 0.
- Avoid `npm test`. It includes `infrastructure.js`, which used over 4 GB of memory and had not finished after 9 minutes on a machine with 8 GB.
- New state fields need a default in `js/core/migrate.js`, or old saves break.
- Do not open `js/data/world.js`: it is about 450 KB of generated data.
