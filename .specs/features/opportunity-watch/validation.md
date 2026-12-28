# Opportunity Watch Validation

**Verdict**: FAIL ❌ (OPW-12, 2026-12-28; two code bugs against P1-AC7 and P1-AC30)

| Scope | Diff range | Date | Verdict |
| --- | --- | --- | --- |
| OPW-12: P1-AC24 to AC32, amended P1-AC7, AC8, AC21 and P2b-AC1 (T20-T26) | `0c9212d..cd972dc` | 2026-12-28 | FAIL ❌ - see the next section |
| OPW-01 to OPW-11 (T1-T18) | `f95e0d4..b4aa2b5` | 2026-10-08 | Passed then, on the spec of that date. **Its P1-AC7 result is superseded**: OPW-12 gap 1 was already in that code and was missed |

T19 and T27-T29 (live checks and rollout) are pending and covered by neither verdict.

---

## Validation: OPW-12 - FAIL ❌

**Date**: 2026-12-28
**Spec**: `.specs/features/opportunity-watch/spec.md`
**Diff range**: `0c9212d..cd972dc` (`938a449` is an unrelated bot data commit)
**Verifier**: independent sub-agent (author ≠ verifier)

The redirect flow works on its main paths. The code meets 11 of the 13 in-scope ACs. Two ACs are violated on paths the tests do not cover, and two others are met by the code but have an incomplete test. 9 of 13 are both met and fully asserted.

### Ranked gaps

| # | Kind | AC | Where | Problem |
| --- | --- | --- | --- | --- |
| 1 | Code bug (Major, predates this diff) | P1-AC7 | `src/opportunity_watch/validate.py:95-96` | If Jev fails and the free fallback answers with `"content": null`, `content.strip()` raises `AttributeError`, which is not in the `except` list. The whole run aborts instead of excluding one candidate: README and `seen.json` are not updated. Reproduced with a direct and a redirect result. No evidence that it has happened live |
| 2 | Code bug (Minor) | P1-AC30 | `src/opportunity_watch/run.py:48-49`, `:88-92` | Two redirects with different titles resolve to one real URL, and its classification fails. The second redirect is excluded with no failure record, so its title is never reported. Reproduced: `excluded=2 failures=1`, second title absent from the alert. `tests/test_run.py:501` asserts one record, but its three results share one title, which hides the problem |
| 3 | Test gap | P1-AC21 | `src/opportunity_watch/run.py:103` | Mutant R02 survives: no test shows that an excluded *direct* result still lets the run count misses. The code is correct (probe passed) |
| 4 | Test gap | P1-AC24 | `src/opportunity_watch/state.py:39` | Mutant T06 survives: tests compare redirect ids only with each other, so SHA-256 is not asserted |
| 5 | Spec-precision gap | P1-AC27 | `src/opportunity_watch/resolve.py:37` | "Link" is not defined. The code sees only double-quoted, lowercase `href`. A page with a second site link in single quotes is accepted (reproduced), although it has two links |
| 6 | Spec-precision gap | P1-AC24 | `src/opportunity_watch/state.py:36-39` | The separator between the hashed fields is not specified, so no exact hash can be derived from the spec alone |
| 7 | Spec-precision gap | P1-AC21 / AC32 | `src/opportunity_watch/run.py:126` | The spec does not say whether a query with discarded results "completed without error". The code treats it as failed, so the run counts no miss (the cautious reading) |

### Spec-anchored acceptance criteria

