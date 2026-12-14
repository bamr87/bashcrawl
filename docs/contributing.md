# Contributing

> How to report issues, set up a development checkout, add rooms, encounters and scrolls, follow the code standards, and open a pull request.

## Reporting Issues

Open an issue at [github.com/bamr87/bashcrawl/issues](https://github.com/bamr87/bashcrawl/issues) with steps to reproduce.

## Development Setup

```bash
git clone https://github.com/bamr87/bashcrawl.git
cd bashcrawl
bash setup.sh
python3 -m pip install -e ".[dev]"
```

Canonical local workflow:

```bash
bash scripts/lint.sh all
bash scripts/run_tests.sh default
```

Playtest harness (MCP server for AI agents, plus scoring):

```bash
PYTHONPATH=src python3 -m playtest.mcp_server
PYTHONPATH=src python3 -m playtest.scorer
```

Web app workflow:

```bash
make web-install   # once: npm install (node 22.22+; ranges are "*", no lockfile is committed)
make web-build     # regenerate web/data/*.json, the motion bundles and the vendored core
make web-dev       # Vite dev server with hot reload
make web-test      # validators + eslint + vitest + vite build (what CI and Pages run)
```

The web app is React + TypeScript in `web/src/` over the classic-script engine in `web/assets/js/`; `web/data/` and `web/assets/js/vendor/` are generated from `entrance/`, `src/help/data/*.yaml`, `motion/` and `termforge/core/` — do not hand-edit them. Design values go in `web/src/styles/tokens.css` only; a new reaction to a game event goes in `web/src/fx/effects.ts`.

## Adding Game Content

### New Room

1. Create directory: `mkdir -p entrance/path/to/.newroom` (dot-prefixed if it is unlocked by an encounter)
2. Add `scroll` file matching the [format standard](advanced.md#scroll-format-standards)
3. Add encounters (treasure, potion, etc.) with `chmod +x`, and add each new encounter basename to `ENCOUNTERS` in `setup.sh` — otherwise `./setup.sh` will not make it executable on a fresh clone
4. Wire unlock in a prerequisite treasure: `mv ../../.newroom ../../newroom 2>/dev/null`
5. Register the room, its encounters and any new items in `src/help/data/rooms.yaml`, `encounters.yaml` and `items.yaml`, and add the room to `test/datasets/walkthrough.json`
6. Add reset logic in `lib/reset.sh` if the room can be unlocked
7. Regenerate and check: `make generate-contract-docs && make validate-contracts && make web-test`

The field-by-field guide is `.github/instructions/rooms.instructions.md`.

### New Encounter

Follow the [executable template](advanced.md#executable-encounter-template):
- `#!/usr/bin/env bash` shebang
- 14-line "wandered out of bounds" boilerplate
- Story via `cat << EOF` heredocs (plain text, no ANSI)
- Game state via `export` instructions, `grep` checks, file flags
- **Never** use `rm`, `mv`, or `perl -i` on tracked game files
- Add the basename to `ENCOUNTERS` in `setup.sh` if it is new

### Scroll Content

See `.github/instructions/scrolls.instructions.md` for the full standard. Key rules:
- 80-character width, readable with `cat`
- Level 1 (entrance): Pure ASCII with `===` dividers
- Level 2 (intermediate): Unicode box-drawing, emoji, `####` headers
- Level 3 (advanced): Full formatting
- Every room on the main path needs a scroll with 50+ lines

## Code Standards

### Shell Scripts

- Shebang: `#!/usr/bin/env bash`
- Infrastructure scripts: `set -euo pipefail`, source `lib/colors.sh`
- Game executables: No strict mode, plain text output
- macOS compatibility: `sed -i.bak` not `sed -i`, detect `ls` color flags
- Source colors from `lib/colors.sh` instead of defining inline

### Linting

```bash
make lint-shell   # ShellCheck: every *.sh, bin/*, and every bash executable under entrance/ (severity=error)
make lint         # ShellCheck + yamllint + markdownlint + ruff (scripts/lint.sh all)
```

CI runs `make lint`, `make lint-js` and `npm run lint`, then `make validate-contracts`, `make test`, `make test-js` and `make web-test`, on every PR.

## Runtime Boundary Checklist

When implementing a feature, confirm these before opening a PR:

1. **Owner surface chosen first** (bash game content under `entrance/`, static web trainer in `web/`, playtest harness in `src/playtest/`, or the terminal framework in `termforge/` — framework changes go in `termforge/core/`, never in the vendored `web/assets/js/vendor/termforge/` mirror).
2. **Boundary tests updated** at the layer where behavior changed (unit/integration for Python, `make test-js` suites for the framework; a golden-fixture diff is a claimed behavior change).
3. **Contract data checked** by running:
   - `python3 scripts/validate_content_contracts.py`
   - `python3 scripts/validate_walkthrough_fs.py`
4. **Data contracts kept in sync** (`src/help/data/*.yaml`, `test/datasets/walkthrough.json`), and the web bundle rebuilt (`make web-build`) when game content or `termforge/core/` changes — the rebuild also refreshes the vendored framework mirror, which `make web-test` verifies byte-for-byte.

## Pull Request Process

1. Fork the repo and create a feature branch
2. Run `bash lib/reset.sh` and play through your changes
3. Run `make lint` and `make validate-contracts test` (and `make web-test` if content or `web/` changed)
4. Submit PR against `main` with a description of changes
5. CI must pass before merge
