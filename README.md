# Revisiting TravelPlanner in 2026 — paper workspace

LaTeX sources for a short paper that re-evaluates recent LLMs on the TravelPlanner benchmark (sole-planning mode, Direct strategy, validation set). **Status: draft.**

## Structure

| Path | Content |
|---|---|
| `main.tex` | Entry point (`llncs` class, anonymous submission) |
| `sections/` | Abstract, Introduction, Related Work, Experiments, Conclusion |
| `tables/` | Tables (to be generated from `results/` once results are available) |
| `refs.bib` | Bibliography (entries copied from official sources) |
| `results/` | Experiment outputs handed over by the experiment side |
| `.claude/skills/academic-humanizer/` | Editing skill (MIT, from `AIScientists-Dev/academic-humanizer`) |

## Build

`llncs.cls` and `splncs04.bst` are not included. Open the Overleaf template
"Springer Nature Lecture Notes in Computer Science" and upload these sources, or copy the two files from the template next to `main.tex`, then run `latexmk -pdf main.tex`.

Placeholders: `\needresult` (red) marks numbers that must come from `results/`; `\mention{...}` (blue) marks sentences that still need verification; `\TBD{...}` marks unwritten parts.

## Workflow

Work on a personal branch and open a pull request into `main`; do not commit directly to `main`.