| AC | Spec-defined outcome | `file:line` + assertion | Status |
| --- | --- | --- | --- |
| P1-AC7 (amended) | Fallback fails, times out or gives no usable verdict: excluded, logged, not stored, retried | `tests/test_run.py:274-278` - `stored(1).id not in world.seen()`, `"type: validation (excluded)"`, `"excluded=1"`; retry `:283`; `tests/test_validate.py` `test_fallback_failures_raise_validation_failed` has no null-content case | ❌ Code bug (gap 1) |
| P1-AC8 (amended) | SHA-256 of the normalized URL, except redirects | `tests/test_state.py:70-71` - `opportunity_id(...) == sha256(...).hexdigest()`; `tests/test_run.py:371` - redirect stored under `rid(1)` | ✅ |
| P1-AC21 (amended) | Misses count only without failed queries and without excluded redirects | `tests/test_run.py:228` - `miss_count == 2` (failed query); `:458` - `miss_count == 2` (excluded redirect, three failing steps); `:242` - `miss_count == 3` (clean run) | ⚠️ Code correct, test gap 3 |
| P1-AC24 | Id = SHA-256 of site, title, snippet; whitespace collapsed, case ignored; URL added only when the snippet is empty | `tests/test_state.py:264` - equal ids for a new token, query, case, whitespace; `:272` - different ids for another site, title, snippet; `:278-279` - empty snippet uses the URL | ⚠️ Code correct, test gap 4, precision gap 6 |
| P1-AC25 | Redirect false positive stored under its id; no Brave request | `tests/test_run.py:371-372` - `{...} == {rid(1): "false_positive"}`, `world.brave_urls == []` | ✅ |
| P1-AC26 | Genuine: request `https://search.brave.com` + URL in the same run | `tests/test_run.py:380` - `world.brave_urls == [resolve.BRAVE_URL + TOKEN]`; `tests/test_resolve.py:61` - `url == "https://search.brave.com/go/v1/AbC-123"` | ✅ |
| P1-AC27 | Exactly one distinct `http(s)` link on the site or a subdomain; else failure | `tests/test_resolve.py:78` - `resolve.resolve(TOKEN, SITE) == expected` (6 cases); `:96-97` - `pytest.raises(resolve.ResolveError)` (7 cases: expired 200, two links, other hosts, lookalikes, 429, timeout) | ✅ with precision gap 5 |
| P1-AC28 | Known real URL: link, count as found, no second classification, verdict and `notified` kept | `tests/test_run.py:430` - `world.jev_urls == [TOKEN]`; `:433-438` - `(verdict, notified, miss_count, redirect_ids) == (verdict, notified, 0, [rid(1)])` | ✅ |
| P1-AC29 | Unknown real URL: classified again; second verdict stored under the real id, real URL, redirect id linked | `tests/test_run.py:381-389` - `jev_urls == [TOKEN, url(1)]`, id and `(url, verdict, notified, redirect_ids)`; `:403-407` - second verdict `false_positive` wins | ✅ |
| P1-AC30 | Resolve or second classification fails: excluded, failure with its title, neither id stored, retried | `tests/test_run.py:457` - only the seeded id stored; `:461-463` - type, `"Edital 1" in alert["body"]`, `"excluded=1 failures=1"`; `:469-470` - retried | ❌ Code bug (gap 2) |
| P1-AC31 | Known redirect id: counted as found; no Jev or Brave | `tests/test_run.py:418-421` - `([], [], [])`, `miss_count == 0`, `last_seen == TODAY` | ✅ |
| P1-AC32 | Other URLs discarded; one search failure per affected query with the count | `tests/test_search.py:79-87` - four URLs kept, one failure `("search", bad)`, `message.startswith("2 result(s) discarded")` | ✅ |
| P2b-AC1 (amended) | One failure report when a query had discards or a redirect was not resolved | `tests/test_run.py:460-461` - `(alert,) = world.emails_to(MAINTAINERS)`, `type: resolve (excluded)`; discards: search failure (`tests/test_search.py:85-87`) uses the path asserted at `tests/test_run.py:230-231`; end-to-end probe passed | ✅ |

### Edge cases about redirect results

- [x] Same opportunity as a direct URL and as redirects: one entry, real URL classified once. `tests/test_run.py:485-490` - `jev_urls == [TOKEN, url(1), NEW_TOKEN]`, both redirect ids linked, `mail["body"].count(url(1)) == 1`; `:498` - `jev_urls.count(url(1)) == 1` when it fails
- [ ] Old `/go/v1/` entries: removed by hand in T27, not checked here. `data/seen.json` still holds 885, of which 2 are genuine and open, so their dead links stay in the README until T27 or until they expire

### Regression check

| AC | `file:line` + assertion | Status |
| --- | --- | --- |
| P1-AC3 | `tests/test_search.py:40` - `[r.title for r in results] == ["Kept"]` | ✅ |
| P1-AC4 | `tests/test_run.py:210` - `world.jev_urls == []` for a stored id | ✅ |
| P1-AC5 | `tests/test_run.py:263-265` - `false_positive`, not in README, no email | ✅ |
| P1-AC9 | `tests/test_state.py:176` - pending is `["new"]` | ✅ |
| P1-AC10 | `tests/test_run.py:180-182`, `tests/test_notify.py:65-69` - one email, `To == SENDER`, recipients only in the envelope | ✅ |
| P1-AC13 | `tests/test_state.py:130-131`, `tests/test_run.py:242-243` | ✅ |
| P1-AC14 | `tests/test_state.py:147-148` - `purged == ["day31"]` | ✅ |
| P1-AC19 | `tests/test_run.py:252-255` - in README and email, one alert | ✅ |
| P1-AC22 | `tests/test_state.py:155-156` - `(0, "2026-10-07", True)`, open; probe: also restored through a linked redirect id | ✅ |
| P1-AC23 | `tests/test_run.py:221`, `:291`, `:346` - `notified` True after a send, False after a failed or skipped one | ✅ |
| AD-001 | `tests/test_run.py:184`, `:296`, `:313` - `assert_no_address(capsys)`; the diff puts no address list in any output | ✅ |

