"""Run the configured site queries; one failing query never aborts the others."""

import re

from ddgs import DDGS
from ddgs.exceptions import DDGSException

from opportunity_watch.models import FailureRecord, RawResult, utc_timestamp
from opportunity_watch.resolve import is_redirect

MAX_RESULTS = 20
# hazard: ddgs raises this instead of returning [] when a query has no hits.
NO_RESULTS_MESSAGE = "No results found."


def _site(query: str) -> str:
    match = re.search(r"site:(\S+)", query)
    return match.group(1) if match else ""


def _is_usable(url: str) -> bool:
    return url.startswith(("http://", "https://")) or is_redirect(url)


def _failure(query: str, message: str) -> FailureRecord:
    return FailureRecord(type="search", target=query, message=message, timestamp=utc_timestamp())


def run_searches(queries: list[str]) -> tuple[list[RawResult], list[FailureRecord]]:
    results: list[RawResult] = []
    failures: list[FailureRecord] = []
    client = DDGS()
    for query in queries:
        try:
            hits = client.text(query, max_results=MAX_RESULTS)
        # why: any error from one query must not abort the others (spec edge case).
        except Exception as e:  # noqa: BLE001
            if isinstance(e, DDGSException) and str(e) == NO_RESULTS_MESSAGE:
                continue
            failures.append(_failure(query, f"{type(e).__name__}: {e}"))
            continue
        discarded = 0
        for hit in hits:
            if hit.get("title") and hit.get("href"):
                if not _is_usable(hit["href"]):
                    discarded += 1
                    continue
                results.append(
                    RawResult(
                        title=hit["title"],
                        url=hit["href"],
                        body=hit.get("body", ""),
                        source_site=_site(query),
                        query=query,
                    )
                )
        if discarded:
            failures.append(_failure(query, f"{discarded} result(s) discarded: unusable URL"))
    return results, failures
