# ADR 0004 — Build the LPIC-1 practice games on TermForge and React with a shared headless core

- **Status**: proposed
- **Date**: 2026-12-28
- **Deciders**: the maintainer (direction chosen on 2026-12-28); written up by an AI agent
- **Related**: PRD FR20 and FR21 (planned); BASHCRAWL-036, BASHCRAWL-037, BASHCRAWL-038, BASHCRAWL-039; BASHCRAWL-031 / FR15 (bashcrawl as the source of the 3D dungeon crawl); [docs/constitution.md](../constitution.md) §1–§2

## Context

Bashcrawl is to gain games that prepare students for the LPIC-1 certification (v5.0, exams 101-500 and 102-500). At a minimum there is a fast-paced, visually exciting grep and regex game for the terminal UI, and the question was raised whether the current framework should be rebuilt on a more popular JavaScript/TypeScript game framework, and whether advanced bashcrawl engines should be hosted in [bamr87/godotgo](https://github.com/bamr87/godotgo), which holds the 3D Shellkeep dungeon. The maintainer then added a second request: a whole LPIC-1 campaign, as a separate interactive quest in which the scrolls and contents of each room are the study material, puzzles, labs and exercises. The section "Separate interactive LPIC-1 campaign" below records how that fits.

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
6. **The LPIC-1 certification campaign is a separate filesystem quest (BASHCRAWL-039, FR21).** It lives in its own world root, `campaigns/lpic1/`, beside `entrance/` and `courses/`, and is described in the next section.

The flagship game is **Sigil Storm** (BASHCRAWL-037), a grep and regex game for LPIC-1 103.7 with 103.2 and 103.8: log lines fall like invaders, each wave sets an exam-style task, the player types a real `grep` command with live match highlighting and a BRE/ERE badge, and misses show the extra and missed lines with a one-line explanation. Later games in the suite (pipes and filters, permissions, processes, mounting and archives, networking) reuse the same core and schema.

## Separate interactive LPIC-1 campaign

The campaign is the study path; the arcade games are the speed drills. A student reads a room's `scroll`, works its puzzles, labs and exercises with real commands on real files, and then drills the same objective for speed in the matching arcade game.

### Where it lives

The campaign is a second world root at the top level, `campaigns/lpic1/`, a sibling of `entrance/` (the classic dungeon) and `courses/` (the Markdown learning platform). No `campaigns/` or `quests/` directory exists today. `campaigns/` is preferred to `quests/` because "quest" already names the story quests in `src/help/data/quests.yaml`. Later certifications could sit beside it as `campaigns/<id>/`.

```text
campaigns/lpic1/
  scroll                      campaign gate: how to play, the exam map, how to reset
  campaign.yaml               campaign registry: wings, rooms, LPIC-1 objective tags, challenge and arcade links
  lib/check.sh                shared bash 3.2 helpers for lab and puzzle checks
  .progress/                  untracked completion flags written by checks (gitignored)
  wing-1-gnu-unix/
    scroll
    103.1-command-line/       scroll, artifacts, lab, puzzle, exercise
    103.2-text-streams/
    103.4-pipes-redirects/
    103.7-grep-regex/         links Sigil Storm
    103.8-file-editing/
    103.3-file-management/
    104.5-permissions/
    104.6-links/
    104.7-find-files/
    103.5-processes/
    103.6-priorities/
  wing-2-systems-admin/
    scroll
    101-architecture-boot/    101.1, 101.2, 101.3
    102-installation-packages/ 102.1 to 102.6
    104-filesystems-storage/  104.1, 104.2, 104.3, 104.4
    105-shells-scripting/     105.1, 105.2
    106-desktops/             106.1, 106.2, 106.3
    107-administrative-tasks/ 107.1, 107.2, 107.3
    108-essential-services/   108.1, 108.2, 108.3, 108.4
    109-networking/           109.1 to 109.4
    110-security/             110.1, 110.2, 110.3
  .trial/                     hidden final certification boss trial, revealed when both wings are complete
```

Wing 1 groups the GNU and Unix command topics of exam 101-500 (topic 103, plus the file, permission and find objectives of topic 104), one room per objective. Wing 2 groups the remaining 101-500 topics (101, 102 and the storage objectives of 104) and all of exam 102-500, one hall per topic with a study scroll and lab area per objective. The exact room list is settled in the implementation issues.

Each room follows the classic conventions: a depth-graded `scroll` holding concise, original study notes for its objective; real artifacts to work on (logs, configuration files, CSV and text data, permission trees, archives); and executable bash scripts for the hands-on parts, such as `lab` (guided practice), `puzzle` (a problem to solve with commands) and `exercise` (a self-check that reports pass or fail and records a completion flag). Hidden rooms keep the dotted-directory convention.

The campaign registry `campaigns/lpic1/campaign.yaml` is kept separate from `src/help/data/rooms.yaml`, whose entries and validators describe the classic dungeon, so adding the campaign changes no classic registry. Whether the campaign registry later moves under `src/help/data/` is left to the implementation.

### How it stays separate from the classic dungeon

- Nothing is added under `entrance/`, and no classic room, scroll, encounter, `rooms.yaml` entry or walkthrough step changes.
- `web/data/world.json` is built only from `entrance/` and `rooms.yaml`, and the golden transcripts replay the classic world, so both stay byte-identical. The campaign is exported as its own projection (for example `web/data/campaigns/lpic1.json`), committed and checked for staleness like the other projections.
- Saves stay additive. The story save `bashcrawl-web-state-v1` is untouched; campaign progress uses a new key (for example `bashcrawl-web-campaign-lpic1-v1`), listed in `docs/ARCHITECTURE.md`.
- In the terminal, campaign progress is untracked flag files under `campaigns/lpic1/.progress/`, never the classic `$I`/`$HP` state.

### Reset and quest selection

- `lib/reset.sh` gains a campaign scope (for example `bash lib/reset.sh --campaign lpic1`) that restores only `campaigns/lpic1/`: it removes `.progress/`, work copies and player-created files, re-hides `.trial/`, and restores tracked campaign files a lab changed. The default reset keeps its current behaviour for `entrance/`.
- Labs never edit tracked files in place. A lab works on copies in an untracked work area, or asks the player to copy the artifact first, and uses `sed -i.bak` with cleanup where in-place editing is the lesson, so the campaign stays bash 3.2 and macOS safe.
- `setup.sh` makes campaign executables runnable, either by extending its search beyond `entrance/` or through a campaign setup step.
- In TermForge (`make tty-demo`, telnet) and the web trainer, a quest switcher lets the player choose the classic dungeon or the LPIC-1 campaign. Switching worlds never rewrites the other world's save.
- The playtest harness (`make agent-sandbox`, the MCP server) starts in `entrance/` today; a start-directory option lets an agent play the campaign in a sandbox.

### Bash 3.2 native, no Node

The campaign is played with real `cd`, `ls`, `cat scroll`, `grep`, `sed`, `chmod`, `tar` and `find` in a real shell. Its scripts follow the game-executable rules: `#!/usr/bin/env bash`, no strict mode, plain-text output, no mutation of tracked files, and bash 3.2 compatibility. Playing it needs no Node, Python or network, like the classic dungeon (NFR4). TermForge and the web trainer are optional ways to play the same content.

### Links to the arcade games, the challenge schema and Shellkeep

- Each room's registry entry lists its LPIC-1 objective ids and the `bashcrawl-challenges/1` challenge ids (BASHCRAWL-038) that drill it. The room scroll and the exercise's completion message point to the matching arcade game, for example Sigil Storm (BASHCRAWL-037) for 103.7, Pipeworks Rush for 103.2 and 103.4, Permission Vault for 104.5 to 104.7, and Process Panic for 103.5 and 103.6.
- The arcade games can link back to the campaign room that teaches the objective.
- Room artifacts and challenge fixtures can share source files where that helps, so a log studied in the 103.7 room is the same log that falls in Sigil Storm.
- Optionally, the campaign export can feed Shellkeep 3D quests in godotgo as versioned data, under the same GPL-3.0 data boundary as decision 3.

### Campaign consequences

- A second world root means the exporter, the TermForge hosts, the web trainer, `setup.sh`, `lib/reset.sh` and the playtest harness each learn about selectable worlds. Each change is additive and leaves the classic defaults alone.
- Campaign content is large (every LPIC-1 objective), so it is built wing by wing, with automated bash 3.2 checks that replay each lab's reference solution.
- Labs that teach privileged operations (mounting, user management, package installation, services) work on fixture copies inside the room and never touch the host system.
- No constitution amendment is planned: the campaign is the same filesystem dungeon played through the same two doors, the real terminal and the browser trainer. If it is later presented as a new door, decision 5 applies and an amendment comes with it.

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
