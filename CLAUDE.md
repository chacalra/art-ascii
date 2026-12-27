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

The code will be read and changed by someone who arrives without context. When in doubt,
whatever that person understands faster wins. Everything inside the repo is in English.

### Names

- Use the word someone in the trade would use, not a poetic, abstract or literally
  translated one.
- One thing has one name in code, folders, commands and documentation. One word does not
  name two different things.
- The name of a function says what it does or what it returns, and cannot be mistaken for
  the name of a value.

### Code

- Names and structure explain themselves: before commenting, try to rewrite.
- Comment the why, a unit, a constraint or the name of a known technique. Never repeat
  what the line says.
- Whatever repeats is data, and the logic that walks it is written once.
- Each fact lives in one place; whatever depends on it is computed.
- Functions with the same role share the same signature.
- Known conventions over inventions; if something is unconventional, say so and propose
  the alternative.
- Helpers on top, entry point at the bottom. Each constant next to the function that uses
  it; only shared ones at the top.
- Simple over clever: no nested ifs, no lines with several hard operations, no checks for
  impossible cases.

### Structure

- An idea is understood by reading a single file. If it takes several, join them; if a file
  mixes subjects, split it.
- Do not create files, classes or layers "just in case": only once they are needed.
- The size of the structure matches the size of the project.
- There is a short and complete example to start reading from.

### Texts (README, documentation, commits)

- Say what it is, how to use it and what its limitations are. No slogans, catchphrases or
  sales adjectives.
- Every command and example is tested before it is written.
- Do not document out of habit: if it adds nothing to the name, delete it.
- Each commit says in plain language what changed and, if it is not obvious, why.