### Discrimination sensor

Each mutant ran the full suite in its own scratch copy. Isolation was proved twice: the copy's `run.__file__` was the scratch path, and an obviously breaking change (`1 / 0` in the copied `resolve.py`) gave 3 collection errors. The unmutated copy passed 134 tests.

| # | File:line | Mutation | Outcome |
| --- | --- | --- | --- |
| R01 | `run.py:126` | Ignore excluded redirects when counting misses | Killed |
| R02 | `run.py:103` | Any excluded result blocks miss counting | **Survived** - real gap 3 |
| R03 | `run.py:82` | No title in resolve failures | Killed |
| R04 | `run.py:63` | No title in validation failures | Killed |
| R05 | `run.py:91` | Do not link the redirect id | Killed |
| R06 | `run.py:88` | Second classification keeps the token URL | Killed |
| R07 | `run.py:65` | Do not remember failed ids | Killed |
| R08 | `run.py:97` | Direct results before redirects | Killed |
| R09 | `run.py:67` | Resolve false positives too | Killed |
| R10 | `run.py:47` | Do not look up entries new in this run | Killed |
| R11 | `run.py:100` | Count the redirect id as found, not its entry | Killed |
| R12 | `run.py:84` | Resolve failure not marked excluded | Killed |
| R13 | `run.py:67-68` | Never resolve | Killed |
| R14 | `run.py:37` | Redirect id from the URL | Killed |
| T01 | `state.py:37-38` | Never add the URL for an empty snippet | Killed |
| T02 | `state.py:37-38` | Always add the URL | Killed |
| T03 | `state.py:36` | Case-sensitive id | Killed |
| T04 | `state.py:36` | Inner whitespace not collapsed | Killed |
| T05 | `state.py:36` | Leave out the site | Killed |
| T06 | `state.py:39` | MD5 instead of SHA-256 | **Survived** - real gap 4 |
| T07 | `state.py:62` | `find` ignores linked ids | Killed |
| T08 | `state.py:66` | `link` adds duplicates | Killed |
| V01 | `resolve.py:40` | Accept several links | Killed |
| V02 | `resolve.py:28` | Accept lookalike hosts | Killed |
| V03 | `resolve.py:28` | Subdomains only | Killed |
| V04 | `resolve.py:34` | Ignore HTTP error status | Killed |
| V05 | `resolve.py:37` | Repeated link not merged | Killed |
| V06 | `resolve.py:37` | HTML entities not decoded | Killed |
| V07 | `resolve.py:38` | No host check | Killed |
| V08 | `resolve.py:37` | `https` links only | Killed |
| Q01 | `search.py:22` | Discard redirects | Killed |
| Q02 | `search.py:46` | Discards not counted | Killed |
| Q03 | `search.py:46-47` | Unusable URLs kept | Killed |
| Q04 | `search.py:58` | Wrong discard count | Killed |
| Q05 | `search.py:22` | Discard `http://` URLs | Killed |

**Sensor depth**: expanded. 35 injected, 33 killed, 2 survived, 0 equivalent.

### Gate and scope

