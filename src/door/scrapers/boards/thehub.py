#!/usr/bin/env python3
"""Scraper for The Hub (thehub.io).

The Hub's own site reads two plain JSON endpoints, and so does this scraper (no
browser, no script evaluation). For each search keyword it loads
``thehub.io/api/v2/jobs?search=...&countryCode=...&page=<n>``, which answers
``{total, limit, page, pages, docs}`` for the listing page (a search with no hit
answers the same shape with no docs). The listing has no description, date or
external-URL field, so for each new (not in `known_ids`) job it also fetches
``thehub.io/api/jobs/<id>`` (a known job is handed back as a ``seen_only``
record instead) and reads its ``doc`` for the full description/date and the
company's own job page (``link``, stored as ``apply_url``). The posting's URL
stays the page a user opens, ``thehub.io/jobs/<id>``. Requests go through
``PoliteSession`` (``http_client.FEED_DELAY`` between them), so the scraper runs
in ``_scrape_core``'s pool next to the other boards.

Parsing (``_parse_listing_payload``, ``_parse_detail_payload``, ``_job_url``,
``_location_text``) is kept pure and separate from the network so it can be unit/fixture tested offline.

The Hub is a Nordic startup job board; only its Danish listings are searched.

Terms: https://thehub.io/terms — personal, non-commercial use; nothing on
scraping. robots.txt disallows only its job-list widget (``/startups/joblistwidget/``);
the two endpoints above are not under it.
"""

import json
from datetime import datetime, timezone
from urllib.parse import quote_plus

from door.scrapers import sdk
from door.scrapers.sdk import (
    FEED_DELAY, JobPosting, PoliteSession, probe_session, ProbeResult, log_keyword_results, make_job_id, record_answered, record_error,
    report, run_probe, split_known, strip_html,
)

_JOB_BASE_URL = "https://thehub.io/jobs"
_API_BASE_URL = "https://thehub.io/api"
_MAX_PAGES = 5

# Pause between requests: the employer feeds' (one host, one at a time).
_MIN_DELAY, _MAX_DELAY = FEED_DELAY

# The countries The Hub is registered for (`core.sites.SITES["thehub"].countries`; a test pins them).
_SERVED = ("dk",)

# Hosts of this board: a link here is an ad on the board, never an employer's own site (`ats_detect.is_job_board`).
JOB_BOARD_HOSTS = ("thehub.",)


def _country_code(config: dict) -> str:
    """The Hub's ``countryCode`` for the profile's `location`: its country (from
    `src/door/i18n/country/`) when the site is registered for it, else the
    first country it is registered for."""
    return sdk.country(config, _SERVED)


def _location_text(node: dict) -> str:
    loc = node.get("location") or {}
    address = (loc.get("address") or "").strip()
    locality = (loc.get("locality") or "").strip()
    country = (loc.get("country") or "").strip()
    if address:
        text = address
    elif locality and country:
        text = f"{locality}, {country}"
    elif locality or country:
        text = locality or country
    else:
        text = ""
    if node.get("isRemote"):
        text = f"{text} (Remote)" if text else "Remote"
    return text


def _job_url(job_id: str) -> str:
    """Canonical thehub.io detail-page URL for a job id.

    The old ``key``-slug URL 404s — the URL is always built from the id.
    """
    return f"{_JOB_BASE_URL}/{job_id}"


def _listing_url(keyword: str, country_code: str, page: int) -> str:
    """Build a The Hub jobs search API URL for *keyword*/*country_code*/*page*."""
    return f"{_API_BASE_URL}/v2/jobs?search={quote_plus(keyword)}&countryCode={country_code}&page={page}"


def _detail_url(job_id: str) -> str:
    """The API URL of one job (``{"doc": {...}, "related": [...]}``)."""
    return f"{_API_BASE_URL}/jobs/{job_id}"


def _parse_listing_payload(jobs_obj: dict) -> tuple[list[dict], bool]:
    """Parse the listing answer into (docs, has_next_page)."""
    docs = jobs_obj.get("docs") or []
    page = jobs_obj.get("page") or 0
    pages = jobs_obj.get("pages") or 0
    return docs, page < pages


def _parse_detail_payload(job_obj: dict | None) -> dict | None:
    """Parse a detail answer's ``doc`` into JobPosting-ready fields.

    Returns ``None`` when the job object is missing/empty (e.g. the detail
    page failed to load or the job was removed) so the caller can skip it.
    """
    if not job_obj or not job_obj.get("id"):
        return None

    title = (job_obj.get("title") or "").strip()
    company = ((job_obj.get("company") or {}).get("name") or "").strip()
    description_raw = job_obj.get("description") or ""
    description = strip_html(description_raw) if "<" in description_raw else description_raw

    return {
        "id": job_obj.get("id"),
        "key": job_obj.get("key"),
        "title": title,
        "company": company,
        "location": _location_text(job_obj),
        "description": description,
        "posted_at": sdk.parse_iso_date(job_obj.get("publishedAt")),
        # The company's own job page; empty for ads applied to by email.
        "apply_url": (job_obj.get("link") or "").strip() or None,
    }


