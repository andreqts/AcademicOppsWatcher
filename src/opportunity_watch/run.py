"""Orchestrate the daily run: search, classify, publish, notify and save the state."""

from dataclasses import replace
from datetime import date, datetime
from zoneinfo import ZoneInfo

from opportunity_watch import config, notify, report, resolve, search, state, validate
from opportunity_watch.models import (
    Candidate,
    FailureRecord,
    RawResult,
    RunSummary,
    utc_timestamp,
)

QUERIES_PATH = "config/queries.yaml"
SEEN_PATH = "data/seen.json"
README_PATH = "README.md"
REQUIRED_SECRETS = ("OPENROUTER_API_KEY", "GMAIL_ADDRESS", "GMAIL_APP_PASSWORD")
# why: dates in seen.json and the README follow the 08:00 Brasília schedule, not the runner clock.
TIMEZONE = ZoneInfo("America/Sao_Paulo")


def _print_summary(summary: RunSummary, partial: bool = False) -> None:
    # invariant: counts, queries, candidate URLs and titles only, never an address (AD-001).
    for f in summary.failures:
        print(f"failure: type={f.type} excluded={f.excluded} target={f.target} error={f.message}")
    print(
        f"{'partial ' if partial else ''}summary: queries_run={summary.queries_run} "
        f"candidates_found={summary.candidates_found} validated={summary.validated_count} "
        f"new={summary.new_count} excluded={summary.excluded_count} "
        f"failures={len(summary.failures)}"
    )


def _result_id(raw: RawResult) -> str:
    return state.redirect_id(raw) if resolve.is_redirect(raw.url) else state.opportunity_id(raw.url)


def _judge_results(
    results: dict[str, RawResult], store: state.SeenStore, today: date, summary: RunSummary
) -> tuple[set[str], list[Candidate], bool]:
    fresh = state.SeenStore({})
    failed_ids = set()

    def exclude(type_: str, target: str, message: str) -> None:
        summary.failures.append(FailureRecord(type_, target, message, utc_timestamp(), True))

    def judge(id_: str, raw: RawResult) -> str | None:
        known_id = store.find(id_) or fresh.find(id_)
        if known_id or id_ in failed_ids:
            return known_id
        candidate = Candidate(
            id=id_,
            title=raw.title,
            url=raw.url,
            source_site=raw.source_site,
            first_seen=today.isoformat(),
            last_seen=today.isoformat(),
            miss_count=0,
            verdict="genuine",
            notified=False,
        )
        result, failures = validate.classify(candidate, raw.body, today)
        # why: a redirect token is a dead link by the time the report is read; the title is not.
        summary.failures.extend(replace(f, message=f"{raw.title}: {f.message}") for f in failures)
        if result.verdict == "failed":
            failed_ids.add(id_)
            return None
        if result.verdict == "genuine" and resolve.is_redirect(raw.url):
            return judge_resolved(id_, raw)
        summary.validated_count += 1
        candidate.verdict = result.verdict
        fresh.opportunities[id_] = candidate
        return id_

    def judge_resolved(redirect_id: str, raw: RawResult) -> str | None:
        try:
            real_url = resolve.resolve(raw.url, raw.source_site)
        except resolve.ResolveError as e:
            exclude("resolve", raw.url, f"{raw.title}: {e}")
            return None
        real_id = state.opportunity_id(real_url)
        if real_id in failed_ids:
            # why: each excluded redirect is reported with its own title (P1-AC30).
            exclude("validation", real_url, f"{raw.title}: classification already failed this run")
            return None
        entry_id = judge(real_id, replace(raw, url=real_url))
        if entry_id:
            owner = store if entry_id in store.opportunities else fresh
            owner.link(entry_id, redirect_id)
        return entry_id

    found_ids = set()
    redirect_excluded = False
    # why: redirects first, because their tokens expire (design.md, Redirect flow).
    for id_, raw in sorted(results.items(), key=lambda r: not resolve.is_redirect(r[1].url)):
        entry_id = judge(id_, raw)
        if entry_id:
            found_ids.add(entry_id)
        else:
            summary.excluded_count += 1
            redirect_excluded = redirect_excluded or resolve.is_redirect(raw.url)
    return found_ids, list(fresh.opportunities.values()), redirect_excluded


def _run(summary: RunSummary, recipients: list[str], maintainers: list[str]) -> None:
    queries = config.load_queries(QUERIES_PATH)
    summary.queries_run = len(queries)
    raw_results, search_failures = search.run_searches(queries)
    summary.failures.extend(search_failures)

    first_result = {}
    for raw in raw_results:
        first_result.setdefault(_result_id(raw), raw)
    summary.candidates_found = len(first_result)

    store = state.load_seen(SEEN_PATH)
    today = datetime.now(TIMEZONE).date()
    found_ids, new_candidates, redirect_excluded = _judge_results(
        first_result, store, today, summary
    )

    # why: a run with a failed query or an unresolved link must not count toward the
    # 3-miss rule (P1-AC21).
    count_misses = not search_failures and not redirect_excluded
    run_state = store.apply_run(found_ids, new_candidates, today, count_misses)
    report.update_readme(README_PATH, report.render_section(run_state.open))

    pending = store.pending_notification()
    summary.new_count = len(pending)
    sent = notify.send_new_opportunities(pending, recipients)
    if sent.failure:
        summary.failures.append(sent.failure)
    elif not sent.skipped:
        store.mark_notified([c.id for c in pending])
    # why: saved after the send, so `notified` reflects what was actually emailed (P1-AC23).
    store.save(SEEN_PATH)

    if summary.failures:
        alert = notify.send_failure_report(list(summary.failures), maintainers)
        if alert.failure:
            summary.failures.append(alert.failure)


def main() -> int:
    # why: outside the try - without credentials no failure email is possible (P2b-AC7).
    for name in REQUIRED_SECRETS:
        config.require_env(name)
    recipients = config.load_address_list("OPPORTUNITY_RECIPIENTS")
    maintainers = config.load_address_list("MAINTAINER_ALERTS")
    summary = RunSummary(0, 0, 0, 0, 0, [])
    try:
        _run(summary, recipients, maintainers)
    except Exception as e:
        summary.failures.append(
            FailureRecord(
                type="unexpected",
                target="run.main",
                message=f"{type(e).__name__}: {e}",
                timestamp=utc_timestamp(),
            )
        )
        # why: best effort only (P2b-AC6); notify returns send errors instead of raising.
        notify.send_failure_report(summary.failures, maintainers)
        _print_summary(summary, partial=True)
        raise
    _print_summary(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
