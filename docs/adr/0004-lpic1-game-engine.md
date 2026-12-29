# ADR 0004 — Build the LPIC-1 practice games on TermForge and React with a shared headless core

- **Status**: proposed
- **Date**: 2026-12-28
- **Deciders**: the maintainer (direction chosen on 2026-12-28); written up by an AI agent
- **Related**: PRD FR20 (planned); BASHCRAWL-036, BASHCRAWL-037, BASHCRAWL-038; BASHCRAWL-031 / FR15 (bashcrawl as the source of the 3D dungeon crawl); [docs/constitution.md](../constitution.md) §1–§2

## Context

Bashcrawl is to gain games that prepare students for the LPIC-1 certification (v5.0, exams 101-500 and 102-500). At a minimum there is a fast-paced, visually exciting grep and regex game for the terminal UI, and the question was raised whether the current framework should be rebuilt on a more popular JavaScript/TypeScript game framework, and whether advanced bashcrawl engines should be hosted in [bamr87/godotgo](https://github.com/bamr87/godotgo), which holds the 3D Shellkeep dungeon.

What the repository already has:

- **TermForge** (`termforge/`) is a zero-dependency terminal framework: a full-screen ANSI compositor (`termforge/node/tui.js`), a 24-bit half-block pixel framebuffer (`termforge/node/pixels.js`) and a hidden real-time shooter, DAEMON STORM (`termforge/node/gem.js`), with waves, shields, particles and screen shake.
- **The web trainer** (`web/src/`) is React 19 + Vite + TypeScript, with an effects layer (`web/src/fx/`, BASHCRAWL-025) and chiptune sound (`web/src/audio/`). The Practice Arcade (BASHCRAWL-012) already has a turn-based grep/find Hunt.
- **The blocker is correctness, not graphics.** `grep` in `termforge/core/packs/posix.js` compiles patterns with JavaScript `RegExp`, which is not POSIX BRE/ERE. Checked against GNU grep, `grep 'ca\+t'` finds nothing, `grep 'ca+t'` wrongly matches in BRE, and `-F`, `-o` and `-A1` are ignored. An LPIC-1 regex game graded by this `grep` would teach the wrong rules, which mission 2 forbids ("a wrong command in a scroll is a defect").

Constraints: the engine stays classic (constitution §2); a mini-game is a seed world, goal predicate and scoring over a scoped bare `Runtime`, and command behaviour is never reimplemented outside `termforge/core/` and `runtime.js`; the classic dungeon needs only bash 3.2 (NFR4); production is static hosting with a `script-src 'self'` Content-Security-Policy, so any engine must be bundled from the same origin; dependencies are always-latest with no lockfile; the first-load bundle is already flagged as large (issue #163). Across repositories, the December roadmap (BASHCRAWL-031 / FR15) made bashcrawl the **source**, godotgo's `games/shellkeep` the 3D **engine** and rewind-arcade the **distribution**. Bashcrawl is GPL-3.0-only; godotgo is MIT.

## Decision

1. **Extend TermForge and React with one shared headless game core; adopt no external game framework.** The LPIC-1 games are built in bashcrawl on a pure, deterministic, headless core in TermForge (state, fixed-tick update, seeded waves, scoring), written as a classic/dual-mode script like the rest of `termforge/core/`. Two renderers draw the same state: a terminal TUI renderer in the TermForge node host (`tui.js`, `pixels.js`, with 16-colour, ASCII and reduced-motion fallbacks) and a React renderer in the web trainer's Practice Arcade (reusing `web/src/fx/` and the chiptune sounds, lazy-loaded). Answers are judged by the TermForge shell and matcher, never by a second command implementation.
2. **POSIX BRE/ERE conformance comes first (BASHCRAWL-036).** Before any LPIC-1 game grades answers, `grep` in `termforge/core/` matches POSIX basic and extended regular expressions as GNU grep does, including `-E`, `-F`, `-o`, `-w`, `-r`/`-l` and `-A`/`-B`/`-C`, proven by a conformance suite replayed against real GNU grep. The resulting golden-transcript changes are deliberate behaviour changes and are reviewed as such.
3. **The LPIC-1 games and the JS/TS game core stay in bashcrawl; godotgo consumes data (BASHCRAWL-038).** A versioned challenge schema, `bashcrawl-challenges/1`, is authored in bashcrawl's content registries (`src/help/data/`) and exported as JSON by the existing exporter, held by a contract test like the other projections. The terminal and web games load it, and godotgo's Shellkeep can import it at build time for 3D LPIC-1 chambers. No JS/TS engine code moves into godotgo. Packs derived from bashcrawl are GPL-3.0, so a Shellkeep build that bundles them is assembled at build time and published with its licence and source link, as FR15 already records.
4. **The classic dungeon stays dependency-free.** The Node TUI game is an optional surface reached through `make` or `bin/bashcrawl`; playing `entrance/` still needs only bash 3.2 (NFR4).
5. **No constitution amendment is needed to start**, as long as the games live inside the existing Practice Arcade door and the TermForge terminal host. Presenting them as a new door, or shipping the 3D game as a third way to play, comes with an amendment when it is built, as FR15 already notes.

The flagship game is **Sigil Storm** (BASHCRAWL-037), a grep and regex game for LPIC-1 103.7 with 103.2 and 103.8: log lines fall like invaders, each wave sets an exam-style task, the player types a real `grep` command with live match highlighting and a BRE/ERE badge, and misses show the extra and missed lines with a one-line explanation. Later games in the suite (pipes and filters, permissions, processes, mounting and archives, networking) reuse the same core and schema.

## Consequences

**Positive**

- No new runtime dependencies, no bundle growth from an engine, and nothing loaded from a CDN, so static hosting and the CSP are unchanged.
- One rules implementation for the terminal and the browser, so the two cannot drift, and the core is testable headlessly with `node --test`.
- Fixing `grep` also fixes a latent teaching defect in the browser trainer, which today applies JavaScript rather than BRE rules.
- One challenge pack feeds the terminal, the web arcade and Shellkeep, keeping bashcrawl the source of the curriculum.
- The GPL-3.0/MIT boundary is crossed only by versioned data, not by code.

**Negative**

- The game loop and rendering helpers are written and maintained in-repo (`gem.js` is a working template), and two renderers must be kept visually consistent, which snapshot tests can check.
- Changing `grep` to POSIX semantics changes emulator behaviour and some golden transcripts, which need review.
- A second schema (`bashcrawl-challenges/1`) must stay compatible with Shellkeep's importer once godotgo builds one.

## Alternatives considered

- **A browser game framework (Phaser 4, KAPLAY, PixiJS, Excalibur.js)** — none renders in a terminal, so the TUI would still need TermForge and there would be two engines; canvas text is weaker than DOM text for typing, selection and accessibility; the bundle grows; and a new always-latest dependency is added. Worth reconsidering only for a future sprite-heavy action game.
- **A terminal UI framework (Ink, OpenTUI, blessed, neo-blessed)** — blessed and neo-blessed are unmaintained or stale; OpenTUI needs Bun or Node ≥ 26.4 plus native binaries while CI runs Node 24; Ink adds React to the terminal path and targets Node ≥ 22 while TermForge hosts support Node ≥ 20.16; none renders in the browser.
- **Hosting the advanced JS/TS engines in godotgo** — godotgo's mission is Godot game-making and its gate `tools/verify.sh` discovers projects by `project.godot`, so a JS engine would sit outside it and need a godotgo amendment; it would also put GPL-3.0 code in an MIT repository and blur the recorded source/engine split. Sharing versioned data gets the alignment without moving code.
- **Keeping JavaScript regex semantics in the emulator and grading with a separate matcher** — two regex behaviours in one product would confuse learners and break the rule that command behaviour lives only in `termforge/core/`.

## Supersedes / Superseded by

- Supersedes: none
- Superseded by: none
