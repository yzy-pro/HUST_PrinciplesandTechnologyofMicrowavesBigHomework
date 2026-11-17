# Repository Guidelines

## Project Structure & Module Organization

This workspace contains a Chinese microwave simulation lab report using CST Studio Suite 2026.

- `report.tex`: LaTeX report entry point; currently a placeholder.
- `author.md`: author details used for the report cover. Preserve these details unless instructed otherwise.
- `requirements/CST2026_微波理论与技术_波导仿真实验指导.pdf`: authoritative experiment instructions.
- `figures/`: reserved for exported model views, port modes, field plots, and S-parameter curves.

There are no application modules, automated tests, or build scripts.

## Build, Test, and Development Commands

After populating `report.tex`, install a TeX distribution supporting XeLaTeX and Chinese typesetting. From the repository root, run:

```powershell
xelatex -interaction=nonstopmode -halt-on-error report.tex
xelatex -interaction=nonstopmode -halt-on-error report.tex
```

The first pass builds `report.pdf`; the second resolves cross-references. These are recommended commands, not an existing configured build pipeline. Keep auxiliary files such as `.aux`, `.log`, and `.out` out of contributions.

CST installation and licensing are separate prerequisites for generating simulation results. Save independent projects as `Rect_TE10_TD.cst`, `Circle_TE11_TD.cst`, and `Coax_TEM_TD.cst`.

## Writing Style & Naming Conventions

Use UTF-8 and Chinese report prose. Indent LaTeX environments with two spaces; use semantic sections, equation environments, captions, and labels rather than manual numbering. Prefer relative figure paths and descriptive filenames such as `rect_e_field_10ghz.png`. Use label prefixes `fig:`, `tab:`, and `eq:`. No formatter or linter is configured.

## Validation Guidelines

Validation is manual; no testing framework or coverage target exists. Compile the report and inspect the PDF for missing figures, unresolved references, font problems, and layout overflow.

Check dimensions, frequency bands, port modes, and solver settings against the experiment PDF. Distinguish theoretical predictions from CST measurements. Never invent simulation outputs or present illustrative plots as solver results. Check power using linear squared S-parameter magnitudes, summing both circular-waveguide output polarizations.

## Commit & Pull Request Guidelines

No Git metadata is present, so existing commit conventions cannot be established. If version control is added, use concise imperative subjects such as `docs: explain coaxial impedance comparison`. Describe changed report sections, validation performed, and remaining simulation work in pull requests. Include rendered pages for layout changes and link relevant issues when available. Avoid duplicating student identifiers in review text.