- **Gate**: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`: ruff check clean, 18 files formatted, 134 passed, 0 failed, 0 skipped.
- **Tests**: 88 before (`0c9212d`), 134 after (+46). No assertion was removed or weakened.
- **Tasks**: all "Done when" boxes of T20-T26 are ticked.
- **Code quality**: the diff is small, follows the existing style and stays in scope. One stale comment: `run.py:25` says the summary logs only counts, queries and URLs, but it now also logs result titles.
- **Not checked**: Brave's real page format and token lifetime, OpenRouter, Gmail and the workflow (no live calls). Also read but not tested: `requests.get` follows HTTP redirects, so if Brave ever redirects straight to the real page, `resolve` reads that page's links instead.

### Fix plan

1. **P1-AC7**: treat a non-string `content` as an unusable answer in `_call_free_fallback`. Done when a null-content case raises `ValidationFailed` and a run-level test completes with the candidate excluded.
2. **P1-AC30**: record a failure with its own title for every redirect excluded because its real URL already failed in this run, still classifying that URL once. Done when two redirects with different titles both appear in the alert. The count at `tests/test_run.py:501` must change with it.
3. **P1-AC21**: add a run-level test in which an excluded direct result still counts a miss (kills R02).
4. **P1-AC24**: specify the hashed string, then assert one literal SHA-256 value (kills T06).

---

# OPW-01 to OPW-11 (T1-T18), validated 2026-10-08

The evidence below is unchanged. Its line numbers refer to the files at that time (`b4aa2b5` plus the iteration-2 test changes), and its P1-AC7 result is superseded by OPW-12 gap 1.

**T1-T18 verdict**: PASS ✅ (iteration 2; the fixes were test-only, production code unchanged)

**Date**: 2026-10-08
**Spec**: `.specs/features/opportunity-watch/spec.md`
**Diff range**: `f95e0d4..b4aa2b5` (commits `3b0dd45`..`b4aa2b5`) plus the uncommitted iteration-2 changes to three test files
**Verifier**: independent sub-agent (author ≠ verifier)

The code meets the spec on every path I traced. Iteration 1 returned FAIL because 3 non-equivalent mutants survived and P3-AC1 had no test evidence. Iteration 2 confirms the three test-only fixes. All 21 non-equivalent mutants are now killed.

## Iteration 2 (fix iteration 1 of 3)

- **Changes checked**: `tests/test_run.py` (P3-AC1 log line, `:223-226`), `tests/test_validate.py` (new 0.5 boundary test, `:94-98`), `tests/test_notify.py` (new empty-maintainer warning test, `:137-141`). `git diff -- src config .github` is empty, so no production code changed.
- **Gate**: ruff check passes; ruff format passes (16 files); pytest has 88 passed, 0 failed, 0 skipped (86 + 2 new tests).
- **Sensor**: the full set was re-run in fresh copies (`scratchpad/verifier/<mutant>_it2/`). M06, M13 and M21 are now killed. The other 18 non-equivalent mutants are still killed, and the equivalent M10 still survives as expected.
- **Citations**: test line numbers in this report were renumbered to the current files, because the new tests shifted later lines.

**Live e2e pending.** T19 (the dispatched `workflow_dispatch` run) has not run yet. It is blocked on the user creating the Gmail account and the five secrets. ACs that only a live run can prove are marked "deferred to T19". They are not counted as failed.

---

## Task Completion

| Task | Status | Notes |
| --- | --- | --- |
| T1–T18 | ✅ Done | All "Done when" boxes ticked in `tasks.md`; code and tests present in the diff |
| T19 | ⏳ Pending | Manual e2e; blocked on the user's Gmail account, App Password and secrets |

---

## Gate Check

- **Gate command**: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`
- **Result (iteration 2)**: ruff check: all checks passed. ruff format: 16 files already formatted. pytest: **88 passed, 0 failed, 0 skipped** (0.49s). Iteration 1: 86 passed.
- **Test count before feature**: 0 (new repository)
- **Test count after feature**: 88
- **Delta**: +88
- **Skipped tests**: none
- **Failures**: none

---

## Spec-Anchored Acceptance Criteria

### P1

