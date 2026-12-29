<!-- kit: sdlc v0.1.0 · ADR index (UPS-WORK-04, decision D2: law-ai format) -->
# Architecture Decision Records

> The index and format of bashcrawl's Architecture Decision Records: one file per hard-to-reverse decision.

This directory records decisions for bashcrawl that are hard to reverse: the stack, data model, security model, public interfaces, and any relaxation of a gate. Add an ADR in the same PR as the change it justifies.

## Format

- File name: `NNNN-short-kebab-title.md`, where `NNNN` is a four-digit sequence (`0001`, `0002`, …). Never renumber; a skipped number stays skipped.
- Start from [`0000-template.md`](0000-template.md).
- Required sections: **Status**, **Context**, **Decision**, **Consequences**, **Alternatives considered**, **Supersedes / Superseded by**.
- Status values: `proposed`, `accepted`, `superseded`, `deprecated`. A superseded ADR is never deleted; it links forward to the ADR that replaced it.

## Index

| ID | Title | Status |
| --- | --- | --- |
| 0001 | [Record architecture decisions](0001-record-architecture-decisions.md) | accepted |
| 0002 | [Host production on Azure Static Web Apps](0002-host-production-on-azure-static-web-apps.md) | accepted |
| 0003 | [Measure usage with PostHog, behind explicit consent](0003-measure-usage-with-posthog-behind-consent.md) | proposed |
| 0004 | [Build the LPIC-1 practice games on TermForge and React with a shared headless core](0004-lpic1-game-engine.md) | proposed |
