# art-ascii

Looping ASCII videos (1080x1920, 30 fps) modeled in 3D with math. `engine/` is
shared; each artwork is a folder in `artworks/` that defines its `ARTWORK` and is
found on its own. The engine never imports from an artwork. `CONTRIBUTING.md`
explains how to add one.

## Tooling

- asdf pins `uv` (`.tool-versions`); uv manages Python and every dependency.
- Always use the latest stable versions. Add packages with `uv add`, never `pip`.
- Checks: `uv run ruff check`, `uv run ruff format --check`, `uv run pyright`,
  `uv run pytest`.

## Way of working

1. A PNG of the still of the scene. Do not animate until the user approves it.
2. A low resolution preview.
3. The final MP4.

After every code change, and before reporting it as done, run the
`code-quality-auditor` subagent and fix what it finds.

## Code quality

Code, names and documentation inside the repo are written in English.

- The code is the documentation: names and structure explain themselves. If
  something needs a comment to be understood, rewrite it first.
- Whatever repeats is data (a table, a list); the logic that walks it is
  written once.
- Each fact lives in one place; whatever depends on it is computed.
- Functions with the same role share the same signature.
- Known conventions over inventions; if something is unconventional, say so and
  propose the alternative.
- Define before use: helpers on top, entry point at the bottom.
- Simple over clever: no nested ifs, no chained expressions that are hard to read.
