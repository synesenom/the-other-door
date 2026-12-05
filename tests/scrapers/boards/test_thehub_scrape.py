"""Fixture tests for the full The Hub scrape() path — its JSON API over plain HTTP.

HTTP is mocked with `responses` from answers saved from the live API
(`listing_page1.json`, `listing_page2.json`, `listing_empty.json`, `detail_aiomic.json`,
`detail_wallhack.json`: the keys read, docs trimmed to two, ad text with contact details removed)
and answers built here around them for pagination, dedup and the failure paths. No network, no browser.
"""

import json
from pathlib import Path

import pytest
import responses

from door.core.models import JobPosting
from door.scrapers import drain_answered, drain_errors
from door.scrapers.boards import thehub

_FIX = Path(__file__).parent / "fixtures" / "thehub"
_CFG = {"role_targets": ["developer"], "location": "Copenhagen"}
_AIOMIC = "6af70399ddbdaaa5a7411b4a"
_WALLHACK = "6b059abc4fc1dcaca3eaf2a1"


def _fx(name: str) -> dict:
    return json.loads((_FIX / name).read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr("door.scrapers.http_client.time.sleep", lambda *a, **k: None)


def _serve(url: str, body=None, **kw) -> None:
    if not isinstance(body, str) and body is not None:
        kw["json"] = body
        body = None
    responses.add(responses.GET, url, body=body, **kw)


def _listing_url(page: int = 1) -> str:
    return thehub._listing_url("developer", "DK", page)


@responses.activate
def test_scrape_paginates_dedups_and_fetches_details():
    page1 = _fx("listing_page1.json")
    page2 = _fx("listing_page2.json")
    page1["pages"] = page2["pages"] = 2
    page2["docs"] = [page1["docs"][0], page2["docs"][0]]  # Aiomic again, and one more
    other = page2["docs"][1]["id"]
    _serve(_listing_url(1), page1)
    _serve(_listing_url(2), page2)
    _serve(thehub._detail_url(_AIOMIC), _fx("detail_aiomic.json"))
    _serve(thehub._detail_url(_WALLHACK), _fx("detail_wallhack.json"))
    _serve(thehub._detail_url(other), {"doc": {}, "related": []})  # empty job -> skipped

    drain_errors()
    postings = thehub.scrape(_CFG)

    # Aiomic deduped across the pages, the third ad's detail is empty -> skipped.
    assert [p["platform_id"] for p in postings] == [_AIOMIC, _WALLHACK]
    for p in postings:
        JobPosting.model_validate(p)
        assert p["source"] == "thehub"
        assert p["title"] and p["company"] and p["url"]
        assert "<" not in p["description"]

    aiomic = postings[0]
    assert aiomic["title"] == "Full-stack Developer"
    assert aiomic["company"] == "Aiomic"
    assert aiomic["location"] == "Copenhagen, Denmark"
    # The user's page, not the API URL.
    assert aiomic["url"] == f"https://thehub.io/jobs/{_AIOMIC}"
    assert aiomic["id"] == f"thehub.{_AIOMIC}"
    assert aiomic["posted_at"].startswith("2026-11-16")
    assert aiomic["description"]
    assert aiomic["apply_url"] is None and aiomic["apply_type"] is None

    assert any(thehub._detail_url(other) in msg for msg in drain_errors()["thehub"])
    assert [c.request.url for c in responses.calls if "/api/v2/" in c.request.url] == [_listing_url(1), _listing_url(2)]


@responses.activate
def test_the_ads_own_link_is_where_to_apply():
    detail = _fx("detail_aiomic.json")
    detail["doc"]["link"] = "https://jobs.example.com/jobs/1"
    _serve(_listing_url(1), _fx("listing_page1.json"))
    _serve(thehub._detail_url(_AIOMIC), detail)
    _serve(thehub._detail_url(_WALLHACK), _fx("detail_wallhack.json"))

    [aiomic, _] = thehub.scrape(_CFG)

    assert aiomic["apply_type"] == "external"
    assert aiomic["apply_url"] == "https://jobs.example.com/jobs/1"


@responses.activate
def test_a_known_ad_is_handed_back_without_its_detail_fetched():
    _serve(_listing_url(1), _fx("listing_page1.json"))
    _serve(thehub._detail_url(_WALLHACK), _fx("detail_wallhack.json"))

    postings = thehub.scrape(_CFG, known_ids=frozenset({_AIOMIC}))

    assert {p["platform_id"] for p in postings} == {_AIOMIC, _WALLHACK}
    assert thehub._detail_url(_AIOMIC) not in [c.request.url for c in responses.calls]


@responses.activate
def test_scrape_empty_search_returns_no_postings():
    _serve(thehub._listing_url("zzzqqq", "DK", 1), _fx("listing_empty.json"))
    drain_errors()
    drain_answered("thehub")
    assert thehub.scrape({"role_targets": ["zzzqqq"], "location": "Copenhagen"}) == []
    assert drain_errors() == {}
    assert drain_answered("thehub") is True


@responses.activate
def test_scrape_listing_http_error_breaks_keyword_and_records_error(progress_events, capsys):
    _serve(_listing_url(1), "nope", status=404)

    drain_errors()
    assert thehub.scrape(_CFG) == []

    assert any("developer" in msg for msg in drain_errors()["thehub"])
    assert any("listing error" in e.message for e in progress_events)
    assert capsys.readouterr().out == ""


@responses.activate
def test_scrape_listing_that_is_not_json_records_error(progress_events):
    _serve(_listing_url(1), "<html><body>Just a moment...</body></html>")

    drain_errors()
    drain_answered("thehub")
    assert thehub.scrape(_CFG) == []

    assert any("listing error" in e.message for e in progress_events)
    assert drain_errors()["thehub"]
    assert drain_answered("thehub") is False


@responses.activate
def test_scrape_malformed_listing_payload_records_error(progress_events):
    _serve(_listing_url(1), {"total": 0})

    drain_errors()
    assert thehub.scrape(_CFG) == []

    assert any("listing error" in e.message for e in progress_events)
    assert drain_errors()["thehub"]


@responses.activate
def test_scrape_detail_http_error_skips_job_but_continues(progress_events, capsys):
    """A failing detail request for one job doesn't abort the others."""
    broken = thehub._detail_url(_AIOMIC)
    _serve(_listing_url(1), _fx("listing_page1.json"))
    _serve(broken, "boom", status=500)
    _serve(thehub._detail_url(_WALLHACK), _fx("detail_wallhack.json"))

    drain_errors()
    postings = thehub.scrape(_CFG)

    assert [p["platform_id"] for p in postings] == [_WALLHACK]
    assert any(broken in msg for msg in drain_errors()["thehub"])
    assert any(broken in e.message for e in progress_events)
    assert capsys.readouterr().out == ""


@responses.activate
def test_scrape_detail_empty_payload_is_reported_and_recorded(progress_events):
    _serve(_listing_url(1), _fx("listing_page1.json"))
    _serve(thehub._detail_url(_AIOMIC), {"related": []})
    _serve(thehub._detail_url(_WALLHACK), {"doc": None, "related": []})

    drain_errors()
    assert thehub.scrape(_CFG) == []

    assert any("empty/missing job payload" in e.message for e in progress_events)
    assert any("empty/missing job payload" in m for m in drain_errors()["thehub"])


@responses.activate
def test_scrape_uses_search_keywords_over_role_targets():
    first = thehub._listing_url("data science lead", "DK", 1)
    second = thehub._listing_url("head of data science", "DK", 1)
    _serve(first, _fx("listing_empty.json"))
    _serve(second, _fx("listing_empty.json"))

    thehub.scrape({
        "role_targets": ["lead data scientist"],
        "search_keywords": ["data science lead", "head of data science"],
        "location": "Copenhagen",
    })

    assert [c.request.url for c in responses.calls] == [first, second]


# --------------------------------------------------------------------------- #
# probe (issue #178)
# --------------------------------------------------------------------------- #

@responses.activate
def test_probe_ok_maps_listing_without_detail_fetches():
    _serve(_listing_url(1), _fx("listing_page1.json"))
    drain_errors()
    result = thehub.probe(_CFG)
    assert result["structure_ok"] is True and result["ext"] == "json"
    assert len(result["postings"]) == 2
    for p in result["postings"]:
        JobPosting.model_validate(p)
    assert [c.request.url for c in responses.calls] == [_listing_url(1)]  # page 1 only, no detail fetches
    assert '"docs"' in result["raw"]
    assert drain_errors() == {}


@responses.activate
def test_probe_drift_when_the_docs_are_gone():
    _serve(_listing_url(1), {"total": 0})
    result = thehub.probe(_CFG)
    assert result["structure_ok"] is False and result["reason"]
    assert not result.get("wall") and not result.get("unreachable")


@responses.activate
def test_probe_answer_that_is_not_json_is_drift():
    _serve(_listing_url(1), "<html>hello</html>")
    result = thehub.probe(_CFG)
    assert result["structure_ok"] is False and result["reason"]


@pytest.mark.usefixtures("obey_robots")
@pytest.mark.real_robots
@responses.activate
def test_a_page_robots_disallows_is_never_loaded():
    """Every request is checked against thehub.io/robots.txt before it is made (#226)."""
    responses.add(responses.GET, "https://thehub.io/robots.txt", body="User-agent: *\nDisallow: /api\n")

    drain_errors()
    assert thehub.scrape(_CFG) == []

    assert [c.request.url for c in responses.calls] == ["https://thehub.io/robots.txt"]
    [error] = drain_errors()["thehub"]
    assert "robots.txt disallows" in error