def _listing(text: str) -> dict:
    """The listing object of an answer; ValueError when it has no ``docs`` list."""
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("docs"), list):
        raise ValueError("missing/malformed docs in the listing")
    return data


def scrape(config: dict, known_ids: frozenset[str] = frozenset(), **kwargs) -> list[dict]:
    """Return a list of JobPosting-compatible dicts from The Hub."""
    role_targets: list[str] = config.get("role_targets", [])
    # search_keywords broadens retrieval; fall back to role_targets when absent or empty.
    search_keywords: list[str] = config.get("search_keywords") or role_targets
    country_code = _country_code(config)
    scraped_at = datetime.now(timezone.utc)

    # The Hub needs no authentication; PoliteSession checks robots.txt (when obeyed) and paces.
    session = PoliteSession(min_delay=_MIN_DELAY, max_delay=_MAX_DELAY)
    seen_ids: set[str] = set()
    postings: list[dict] = []

    for keyword in search_keywords:
        keyword_start = len(postings)
        for page_num in range(1, _MAX_PAGES + 1):
            url = _listing_url(keyword, country_code, page_num)
            try:
                jobs_obj = _listing(session.get(url).text)
            except Exception as exc:
                report(f"listing error (keyword={keyword!r}, page={page_num}): {exc}")
                record_error("thehub", f"listing error (keyword={keyword!r}, page={page_num}): {exc}")
                break

            docs, has_next = _parse_listing_payload(jobs_obj)
            if not docs and page_num == 1:
                record_answered("thehub")

            fresh: list[dict] = []
            for doc in docs:
                platform_id = str(doc.get("id") or "")
                if platform_id and platform_id not in seen_ids:
                    seen_ids.add(platform_id)
                    fresh.append(doc)
            fresh, known = split_known(fresh, lambda d: str(d["id"]), known_ids)
            postings.extend(known)

            for doc in fresh:
                platform_id = str(doc["id"])

                detail_url = _job_url(platform_id)
                api_url = _detail_url(platform_id)
                try:
                    parsed = _parse_detail_payload(session.get(api_url).json().get("doc"))
                except Exception as exc:
                    report(f"detail error ({api_url}): {exc}")
                    record_error("thehub", f"detail error ({api_url}): {exc}")
                    continue

                if parsed is None:
                    report(f"detail error ({api_url}): empty/missing job payload")
                    record_error("thehub", f"detail error ({api_url}): empty/missing job payload")
                    continue

                job_id = make_job_id("thehub", platform_id)
                posting = JobPosting(
                    id=job_id,
                    title=parsed["title"],
                    company=parsed["company"],
                    location=parsed["location"],
                    url=detail_url,
                    description=parsed["description"],
                    source="thehub",
                    scraped_at=scraped_at,
                    platform_id=platform_id,
                    posted_at=parsed["posted_at"],
                    apply_type="external" if parsed["apply_url"] else None,
                    apply_url=parsed["apply_url"],
                )
                postings.append(posting.model_dump(mode="json"))

            if not has_next:
                break
        log_keyword_results("thehub", keyword, postings[keyword_start:])

    return postings


def _listing_to_posting(doc: dict, scraped_at: datetime) -> dict:
    """Map one listing doc (no description/date in the listing payload) to a JobPosting dict."""
    platform_id = str(doc.get("id") or "")
    title = (doc.get("title") or "").strip()
    company = ((doc.get("company") or {}).get("name") or "").strip()
    posting = JobPosting(
        id=make_job_id("thehub", platform_id),
        title=title,
        company=company,
        location=_location_text(doc),
        url=_job_url(platform_id),
        description="",
        source="thehub",
        scraped_at=scraped_at,
        platform_id=platform_id,
    )
    return posting.model_dump(mode="json")


def probe(config: dict) -> ProbeResult | None:
    """Side-effect-free health check: listing page 1 of the first keyword, no detail fetches.

    ``raw`` is the answer's JSON text. Never records errors; ``None`` when no keyword is configured.
    """
    keywords = config.get("search_keywords") or config.get("role_targets") or []
    if not keywords:
        return None
    url = _listing_url(keywords[0], _country_code(config), 1)
    session = probe_session()

    def parse(text: str):
        docs, _ = _parse_listing_payload(_listing(text))
        scraped_at = datetime.now(timezone.utc)
        return [_listing_to_posting(d, scraped_at) for d in docs if d.get("id")], True, ""

    return run_probe(lambda: session.get(url).text, parse, "json")