| AC | Spec-defined outcome | `file:line` + assertion | Result |
| --- | --- | --- | --- |
| P1-AC1 | Cron `0 11 * * *` and `workflow_dispatch`; every configured query runs | `.github/workflows/opportunity-watch.yml:6-7` (static). `tests/test_run.py:176` - `"summary: queries_run=2 ..." in text`; `tests/test_run.py:293` - `[m["to"] for m in world.sent] == [RECIPIENTS, MAINTAINERS]` (Q2 failure proves Q2 also ran) | ✅ PASS (code); cron firing deferred to T19 |
| P1-AC2 | title, URL, source site extracted | `tests/test_search.py:23` - `[(r.title, r.url, r.body, r.source_site, r.query) ...] == [("Edital 12/2026", "https://unila.edu.br/e/12", "PSS", "unila.edu.br", q)]` | ✅ PASS |
| P1-AC3 | Missing title or URL dropped, rest kept | `tests/test_search.py:38` - `[r.title for r in results] == ["Kept"]` | ✅ PASS |
| P1-AC4 | New ids classified; stored ids never re-classified | `tests/test_state.py:101` - `store.diff_new(["g","new","fp"]) == ["new"]`; `tests/test_run.py:200` - `world.jev_urls == []` | ✅ PASS |
| P1-AC5 | False positive excluded from report and email, stored as `false_positive` | `tests/test_state.py:110-111` - `verdict == "false_positive"`, `open_ids(result) == ["g"]`; `tests/test_run.py:253-255` - `verdict == "false_positive"`, `url(1) not in world.readme()`, `emails_to(RECIPIENTS) == []` | ✅ PASS |
| P1-AC6 | Jev failure retries with free-tier only (`openrouter/free`) | `tests/test_validate.py:133` - `call["json"]["model"] == "openrouter/free"`; `tests/test_validate.py:118-121` - HTTP error, timeout, malformed JSON, missing answer each raise `JevCallError` | ✅ PASS |
| P1-AC7 | Both fail: excluded from report and email, logged, not stored | `tests/test_run.py:264-268` - `stored(1).id not in world.seen()`, `url(1) not in world.readme()`, `"type: validation (excluded)" in alert["body"]`, `"excluded=1" in ...out`; retry next run `tests/test_run.py:273` - `verdict == "genuine"` | ✅ PASS |
| P1-AC8 | id = SHA-256 of normalized URL | `tests/test_state.py:59` - `opportunity_id("https://UNILA.edu.br/editais/42/") == sha256(b"https://unila.edu.br/editais/42").hexdigest()`; `tests/test_state.py:42` equivalents share an id | ✅ PASS |
| P1-AC9 | New = genuine, open, not notified | `tests/test_state.py:165` - `[c.id for c in store.pending_notification()] == ["new"]` (excludes fp, stale, notified) | ✅ PASS |
| P1-AC10 | Exactly one email listing only new items; all recipients in Bcc (envelope), To = sender | `tests/test_notify.py:65-69` - `To == SENDER`, `mail["to"] == RECIPIENTS`, no address in headers; `tests/test_notify.py:93` - `body.count("https://") == 2`; `tests/test_run.py:170-172` - one mail, `to == RECIPIENTS` | ✅ PASS |
| P1-AC11 | No new items: no email | `tests/test_run.py:199` - `world.sent == []`; `tests/test_notify.py:101-102` | ✅ PASS |
| P1-AC12 | README section rewritten every run with the full open set | `tests/test_run.py:164` - `url(1) in world.readme() and url(2) in ...`; `tests/test_report.py:51` - exact file text; `tests/test_report.py:45` - empty line text | ✅ PASS |
| P1-AC13 | Removed after 3 consecutive counted misses | `tests/test_state.py:118-120` - open `["a"]` for runs 1-2, `[]` at run 3, `miss_count == 3`; `tests/test_run.py:232-233` | ✅ PASS |
| P1-AC14 | id kept 30 days after `last_seen`, then purged | `tests/test_state.py:136-137` - `result.purged == ["day31"]`, `set(store.opportunities) == {"day30"}` | ✅ PASS |
| P1-AC15 | Commit `seen.json` and README when either changed | `.github/workflows/opportunity-watch.yml:42-48` (static: `git add`, `git diff --cached --quiet` guard, commit, push); `tests/test_report.py:59-60` - unchanged input returns `False`, bytes equal; `src/opportunity_watch/state.py:80` sorted save | ⏳ Deferred to T19 (real commit/push); static path correct |
| P1-AC16 | Email failure logged; report still published (exit 0) | `tests/test_run.py:280-282` - `run.main() == 0`, `notified is False`, `url(1) in world.readme()` | ✅ PASS |
| P1-AC17 | Concurrency group | `.github/workflows/opportunity-watch.yml:9-11` - `group: opportunity-watch`, `cancel-in-progress: false` (static; no test) | ⏳ Deferred to T19; static evidence only |
| P1-AC18 | Summary: queries, candidates, validated, new, errors | `tests/test_run.py:175-176` - `"summary: queries_run=2 candidates_found=2 validated=2 new=2 excluded=0 failures=0" in text` | ✅ PASS |
| P1-AC19 | Jev fails, fallback succeeds: candidate kept, failure recorded, maintainer email fires | `tests/test_validate.py:192-196` - `(verdict, method) == (verdict, "free_fallback")`, `[(type,target,excluded)] == [("validation", url, False)]`; `tests/test_run.py:242-245` - in README, in recipient email, one alert with `target: {url(1)}` | ✅ PASS |
| P1-AC20 | Exact question text; affirmative = genuine (design: below 0.5 is a false positive, so 0.5 is genuine) | `tests/test_validate.py:81` - `question["instructions"] == P1_AC20_QUESTION`; `tests/test_validate.py:94-98` - `_call_jev(...) == JevAnswer(genuine=True, probability=0.5)`; `tests/test_validate.py:89-91`, `:103-105` - 0.51 genuine, 0.49 false positive | ✅ PASS (iteration 2; the spec's "affirmative" is made precise by the design threshold) |
| P1-AC21 | Run with a failed query does not count a miss | `tests/test_state.py:126` - `miss_count == 2`; `tests/test_run.py:218-219` - `miss_count == 2`, still in README | ✅ PASS |
| P1-AC22 | Reappearing retained id restored, not re-classified, not re-notified | `tests/test_state.py:144-145` - `(miss_count, last_seen, notified) == (0, "2026-10-07", True)`, open; `tests/test_run.py:199-200` - no email, `jev_urls == []` | ✅ PASS |
| P1-AC23 | `notified` set only after a successful send; failed or skipped stays pending | `tests/test_run.py:166-169` - both `("genuine", True)`; `tests/test_run.py:281` - `notified is False` after send failure; `tests/test_run.py:336` - `notified is False` with empty list | ✅ PASS |

### P2a

| AC | Spec-defined outcome | `file:line` + assertion | Result |
| --- | --- | --- | --- |
| P2a-AC1 | Queries read from version-controlled config | `tests/test_config.py:41` - `load_queries(...) == ['site:a.br "x"', "site:b.br y"]`; `tests/test_config.py:64-65` - shipped file has 8 `site:` queries | ✅ PASS |
| P2a-AC2 | Recipient list from a secret, not a file | `tests/test_config.py:30` - `load_address_list("OPPORTUNITY_RECIPIENTS") == ["a@example.com", "b@example.com"]`; workflow `:33` maps the secret | ✅ PASS |
| P2a-AC3 | New query picked up with no code change | `tests/test_run.py:54` writes the queries file, `:176` - `queries_run=2` comes from the file | ✅ PASS (live check deferred to T19) |

### P2b

| AC | Spec-defined outcome | `file:line` + assertion | Result |
| --- | --- | --- | --- |
| P2b-AC1 | One failure report per run with any failure (search, degraded, excluded, email) | `tests/test_run.py:220` (search), `:244` (degraded), `:266` (excluded), `:283-285` (email) - each `(alert,) = world.emails_to(MAINTAINERS)` plus the type in the body | ✅ PASS |
| P2b-AC2 | Zero failures: no report | `tests/test_run.py:173` - `world.emails_to(MAINTAINERS) == []`; `tests/test_notify.py:133-134` | ✅ PASS |
| P2b-AC3 | Lists type, target, error per failure | `tests/test_notify.py:119-122` - `type:`, `target:`, `error:` lines for each failure | ✅ PASS |
| P2b-AC4 | Maintainer list from its own newline-separated secret | `tests/test_config.py:35`; `tests/test_run.py:64` (`MAINTAINER_ALERTS` separate from recipients), `:293` distinct envelopes | ✅ PASS |
| P2b-AC5 | Both due: two separate emails | `tests/test_run.py:293` - `[m["to"] for m in world.sent] == [RECIPIENTS, MAINTAINERS]` | ✅ PASS |
| P2b-AC6 | Crash after secrets: one best-effort report, then non-zero exit | `tests/test_run.py:299-304` - `pytest.raises(ReportError)`, one alert with `"type: unexpected"` and `"ReportError"`, `"partial summary: ..."` | ✅ PASS |
| P2b-AC7 | Crash before secrets: no report attempt | `tests/test_run.py:310-313` - `ConfigError` raised, `world.sent == []`; `tests/test_run.py:327-328` - subprocess `returncode == 1` | ✅ PASS |
| P2b-AC8 | Failure report in Bcc, To = sender | `tests/test_notify.py:123` - `To == SENDER`; `tests/test_run.py:220` - envelope `== MAINTAINERS`; shared `_send` path covered by `tests/test_notify.py:65-69` | ✅ PASS |

### P3

| AC | Spec-defined outcome | `file:line` + assertion | Result |
| --- | --- | --- | --- |
| P3-AC1 | Log the failing step, target and error to the run log; email target is a count | `tests/test_run.py:223-226` - `f"failure: type=search excluded=False target={Q1} error=RatelimitException: 202 Ratelimit" in out`; email target as a count: `tests/test_notify.py:149` - `target == "new-opportunity email to 2 recipient(s)"` | ✅ PASS (iteration 2) |
| P3-AC2 | Summary printed even when steps failed | `tests/test_run.py:304` - `"partial summary: queries_run=2 candidates_found=1" in text`; `tests/test_run.py:268` - `"excluded=1"` on a failed-candidate run | ✅ PASS |

### AD-001 (no raw address in logs)

| Check | `file:line` + assertion | Result |
| --- | --- | --- |
| No address in SMTP error text | `tests/test_notify.py:77` - `str(exc.value) == "SMTPRecipientsRefused"`, `:78` `__cause__ is None`, `:80` no address in output | ✅ PASS |
| No address in returned failure or output | `tests/test_notify.py:155` | ✅ PASS |
| No address in run stdout/stderr (clean, email-failure, crash runs) | `tests/test_run.py:174`, `:286`, `:303` - `assert_no_address(capsys)` | ✅ PASS |
| Public Actions log | Workflow never echoes secrets (`.github/workflows/opportunity-watch.yml:29-36`) | ⏳ Deferred to T19 (live log) |

**Status**: 34 of 36 ACs covered with a matching asserted value. 0 gaps. 0 open spec-precision gaps. P1-AC15 and P1-AC17 have static evidence only and are deferred to T19.

---

## Edge Cases

- [x] Zero results is not an error: `tests/test_search.py:54` - `run_searches([q]) == ([], [])`
- [x] Same URL from two queries deduped before validation: `tests/test_run.py:192` - `seen_snippets == ["snippet 1"]` (classified once)
- [x] First-ever run, no `seen.json`: `tests/test_state.py:67-68`
- [x] Backend error for one query: logged, skipped, others continue: `tests/test_search.py:46-48`
- [x] Empty recipient secret: README updated, no email, warning, items stay pending: `tests/test_run.py:335-338`
- [x] Empty maintainer secret: skip asserted (`tests/test_notify.py:133-134`); warning asserted at `tests/test_notify.py:140` - `"warning: maintainer list is empty; failure report with 1 items skipped" in out`, plus `assert_no_address(out)` (iteration 2)
- [x] Git push fails after emails sent: accepted duplicate; follows from `seen.json` only being persisted by the commit step (design, deferred to T19)
- [x] Crash before secrets: `tests/test_run.py:310-313`, `:327`
- [x] Crash after secrets: `tests/test_run.py:299-304`

---

## Discrimination Sensor

Run in isolated copies under the session scratchpad (`.../scratchpad/verifier/<mutant>/`, copying `src tests config pyproject.toml uv.lock README.md`). Each copy ran `uv run pytest -q -x`. The baseline copy passed 86/86.

| # | File | Mutation | Result |
| --- | --- | --- | --- |
| M01 | `state.py:58` | `elif count_misses:` → `else:` (ignore P1-AC21 flag) | ✅ Killed |
| M02 | `state.py:39` | `miss_count < 3` → `<= 3` (stale off-by-one) | ✅ Killed |
| M03 | `state.py:63` | purge `> 30` → `>= 30` | ✅ Killed |
| M04 | `state.py:54` | `setdefault` → overwrite stored verdict/notified | ✅ Killed |
| M05 | `validate.py:123` | degraded fallback returns no `FailureRecord` (P1-AC19) | ✅ Killed |
| M06 | `validate.py:83` | `probability >= 0.5` → `> 0.5` | ✅ Killed in iteration 2 (iteration 1: survived) |
| M07 | `notify.py:22` | add a `Bcc:` header with all recipients (AD-001 / P1-AC10) | ✅ Killed |
| M08 | `notify.py:31` | `SendError` carries `str(e)` (address leak) | ✅ Killed |
| M09 | `run.py:72` | mark notified even when the send was skipped | ✅ Killed |
| M10 | `run.py:69` | extra `save` before the send (original post-send save kept) | ⚪ Equivalent (final file identical) |
| M10b | `run.py:69-75` | `save` only before the send (true reorder) | ✅ Killed |
| M11 | `run.py:102` | no failure report on unexpected exception | ✅ Killed |
| M12 | `run.py:104` | swallow the exception and return 0 | ✅ Killed |
| M13 | `run.py:17-18` | drop the per-failure log lines (P3-AC1) | ✅ Killed in iteration 2 (iteration 1: survived) |
| M14 | `report.py:36` | drop the text after the END marker | ✅ Killed |
| M15 | `search.py:37` | `continue` → `break` after a failed query | ✅ Killed |
| M16 | `run.py:64` | always count misses (P1-AC21) | ✅ Killed |
| M17 | `run.py:69` | email the whole open set instead of pending | ✅ Killed |
| M18 | `run.py:77` | failure report only when something was excluded | ✅ Killed |
| M19 | `validate.py:13` | fallback model `openrouter/auto` (paid risk) | ✅ Killed |
| M20 | `run.py:58` | store a candidate whose validation failed | ✅ Killed |
| M21 | `notify.py:67` | drop the empty-maintainer-list warning | ✅ Killed in iteration 2 (iteration 1: survived) |

**Sensor depth**: expanded (22 mutants; data-integrity and AD-001 paths).
**T1-T18 sensor outcome**: iteration 2: 21 killed, 0 survived, 1 equivalent (M10) → PASS ✅. Iteration 1 was 18 killed, 3 survived.

**Real-tree isolation (iteration 2)**: before the sensor, `git status --porcelain` showed `M` on the three fixed test files and `??` on `validation.md` and `latest_session.md`. Afterwards it showed the same entries plus ` M CLAUDE.md`. That `CLAUDE.md` edit was made outside the sensor while it was running. It updates the "Status" and "Spec tooling" docs and applies the iteration-1 finding that `validate_state.py` must run from the repo root. The sensor only writes under the scratchpad. `git status -- src tests config .github README.md pyproject.toml uv.lock` showed only the three fixed test files, so the code under test was unchanged.

**Real-tree isolation (iteration 1)**: `git status --porcelain` before the sensor: `?? latest_session.md`. After: `?? latest_session.md` (identical; `diff` returned no output). No `git stash` was used.

---

## Correctness Review (beyond the tests)

No production bug found. Paths checked:

- Ordering: `mark_notified` runs only after a successful send, then `save` (`run.py:69-75`). Correct for P1-AC23.
- Failure boundary: secrets load outside the `try` (`run.py:85-86`); everything else is inside it; the exception is re-raised for a non-zero exit (`run.py:104`).
- Stale and purge: misses count only on clean runs; purge after more than 30 days since `last_seen`; false positives keep a refreshed `last_seen` while they still appear, so they are not re-classified.
- Workflow: commit only if `git diff --cached --quiet` reports changes. The commit step is skipped when the script exits non-zero, which is correct. Action tags `actions/checkout@v7` and `astral-sh/setup-uv@v10.2.0` exist (checked with `gh api`).

Low-risk notes (no fix required for v1):

1. AD-001 residual: an unexpected exception's text is printed and emailed as is (`run.py:97`), and Python prints the traceback. Today nothing on that path puts an address in an exception message (SMTP errors are reduced to the type name). A future change that does would leak it.
2. `report._escape` escapes only `[` and `]`. A URL containing `)` or a space would break that Markdown link in the README. This is cosmetic.
3. The `~typesafe/jev-latest` alias may be rejected by the Decisions API (design Risks). T19 will show this; the fix is the `JEV_MODEL` variable.

---

## Code Quality

| Principle | Status |
| --- | --- |
| Minimum code | ✅ |
| Surgical changes | ✅ |
| No scope creep | ✅ |
| Matches patterns | ✅ |
| Spec-anchored outcome check | ✅ |
| Per-layer coverage (domain 1:1 ACs; orchestrator happy + edge + error) | ✅ |
| Every test maps to an AC, edge case or Done-when | ✅ |
| Documented guidelines followed: `CLAUDE.md`, `.specs/STATE.md` (AD-001) | ✅ |

---

## Fix Plans

All three fixes were applied in iteration 2 and verified (their mutants are now killed).

### Fix 1: Assert the per-failure log line (P3-AC1) - Major - ✅ Done (iteration 2)

- **Root cause**: no test reads the `failure: type=... target=... error=...` line from `run._print_summary`.
- **Fix task**: in `tests/test_run.py::test_query_failure_sends_report_and_counts_no_miss` (or a new test), capture stdout and assert `f"failure: type=search excluded=False target={Q1} error=RatelimitException: 202 Ratelimit"` is in it.
- **Done when**: mutant M13 is killed.

### Fix 2: Pin the Jev threshold boundary (P1-AC20 / design threshold) - Minor - ✅ Done (iteration 2)

- **Fix task**: add `jev_reply(0.5)` → `JevAnswer(genuine=True, probability=0.5)` to `tests/test_validate.py`.
- **Done when**: mutant M06 is killed.

### Fix 3: Assert the empty-maintainer warning (edge case) - Minor - ✅ Done (iteration 2)

- **Fix task**: in `tests/test_notify.py::test_failure_report_skips_without_failures_or_maintainers` (empty-list case) or a run-level test with `MAINTAINER_ALERTS=""`, assert `"warning: maintainer list is empty"` is in stdout.
- **Done when**: mutant M21 is killed.

---

## Requirement Traceability Update

| Requirement | New status |
| --- | --- |
| OPW-01, 02, 03, 04, 05, 08, 09, 10 | Verified (unit and integration); live check pending T19 |
| OPW-06 (P1-AC14, AC15) | AC14 verified; AC15 deferred to T19 |
| OPW-07 (P1-AC17, AC18) | AC18 verified; AC17 deferred to T19 |
| OPW-11 (P3) | Verified (iteration 2) |

---

## Summary (T1-T18)

**Overall**: ✅ Ready for T19. All code-level checks pass. Live e2e is still pending.

**Spec-anchored check**: 34/36 ACs matched spec outcome. 0 gaps. 2 deferred to T19 (P1-AC15, P1-AC17).
**Sensor**: 21/21 non-equivalent mutants killed (1 equivalent).
**Gate**: 88 passed, 0 failed.

**Next steps**: the user commits the three test changes, then runs T19.
