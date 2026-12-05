"""Unit tests for The Hub pure helpers (C4, unit layer) — JSON API payloads.

Covers _location_text, _country_code, _parse_listing_payload and _parse_detail_payload.
Pure and offline.
"""

import json
from pathlib import Path

import pytest

from door.core import sites
from door.scrapers.boards import thehub

_FIX = Path(__file__).parent / "fixtures" / "thehub"


def _fx(name: str) -> dict:
    return json.loads((_FIX / name).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# _location_text  (node: {"location": {address, locality, country}, isRemote})
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize(
    "node,expected",
    [
        ({"location": {"address": "Copenhagen, Denmark"}}, "Copenhagen, Denmark"),
        ({"location": {"locality": "Aarhus", "country": "Denmark"}}, "Aarhus, Denmark"),
        ({"location": {"country": "Denmark"}}, "Denmark"),
        ({"location": {}}, ""),
        ({"location": {"address": "Copenhagen"}, "isRemote": True}, "Copenhagen (Remote)"),
        ({"isRemote": True}, "Remote"),
    ],
)
def test_location_text(node, expected):
    assert thehub._location_text(node) == expected


# --------------------------------------------------------------------------- #
# _country_code
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize("location", ["Copenhagen", "Frederiksberg", "Denmark", "Danmark"])
def test_country_code_without_the_engine_key_comes_from_the_location(location):
    """The probe path (`doctor`) skips `_scrape_core`, so no `_country`."""
    assert thehub._country_code({"location": location}) == "DK"


def test_country_code_comes_from_the_engine_resolved_country():
    assert thehub._country_code({"_country": "dk"}) == "DK"


def test_country_code_of_a_country_the_site_does_not_serve_is_its_first():
    """The Hub is registered for Denmark only, so anywhere else searches Denmark."""
    assert thehub._country_code({"location": "Stockholm"}) == "DK"
    assert thehub._country_code({"_country": "se"}) == "DK"
    assert thehub._country_code({"_country": None}) == "DK"


def test_the_served_countries_match_the_registry():
    assert thehub._SERVED == tuple(sites.SITES["thehub"].countries)


# --------------------------------------------------------------------------- #
# _parse_listing_payload
# --------------------------------------------------------------------------- #

def test_parse_listing_payload_first_page_has_next():
    docs, has_next = thehub._parse_listing_payload(_fx("listing_page1.json"))
    assert len(docs) == 2
    assert docs[0]["id"] == "6af70399ddbdaaa5a7411b4a"
    assert has_next is True


# --------------------------------------------------------------------------- #
# _parse_detail_payload
# --------------------------------------------------------------------------- #

def test_parse_detail_payload_apply_url_is_the_link():
    assert thehub._parse_detail_payload(_fx("detail_aiomic.json")["doc"] | {"link": "https://jobs.example.com/1"})["apply_url"] == "https://jobs.example.com/1"


def test_parse_detail_payload_without_a_link_has_no_apply_url():
    # Live ads that are applied to by email carry `link: ""` or no `link` at all.
    job = {**_fx("detail_aiomic.json")["doc"], "link": ""}
    assert thehub._parse_detail_payload(job)["apply_url"] is None
    job.pop("link")
    assert thehub._parse_detail_payload(job)["apply_url"] is None


def test_parse_detail_payload_strips_company_name_whitespace():
    parsed = thehub._parse_detail_payload({
        "id": "abc123",
        "key": "k",
        "title": "Envira job",
        "company": {"name": "Envira "},
        "location": {"address": "Copenhagen, Denmark"},
        "isRemote": False,
        "description": "<p>hello</p>",
        "publishedAt": None,
    })
    assert parsed is not None
    assert parsed["company"] == "Envira"
    assert parsed["posted_at"] is None


def test_parse_detail_payload_returns_none_for_empty_job():
    assert thehub._parse_detail_payload({}) is None
