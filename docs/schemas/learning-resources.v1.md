# Learning resources v1

> The contract for docs/generated/learning-resources.json: the catalogue of Bashcrawl's courses, arcade games, web doors and guides that other sites, IT-Journey first, show as resources beside their own topics.

Bashcrawl's lessons are meant to be used outside this repository too (constitution §1, mission 1). The catalogue lets another site link to them by stable id, without copying them and without knowing how this repository is laid out. [IT-Journey](https://it-journey.dev/quests/0000/bashcrawl/) is the first consumer: it syncs the file into its `_data/` and shows the entries that fit each quest and cheatsheet.

## Where it comes from

`make generate-contract-docs` writes the file from facts that already live elsewhere, and `make validate-contracts` fails when it is stale:

| Section | Source | Edit there |
| --- | --- | --- |
| `site`, `repo`, `doors`, the guide list | `src/help/data/resources.yaml` | the registry |
| `courses` | `courses/<id>/course.md` and its `NN-lesson.md` files | the course ([authoring-courses.md](../authoring-courses.md)) |
| `arcade` | `GAMES` in `web/assets/js/arcade.js` (`id`, `title`, `icon`, `tagline`, `concepts`) | the game |
| a guide's `title` and `summary` | the guide's H1 and the `>` line under it | the guide |

The generator also checks the registry: a door must be one of `MODES` in `web/src/app/modes.ts`, a guide must name a file that exists and has a summary line, ids are unique, and `audience` is `learn`, `author` or `build`.

## Shape

One JSON object, keys in this order:

| Key | Type | Meaning |
| --- | --- | --- |
| `schema` | string | Always `bashcrawl-learning-resources/v1` |
| `generated_by` | string | How to regenerate it; the file is never edited by hand |
| `name`, `summary`, `license` | string | What Bashcrawl is, in one line, and `GPL-3.0-only` |
| `site` | URL | The web trainer, with a trailing slash |
| `repo` | URL | The GitHub repository |
| `doors` | list | The web trainer's doors: `id`, `title`, `summary`, `url` (the site plus `#/<id>`) |
| `courses` | list | In play order: `id`, `title`, `level` (`beginner`, `intermediate`, `advanced`), `summary`, `requires` (course ids), `skills` (commands), `lessons`, `play` (the command that starts it in any surface), `lab` (the command that copies its lab into real bash), `url` (the Learn door), `source` (the course on GitHub) |
| `courses[].lessons` | list | `id`, `title`, `teaches` (commands and ideas), `source` (the lesson's Markdown on GitHub) |
| `arcade` | list | `id`, `title`, `icon`, `summary`, `concepts`, `url` (the Arcade door) |
| `guides` | list | `id`, `title`, `summary`, `audience`, `url` (the document on GitHub) |

Every summary is plain text: Markdown links and code ticks are removed, because the consumer renders it on its own pages.

## Stability

- Ids are stable. A consumer keeps a list of ids per page, so an id is never renamed or reused; a removed course or guide drops out of the file and the consumer stops showing it.
- Within v1, changes are additive: new keys and new entries may appear, existing keys keep their meaning and type.
- A change that breaks a consumer (renaming a key, changing a type, changing what an id means) is a new schema, `bashcrawl-learning-resources/v2`, with this document copied to `learning-resources.v2.md`.
- URLs are absolute. When the web trainer moves to its custom domain (docs/deploy.md), `site` changes in `resources.yaml` and every door and course URL follows.

## Consuming it

Read the file from the default branch: `https://raw.githubusercontent.com/bamr87/bashcrawl/main/docs/generated/learning-resources.json`. IT-Journey's `make bashcrawl-resources` does this, checks the schema and writes `_data/bashcrawl/resources.json`; its `bashcrawl-resources.html` include then renders the ids a page asks for.
