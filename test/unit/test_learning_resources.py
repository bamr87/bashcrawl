"""The learning-resource catalogue other sites link to (docs/generated/learning-resources.json)."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_contract_docs as gen  # noqa: E402

GHOST = {"id": "ghost", "path": "docs/ghost.md", "audience": "learn"}
REGISTRY = yaml.safe_load((ROOT / "src/help/data/resources.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def catalog() -> dict:
    return gen.build_learning_resources()


def test_committed_catalog_is_current(catalog: dict) -> None:
    path = ROOT / "docs/generated/learning-resources.json"
    committed = json.loads(path.read_text(encoding="utf-8"))
    assert committed == catalog, "run `make generate-contract-docs`"


def test_schema_and_origin(catalog: dict) -> None:
    assert catalog["schema"] == "bashcrawl-learning-resources/v1"
    assert catalog["site"].startswith("https://") and catalog["site"].endswith("/")
    assert catalog["repo"] == "https://github.com/bamr87/bashcrawl"
    assert catalog["license"] == "GPL-3.0-only"


def test_every_course_is_listed_with_its_lessons(catalog: dict) -> None:
    on_disk = sorted(p.parent.name for p in (ROOT / "courses").glob("*/course.md"))
    assert sorted(c["id"] for c in catalog["courses"]) == on_disk
    for course in catalog["courses"]:
        assert course["play"] == f"learn {course['id']}"
        assert course["lab"] == f"bin/bashcrawl lab {course['id']}"
        assert course["url"].endswith("#/learn")
        files = sorted(p.name for p in (ROOT / "courses" / course["id"]).glob("[0-9][0-9]-*.md"))
        assert [lesson["source"].rsplit("/", 1)[1] for lesson in course["lessons"]] == files
        assert all(lesson["title"] and lesson["teaches"] for lesson in course["lessons"])


def test_doors_are_web_modes(catalog: dict) -> None:
    assert [d["id"] for d in catalog["doors"]] == ["learn", "story", "arcade", "reference"]
    for door in catalog["doors"]:
        assert door["url"] == f"{catalog['site']}#/{door['id']}"


def test_arcade_games_come_from_arcade_js(catalog: dict) -> None:
    ids = [g["id"] for g in catalog["arcade"]]
    assert ids == ["pathnav", "hunt", "pipes", "flash", "vim"]
    assert all(g["title"] and g["summary"] and g["concepts"] for g in catalog["arcade"])


def test_guides_point_at_real_documents(catalog: dict) -> None:
    blob = f"{catalog['repo']}/blob/main/"
    ids = [g["id"] for g in catalog["guides"]]
    assert len(ids) == len(set(ids))
    for guide in catalog["guides"]:
        assert guide["url"].startswith(blob)
        assert (ROOT / guide["url"][len(blob):]).is_file()
        assert guide["audience"] in gen.AUDIENCES
        # Summaries are shown on other sites: no relative Markdown links or code ticks.
        assert "](" not in guide["summary"] and "`" not in guide["summary"]


def test_guide_words_come_from_the_guide(catalog: dict) -> None:
    started = next(g for g in catalog["guides"] if g["id"] == "getting-started")
    assert started["title"] == "Getting Started"
    assert started["summary"].startswith("Install and start playing")


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda r: r["doors"].append({"id": "nope", "title": "x", "summary": "x"}), "not a mode"),
        (lambda r: r["doors"].append(dict(r["doors"][0])), "duplicate door"),
        (lambda r: r["guides"].append(dict(GHOST)), "missing file"),
        (lambda r: r["guides"][0].update(audience="everyone"), "audience"),
        (lambda r: r.update(site="http://example.com"), "https"),
    ],
)
def test_bad_registry_entries_fail(mutate, message: str) -> None:
    registry = copy.deepcopy(REGISTRY)
    mutate(registry)
    with pytest.raises(ValueError, match=message):
        gen.build_learning_resources(registry)
