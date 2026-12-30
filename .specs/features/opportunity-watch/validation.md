# Opportunity Watch Validation

**Verdict**: PASS ✅ (OPW-13 code, T30, T31, T33, 2026-12-30, round 2; OPW-12 code, T20-T26, 2026-12-28, given by a limited extra check that the user approved after the 3-iteration limit, not by a fourth full review)

| Scope | Diff range | Date | Verdict |
| --- | --- | --- | --- |
| OPW-13 (issue #2): P1-AC33, amended P1-AC20 and P1-AC4 (T30, T31, T33) | `3dcf2ff..a6fda8e` + uncommitted T33 working tree | 2026-12-30 | PASS ✅ (round 2 of 3; round 1 failed with 4 surviving mutants, closed by T33) - see the next section |
| OPW-12: P1-AC24 to AC32, amended P1-AC7, AC8, AC21 and P2b-AC1 (T20-T26) | `0c9212d..f38ade1` | 2026-12-28 | PASS ✅ (limited extra check) - see the next section. Full iterations 1 (`0c9212d..cd972dc`), 2 (`0c9212d..705adf1`) and 3 (`0c9212d..1c75ac5`) all failed |
| OPW-01 to OPW-11 (T1-T18) | `f95e0d4..b4aa2b5` | 2026-10-08 | Passed then, on the spec of that date. **Its P1-AC7 result is superseded**: OPW-12 iteration 1 gap 1 was already in that code and was missed (fixed in `705adf1`) |

T19 and T27-T29 (live checks and rollout) are pending and covered by no verdict. T32 (live Jev probe) ran on 2026-12-30 and left a known gap, see "Live Jev probe (T32)" below.

---

## Validation: OPW-13 - PASS ✅

**Check**: round 2 of 3 (re-verification after T33)
**Date**: 2026-12-30
**Spec**: `.specs/features/opportunity-watch/spec.md` (OPW-13: P1-AC33 with the clarified wording, amended P1-AC20, P1-AC4 exception)
**Diff range**: `3dcf2ff..a6fda8e` (T30 + T31, committed) plus the uncommitted working tree for T33 (`src/opportunity_watch/validate.py`, `tests/test_validate.py`, `spec.md`, `design.md`, `tasks.md`). Line numbers below refer to that working tree. `README.md` and `data/seen.json` changes are a manual data edit, out of scope
**Verifier**: independent sub-agent (author ≠ verifier), coverage derived again from the spec and the diff

All four round-1 gaps are closed. The code gives the spec-defined outcome on every in-scope AC, every AC has a `file:line` assertion that targets that outcome, the gate passes, and 26 of 27 mutants are killed. The one survivor (N05) is equivalent: it cannot change behaviour, see the sensor table.

### Task completion

| Task | Status | Notes |
| --- | --- | --- |
| T30 | ✅ Done (`a6fda8e`) | Year filter in `classify`, `year_filter` method, run date from `run.py` |
| T31 | ✅ Done (`a6fda8e`) | Question with run date in Jev and fallback |
| T33 | ✅ Done (uncommitted) | Redirect token left out of the filter; 5 new "goes to Jev" cases; P1-AC33 wording clarified. Commit pending, by the user |
| T32 | ✅ Done, with a known gap | Live Jev probe, run by the author. Not covered by this verdict |

### Spec-anchored acceptance criteria

| Criterion | Spec-defined outcome | `file:line` + assertion | Result |
| --- | --- | --- | --- |
| P1-AC33, past year in title | `false_positive`, method `year_filter`, no Jev or fallback call | `tests/test_validate.py:227,232-241` - `(verdict, confidence, method, error) == ("false_positive", None, "year_filter", None)`, `failures == []`, `posts[0] == []` | ✅ PASS |
| P1-AC33, past year in URL only | same | `tests/test_validate.py:228,232-241` - same assertions; `CANDIDATE.title` (`:14`) has no year | ✅ PASS |
| P1-AC33, latest year across title and URL together | `Edital PSS 2026` with `/2019/` in the URL goes to Jev; `2025/2026` goes to Jev | `tests/test_validate.py:247,253-256,270-274` - `("genuine", "jev", [])` and exactly one call to `DECISIONS_URL` | ✅ PASS (kills M12) |
| P1-AC33, not adjacent to another digit | `120231`, `12023`, `20231` are not years | `tests/test_validate.py:248,250,251,270-274` - same | ✅ PASS (kills M06, M07, M08) |
| P1-AC33, range 2000-2099 | `1999` is not a year | `tests/test_validate.py:252,270-274` - same | ✅ PASS (kills M11) |
| P1-AC33, redirect result's URL left out | `/go/v1/aB2019cD` goes to Jev | `tests/test_validate.py:257,270-274` - same; code `src/opportunity_watch/validate.py:127-129` | ✅ PASS (kills N01, N02, N04) |
| P1-AC33, redirect result's title still counts; no Brave request; stored under P1-AC5 | `seen.json` holds the redirect id with `false_positive`; no Jev, no Brave, no email | `tests/test_run.py:376-380` - `{rid(2023): "false_positive"}`, `(jev_urls, brave_urls, sent) == ([], [], [])`; title `Edital 2023` (`:359`) | ✅ PASS (kills N03, M13) |
| P1-AC33, 90-day grace boundary | 2026 kept on 2027-03-31, dropped on 2027-04-01 | `tests/test_validate.py:220-221,249,270-274` kept; `:277-281` - `("false_positive", "year_filter")`, `posts[0] == []` | ✅ PASS (kills M01-M04) |
| P1-AC33, no year | goes to Jev | `tests/test_validate.py:14` (`CANDIDATE` has no year) used by the Jev tests, e.g. `test_classify_jev_genuine` | ✅ PASS (kills N06) |
| P1-AC20, exact question with run date, Jev | `instructions` equals the spec text ending `A data de hoje é 2026-12-30.` | `tests/test_validate.py:28-34,89` - `question["instructions"] == P1_AC20_QUESTION` | ✅ PASS |
| P1-AC20, same question in the free fallback | prompt contains the exact text | `tests/test_validate.py:142` - `P1_AC20_QUESTION in ...["content"]` | ✅ PASS |
| P1-AC20, run date is the Brasília date of the run | `run.py` passes its `today` | `src/opportunity_watch/run.py:119,64`; killed by M21 via `tests/test_run.py:376-380` | ✅ PASS |
| P1-AC4 exception | a year-filtered candidate is not sent to Jev; an already-seen id is not classified again | `tests/test_validate.py:241,281` (`posts[0] == []`); filter runs only for unknown ids: `src/opportunity_watch/run.py:50-52` before `:64` | ✅ PASS |

Implementation: `src/opportunity_watch/validate.py:20-21` (`YEAR_GRACE_DAYS = 90`, `(?<!\d)20\d{2}(?!\d)`), `:126-130` (`_has_past_year`, redirect URL left out via `resolve.is_redirect`), `:136-137` (filter before any call), `:28,71-72,82,100` (question).

**Edge cases**: a genuine redirect whose resolved real URL holds a past year is judged by the filter on the second classification (`run.py:88` → `classify`), which fits "the second verdict counts". Traced, not tested; the spec does not name this case.

### Discrimination sensor

Scratch copy outside the repo (`rsync` without `.git`/`.venv`, `/tmp/claude-1000/s/272837452502/scratchpad/verifier2`), one mutant at a time, `uv run pytest -q -x`. Unmutated copy: 160 passed. Scratch deleted afterwards; `git status --porcelain` of the real tree equals its pre-sensor baseline.

| # | Where | Mutation | Killed? |
| --- | --- | --- | --- |
| M01 | `validate.py:130` | `<` → `<=` | ✅ |
| M02 | `validate.py:130` | grace dropped (`today.year`) | ✅ |
| M03 | `validate.py:20` | grace 89 days | ✅ |
| M04 | `validate.py:20` | grace 91 days | ✅ |
| M05 | `validate.py:130` | `min` instead of `max` | ✅ |
| M06 | `validate.py:21` | both lookarounds dropped | ✅ |
| M07 | `validate.py:21` | lookbehind dropped (survived in round 1) | ✅ |
| M08 | `validate.py:21` | lookahead dropped (survived in round 1) | ✅ |
| M09 | `validate.py:129` | title only | ✅ |
| M10 | `validate.py:129` | URL only | ✅ |
| M11 | `validate.py:21` | also matches `19\d{2}` (survived in round 1) | ✅ |
| M12 | `validate.py:129-130` | each field judged on its own (survived in round 1) | ✅ |
| M13 | `validate.py:136` | filter skipped for `/go/v1/` results | ✅ |
| M14 | `validate.py:136` | filter removed | ✅ |
| M15 | `validate.py:137` | filter returns `genuine` | ✅ |
| M16 | `validate.py:137` | filter method `jev` | ✅ |
| M17 | `validate.py:28` | date dropped from the question | ✅ |
| M18 | `validate.py:100` | fallback prompt without date | ✅ |
| M19 | `validate.py:82` | Jev instructions without date | ✅ |
| M20 | `validate.py:72` | date one day off | ✅ |
| M21 | `run.py:64` | `classify` gets `today.replace(year=2020)` | ✅ |
| N01 | `validate.py:128` | redirect URL not left out (T33 reverted) | ✅ |
| N02 | `validate.py:128` | `is_redirect` check inverted | ✅ |
| N03 | `validate.py:129` | redirect title also left out | ✅ |
| N04 | `validate.py:128` | redirect detection broken (never matches) | ✅ |
| N05 | `validate.py:129` | space between title and URL removed | ❌ Survived, **equivalent**: a URL always starts with `http` or `/go/v1/` (P1-AC32) and a redirect URL is replaced by `""`, so no digit can join the title's last digit |
| N06 | `validate.py:130` | `bool(years) and` → `or` | ✅ |

**Sensor depth**: lightweight+ (27 mutants). **Sensor outcome**: 26/27 killed, 1 equivalent survivor - PASS ✅.

### Gate

- `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`: clean, 18 files formatted, **160 passed**, 0 failed, 0 skipped.
- Test count: 148 before (`3dcf2ff`) → 155 (`a6fda8e`) → 160 (+5 T33 cases in `tests/test_validate.py:250-257`). No test removed or weakened.
- Spec: `validate_spec.py` 0 errors, 0 warnings.

### Code quality

T33 is two lines plus one `why:` comment, reusing `resolve.is_redirect`. Tests map to P1-AC33 clauses. No address logged (AD-001 untouched). ✅

### Gaps (none blocking)

1. **Low, note only** - the resolved-URL edge case above is traced, not tested.
2. **Known gap** - no call known to be open has been judged with the new question (T32 below).
3. **Pending** - the T33 commit, by the user.

### Live Jev probe (T32)

Run locally by the author on 2026-12-30 with the user's approval, through `validate._call_jev` with an empty snippet (the original snippets are not stored). Genuine means 0.5 or more.

| Input | Question | Probability | Verdict |
| --- | --- | --- | --- |
| 2023 example, real URL `.../234-2023` (year filter bypassed) | new | 0.01 | false positive |
| 2023 example, `-2023` removed from the URL | new | 0.08 | false positive |
| UNILA Ciência da Computação call listed in the README | new | 0.11 | false positive |
| Same UNILA call | old | 0.31 | false positive |

- `_has_past_year` returned `True` for the 2023 example, so a real run drops it before any call.
- The UNILA call turned out to be closed (user, 2026-12-30), so rejecting it was right, but it cannot serve as the open-call example the task wanted.
- **Known gap**: with no snippet, the old question rejected the UNILA call too, so these numbers do not predict live verdicts. The new question scored it lower (0.31 to 0.11). An open call with no date evidence may be rejected, and a rejection is permanent. Check the new `false_positive` entries of the next runs.

### Round 1 (history, superseded)

`3dcf2ff..a6fda8e`, 2026-12-30: not passed. 17/21 mutants killed; survivors M07, M08 (one-sided digit adjacency), M11 (1999 matched) and M12 (fields judged one by one, then a spec-precision gap), plus a note that a random `/go/v1/` token could hold a past year. All five closed by T33.

---

## Validation: OPW-12 - PASS ✅

**Check**: limited extra check after iteration 3 of 3, approved by the user
**Date**: 2026-12-28
**Spec**: `.specs/features/opportunity-watch/spec.md`
**Diff range**: `0c9212d..f38ade1`; new in this check: `f38ade1`
**Verifier**: independent sub-agent (author ≠ verifier)

All three full iterations failed. After that limit, the user approved one more check, limited to iteration 3 gaps 1 to 5. Those five gaps are closed, no earlier kill was lost and the gate passes.

**What this verdict rests on**: `git diff 1c75ac5 f38ade1` has no change under `src/` or `config/`, so iteration 3's findings about the code still hold and were not derived again. No new mutants were designed. Iterations 2 and 3 each found new test gaps with new mutants, so another full round could find more.

### Status of iteration 3 gaps 1 to 5

Each mutant is killed by exactly one test, and the other 147 pass.

| # | AC | Test: `file:line` + assertion | Why the mutant fails | Status |
| --- | --- | --- | --- | --- |
| 1 | P1-AC21 | `tests/test_run.py:531` - `miss_count == 2` (unchanged) with an excluded redirect and an excluded direct result | N10: `3 == 2`, the run counted a miss | ✅ Closed |
| 2 | P1-AC30 | `tests/test_resolve.py:94`, asserted at `:111-112` - a refused connection raises `ResolveError` | N01: the raw `ConnectionError` escapes from `resolve`. `run.py:80` turns only `ResolveError` into an exclusion (N27 covers that part) | ✅ Closed |
| 3 | P1-AC27 | `tests/test_run.py:538-540` - nothing stored, and the only email is a `resolve (excluded)` alert | N18: the link on the other site was stored and emailed | ✅ Closed |
| 4 | P1-AC24 | `tests/test_state.py:291` - literal SHA-256 of site, title, empty snippet and URL, joined by line breaks | N40: a different hash | ✅ Closed |
| 5 | P1-AC32 | `tests/test_search.py:66`, asserted at `:80-88` - the `httpx://` result is dropped and counted | N33: `httpx://unila.edu.br/4` was kept | ✅ Closed |

**Changed count in `tests/test_search.py:88`**: 2 became 3 because the input gained one URL. `/go/v2/`, `ftp://` and `httpx://` all start with none of the three prefixes that P1-AC32 allows. The exact list of kept URLs is still asserted, so nothing was weakened. `f38ade1` changes no other existing assertion.

With these tests, the ⚠️ marks for P1-AC21, AC24, AC30 and AC32 in the iteration 3 table are resolved. P1-AC27 keeps only the two format limits below.

### Discrimination sensor

The iteration 3 mutants ran again with the new tests, each in its own copy and with the import path checked. The unmutated copy passed 148 tests.

| Set | Injected | Killed | Survived |
| --- | --- | --- | --- |
| Iteration 3 set, counted as before | 79 | 77 (72 before, plus N01, N10, N18, N33 and N40) | 2: F10 and F11 |

F10 and F11 (`src/opportunity_watch/run.py:86`) change the type or the target URL of a repeated failure. The spec defines neither value, so they do not block. Not counted, as before: two equivalent mutants (D03 and N19, which survive) and one duplicate.

### Gate and scope

- **Gate**: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`: ruff check clean, 18 files formatted, 148 passed, 0 failed, 0 skipped. Iteration 3 had 144.
- **Isolation**: `git status --porcelain` was empty before and after the sensor, before this report was written.

### Known limits and open items

| Item | Where | Status |
| --- | --- | --- |
| A malformed direct URL, such as `https://[broken`, aborts the whole run | `src/opportunity_watch/run.py:115` | **Known open bug**. It predates OPW-12 and is deferred to its own issue |
| A single link with a line break inside it is published with the break | `src/opportunity_watch/resolve.py:44` | Iteration 3 gap 6 (Low); not in the spec |
| `HREF="..."` and `href = "..."` are not seen as links | `src/opportunity_watch/resolve.py:13` | Iteration 3 gap 7 (Low); the spec does not say whether they count |
| F10 and F11 | `src/opportunity_watch/run.py:86` | Values not in the spec |
| T27, T28, T29 (phase 9) and T19 | `tasks.md` | Open. This PASS covers the code of T20-T26, not the rollout |

**Not checked**: new mutants, a new review of the code or of the other ACs, Brave's real page format and token lifetime, OpenRouter, Gmail and the workflow (no live calls).

---

## OPW-12 iteration 3 (history, superseded by the limited extra check)

The findings below are unchanged. Their line numbers refer to `1c75ac5`, and the verdict then was FAIL. Gaps 1 to 5 are now closed.

**Iteration**: 3 of 3 (gaps remain, so the next step is the user's decision)
**Date**: 2026-12-28
**Spec**: `.specs/features/opportunity-watch/spec.md`
**Diff range**: `0c9212d..1c75ac5`; fixes under test: `1c75ac5` (`938a449` and `18bf30d` are out of scope)
**Verifier**: independent sub-agent (author ≠ verifier)

The four iteration 2 gaps sent for fixing are closed, and no blocking code bug was found. The code gives the outcome the spec defines for all 13 in-scope ACs on every path traced, apart from unlikely page formats (gaps 6 and 7). The verdict is still FAIL for one reason: five newly designed mutants that break the spec survive the suite, and the checklist does not allow "done" with those open. Probes confirm that the real code is correct in all five cases, so they need tests only. 8 of 13 ACs are both met and fully asserted.

### Status of the iteration 2 gaps

| # | AC | Status | Evidence |
| --- | --- | --- | --- |
| 1 | P1-AC21 | ✅ Closed | `tests/test_run.py:529-531` - `miss_count == 2` and the discard is in the alert; mutant C01 killed by this test alone |
| 2 | P1-AC29 / AC30 | ✅ Closed | `tests/test_run.py:540-541` - only the second item stored, and published; mutant F13 killed by this test alone |
| 3 | P1-AC27 | ✅ Closed | `tests/test_resolve.py:74`, asserted at `:79`; mutant F17 killed by this case alone |
| 4 | P1-AC27 | ✅ Closed | `src/opportunity_watch/resolve.py:13`; `tests/test_resolve.py:88`, asserted at `:109-110`; removing `re.DOTALL` (D01) is killed by this case alone. Side effect: gap 6 |
| 5 | P2b-AC3 | Left as is | F10 and F11 still survive. The spec does not define those values, so this does not block |
| 6 | none | **Known open bug**, deferred to a separate issue | `src/opportunity_watch/run.py:115` - a direct result such as `https://[broken` still aborts the run with `ValueError`. Reproduced. It predates OPW-12 |

### Ranked gaps

| # | Kind | AC | Where | Problem |
| --- | --- | --- | --- | --- |
| 1 | Test gap | P1-AC21 | `src/opportunity_watch/run.py:103` | Mutant N10 survives: without `redirect_excluded or`, an excluded direct result, handled after the redirects, clears the flag. The run then counts a miss and can drop an open opportunity. No test has an excluded redirect and an excluded direct result in one run |
| 2 | Test gap | P1-AC30 | `src/opportunity_watch/resolve.py:36` | Mutant N01 survives: if only timeouts and HTTP errors were caught, a refused connection to Brave would abort the whole run. The tests cover a timeout and a 429 only |
| 3 | Test gap | P1-AC27 | `src/opportunity_watch/run.py:79` | Mutant N18 survives: no run-level test checks that the result's own site is what `resolve` receives. With a wider site, a link on another host would be published |
| 4 | Test gap | P1-AC24 | `src/opportunity_watch/state.py:38` | Mutant N40 survives: with an empty snippet, the id may be the hash of the URL alone, without site and title. Only the non-empty case has a literal hash |
| 5 | Test gap (Low) | P1-AC32 | `src/opportunity_watch/search.py:22` | Mutant N33 survives: any URL starting with `http`, such as `httpx://`, may be kept. The tests use only `/go/v2/` and `ftp://` |
| 6 | Unspecified detail (Low) | P1-AC27 | `src/opportunity_watch/resolve.py:44` | A single link with a line break inside it is returned with the break. Its id is right (`urlsplit` drops the break), but the README then has a split Markdown link that does not render. `705adf1` failed safely here; `1c75ac5` publishes it, as `cd972dc` did. The spec does not cover it, and there is no evidence that Brave does this |
| 7 | Spec-precision gap (Low) | P1-AC27 | `src/opportunity_watch/resolve.py:13` | `HREF="..."` and `href = "..."` are valid HTML but are not seen. As a second site link, either one is ignored and the first link is accepted. Reproduced; the spec does not say whether these count |

### Spec-anchored acceptance criteria

| AC | Spec-defined outcome | `file:line` + assertion | Status |
| --- | --- | --- | --- |
| P1-AC7 | No usable verdict: excluded, logged, not stored, retried | `tests/test_run.py:274-284` - not stored, not in README, `type: validation (excluded)`, stored on the next run; `:549` - null content; `tests/test_validate.py:161-162` | ✅ |
| P1-AC8 | SHA-256 of the normalized URL, except redirects | `tests/test_state.py:71-72` - literal hash; `tests/test_run.py:371` - redirect stored under `rid(1)` | ✅ |
| P1-AC21 | A miss counts only without failed queries, discards or excluded redirects | `tests/test_run.py:228`, `:458`, `:529` - `miss_count == 2` unchanged; `:242`, `:522` - counted | ⚠️ Code correct, gap 1 |
| P1-AC24 | SHA-256 of site, title, snippet, normalized, joined by line breaks; URL added only if the snippet is empty | `tests/test_state.py:285` - literal hash; `:265`, `:273`, `:279-280` | ⚠️ Code correct, gap 4 |
| P1-AC25 | Redirect false positive stored under its id, no Brave request | `tests/test_run.py:371-372` - `{rid(1): "false_positive"}`, `brave_urls == []` | ✅ |
| P1-AC26 | Request `https://search.brave.com` + URL in the same run | `tests/test_run.py:380`; `tests/test_resolve.py:61` - literal URL | ✅ |
| P1-AC27 | Exactly one distinct quoted `http(s)` link on the source site; else failure | `tests/test_resolve.py:79`, `:115` - expected URL; `:109-110` - `ResolveError`, 9 cases | ⚠️ Gap 3 (tests), gaps 6 and 7 (corners) |
| P1-AC28 | Known real URL: linked, found, no second classification, flags kept | `tests/test_run.py:430-438` - `jev_urls == [TOKEN]`, `(verdict, notified, 0, [rid(1)])` | ✅ |
| P1-AC29 | Unknown real URL: classified again, stored under the real id and URL, linked | `tests/test_run.py:381-389`, `:403-407`, `:540` | ✅ |
| P1-AC30 | Excluded, failure with its title, neither id stored, retried | `tests/test_run.py:457-463`, `:469-470`, `:510-513` | ⚠️ Code correct, gap 2 |
| P1-AC31 | Known redirect id: found, no Jev or Brave | `tests/test_run.py:418-421` | ✅ |
| P1-AC32 | Unusable URL discarded, one failure per query with the count | `tests/test_search.py:79-87` | ⚠️ Code correct, gap 5 |
| P2b-AC1 | One failure report for unresolved redirects and discards | `tests/test_run.py:460-461` - unresolved; `:530-531` - discard, now asserted end to end | ✅ |

**Edge cases**: the same call as direct and redirect results gives one entry, classified once (`tests/test_run.py:485-490`, `:498-501`) ✅. Old `/go/v1/` entries wait for T27: 885 entries remain in `data/seen.json`.

### Regression check

| Area | `file:line` + assertion | Status |
| --- | --- | --- |
| Links accepted before `1c75ac5` | `tests/test_resolve.py:68-73` with `:79` - entities, repeats, malformed neighbour | ✅ |
| Miss counting and removal (P1-AC13) | `tests/test_run.py:242-243` | ✅ |
| Fallback and degraded failure (P1-AC6, AC19) | `tests/test_validate.py:133`, `:192-195`; `tests/test_run.py:252-255` | ✅ |
| Emails (P1-AC10, AC23, P2b-AC5) | `tests/test_run.py:181-183`, `:221`, `:291`, `:303` | ✅ |
| README (P1-AC12), no `/go/v1/` link published | `tests/test_run.py:174`, `:393` | ✅ |
| Crash path (P2b-AC6) and AD-001 | `tests/test_run.py:309-314`, `:184`, `:296` | ✅ |

**New problems from `1c75ac5`**: only gap 6. A value whose closing quote is missing now runs on to the next matching quote, which is also how HTML reads it. A page with 20,000 unclosed links took under 0.01 s.

### Discrimination sensor

Each mutant ran the full suite in its own copy, after checking that `run.__file__` was inside that copy. The unmutated copy passed 144 tests.

| # | File:line | Mutation | Outcome |
| --- | --- | --- | --- |
| C01, F13, F17 | `run.py:126`, `run.py:84`, `resolve.py:13` | Iteration 2 survivors that break the spec | Killed |
| D01 | `resolve.py:13` | Remove `re.DOTALL` | Killed |
| F10, F11 | `run.py:86` | Type / target of the repeated failure (2 mutants) | **Survived** - values not in the spec |
| Re-run | all five modules | The other 39 iteration 2 mutants, including R02 and T06 | Killed |
| N01 | `resolve.py:36` | Catch only `Timeout` and `HTTPError` | **Survived** - gap 2 |
| N02 | `resolve.py:27` | Malformed link aborts | Killed |
| N03, N04 | `resolve.py:29` | Subdomains only / exact host only (2 mutants) | Killed |
| N05 | `resolve.py:34` | Zero timeout | Killed |
| N06 | `resolve.py:10` | Prefix `/go/` | Killed |
| N07 | `resolve.py:13` | `http` links only | Killed |
| N10 | `run.py:103` | Only the last exclusion decides the flag | **Survived** - gap 1 |
| N11, N12 | `run.py:90` | Link always in the new / stored entries (2 mutants) | Killed |
| N13, N14 | `run.py:72`, `:102` | Validated / excluded not counted (2 mutants) | Killed |
| N16 | `run.py:66` | Drop recovered Jev failures | Killed |
| N17 | `run.py:73` | Verdict always genuine | Killed |
| N18 | `run.py:79` | Resolve with a wider site | **Survived** - gap 3 |
| N20 | `run.py:100` | Known redirect not counted as found | Killed |
| N21, N22 | `run.py:115`, `:37` | Merge by URL / content id for direct results (2 mutants) | Killed |
| N23 | `run.py:84` | Known real URL excluded | Killed |
| N24, N25 | `run.py:71`, `:68` | Failed redirect counted as found / failed treated as genuine (2 mutants) | Killed |
| N26, N27 | `run.py:81`, `:80` | Resolve failure not recorded / not caught (2 mutants) | Killed |
| N30, N31, N32, N34 | `search.py:42-58` | Wrong count, wrong query, lost failure, stop at the first discard (4 mutants) | Killed |
| N33 | `search.py:22` | Keep anything starting with `http` | **Survived** - gap 5 |
| N40 | `state.py:38` | Empty snippet: hash the URL alone | **Survived** - gap 4 |
| N41, N43 | `state.py:36-37` | Blank snippet not empty / words joined (2 mutants) | Killed |
| N42 | `state.py:67` | Keep only the last redirect id | Killed |
| N44, N45 | `state.py:78`, `:77` | Always count misses / `last_seen` not updated (2 mutants) | Killed |

**Sensor depth**: expanded. 79 injected, 72 killed, 7 survived (5 break the spec, 2 change values it does not define). Not counted: two equivalent mutants and one duplicate.

### Gate and scope

- **Gate**: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`: ruff check clean, 18 files formatted, 144 passed, 0 failed, 0 skipped.
- **Tests**: 140 at iteration 2, 144 now. `1c75ac5` changed or removed no existing assertion.
- **Code quality**: a one-flag code change plus tests, in scope.
- **Isolation**: `git status --porcelain` was empty before and after the sensor, before this report was written.
- **Still open**: T27, T28 and T29 (phase 9) are not started, on purpose, and are not part of this verdict.
- **Not checked**: Brave's real page format and token lifetime, OpenRouter, Gmail and the workflow (no live calls).

### Fix plan (tests only)

1. **P1-AC21**: seeded entry, one redirect that fails to resolve and one direct result whose classification fails; assert that `miss_count` is unchanged (kills N10).
2. **P1-AC30**: add `requests.ConnectionError` to the cases at `tests/test_resolve.py:84` (kills N01).
3. **P1-AC27**: run-level redirect whose page links only to another `.br` host; assert that nothing is stored (kills N18).
4. **P1-AC24**: literal SHA-256 for an empty snippet (kills N40).
5. **P1-AC32**: add an `httpx://` URL to the test at `tests/test_search.py:59` (kills N33).

The iteration limit is reached. The user decides between adding these tests and accepting the gaps as known test debt.

---

## OPW-12 iteration 2 (history, superseded by iteration 3)

The findings below are unchanged. Their line numbers refer to `705adf1`, and the verdict then was FAIL. Gaps 1 to 4 are now closed.

**Iteration**: 2 of 3
**Date**: 2026-12-28
**Spec**: `.specs/features/opportunity-watch/spec.md`
**Diff range**: `0c9212d..705adf1`; fixes under test: `705adf1` (`938a449` and `18bf30d` are out of scope)
**Verifier**: independent sub-agent (author ≠ verifier)

All seven iteration 1 gaps are closed, and both code bugs are fixed. The verdict is still FAIL because three new mutants that break the spec survive the suite: two sit in lines changed by `705adf1`, and one breaks the rule that commit added to P1-AC21. The code itself behaves correctly in all three cases (probes passed), so they need tests only. The fix also introduced one unlikely parsing regression (gap 4). 13 of 13 in-scope ACs are met by the code, apart from that corner of P1-AC27. 10 of 13 are both met and fully asserted.

### Status of the iteration 1 gaps

| # | AC | Status | Evidence |
| --- | --- | --- | --- |
| 1 | P1-AC7 | ✅ Closed | `src/opportunity_watch/validate.py:99-107`; `tests/test_run.py:525-531` - `list(world.seen()) == [stored(2).id]`, other item in the README. Probe: null, number, list, object, boolean and empty content, direct and redirect, each gave one excluded failure with the title |
| 2 | P1-AC30 | ✅ Closed | `src/opportunity_watch/run.py:83-87`; `tests/test_run.py:510-513` - real URL classified once, both titles in the alert, `excluded=2 failures=2`. Probe: three redirects plus the direct URL gave three titled failures, no miss, and full recovery on the next run |
| 3 | P1-AC21 | ✅ Closed | `tests/test_run.py:522` - `miss_count == 2`; mutant R02 killed |
| 4 | P1-AC24 | ✅ Closed | `tests/test_state.py:283-285` - equals the SHA-256 of a literal string; mutant T06 killed |
| 5 | P1-AC27 | ✅ Closed | `src/opportunity_watch/resolve.py:13`; `tests/test_resolve.py:86`, `:110-112`. See new gaps 3 and 4 |
| 6 | P1-AC24 | ✅ Closed | The spec now names the line break as separator |
| 7 | P1-AC21 | ✅ Closed in the spec | The clause is explicit, but has no direct test: new gap 1 |

**Changed assertion** (`tests/test_run.py:501`, 1 to 2): the new value follows from the spec. Two distinct redirect results are excluded, and P1-AC30 requires a failure with its title for each. The direct result is the same candidate as the real URL, whose failure is already recorded. The old value encoded the bug.

**Spec edits**: they clarify and do not bend the spec to hide a defect. P1-AC21 picks the cautious reading, which agrees with P1-AC32 (a discard is a search failure) and with `design.md` (`count_misses` is False when any query failed). P1-AC24 fixes a free implementation detail. P1-AC27 defines "link" while the code was also widened; it leaves unquoted `href` values out on purpose.

### Ranked gaps

| # | Kind | AC | Where | Problem |
| --- | --- | --- | --- | --- |
| 1 | Test gap | P1-AC21 | `src/opportunity_watch/run.py:126` | Mutant C01 survives: a run whose only search failure is a discarded result may count a miss, and no test notices. The rule was added to the spec in `705adf1`; the tests only cover a query that raises (`tests/test_run.py:228`) |
| 2 | Test gap | P1-AC29 / AC30 | `src/opportunity_watch/run.py:84` | Mutant F13 survives: after one failed classification, every later redirect is excluded, even when it resolves to a different real URL. No test has a failed redirect and a good one in the same run |
| 3 | Test gap | P1-AC27 | `src/opportunity_watch/resolve.py:13` | Mutant F17 survives: the closing quote need not match the opening one, so `href="https://unila.edu.br/l'aviso"` would be published cut off at the apostrophe |
| 4 | Code regression (Low, from `705adf1`) | P1-AC27 | `src/opportunity_watch/resolve.py:13` | `.+?` does not match a line break; the old `[^"]+` did. If one of two site links has a line break inside its quoted value, only the other is seen and it is accepted instead of failing. If the only link has one, it is not resolved. Reproduced on made-up pages; no evidence that Brave does this. `re.DOTALL` would restore the old behaviour |
| 5 | Unspecified detail (Low) | P2b-AC3 | `src/opportunity_watch/run.py:86` | Mutants F10 and F11 survive: the type (`validation`) and target (real URL) of the repeated-failure record are not asserted. The spec does not fix either value, so this does not block |
| 6 | Code bug (Low, predates OPW-12) | none | `src/opportunity_watch/run.py:115` | A direct result with a malformed URL such as `https://[broken` raises `ValueError` in `opportunity_id` and aborts the run. Reproduced. The crash alert is still sent. Outside this diff, so it does not block |

### Spec-anchored acceptance criteria

| AC | Spec-defined outcome | `file:line` + assertion | Status |
| --- | --- | --- | --- |
| P1-AC7 | No usable verdict: excluded, logged, not stored, retried | `tests/test_run.py:274-284` - not stored, not in README, `type: validation (excluded)`, stored on the next run; `:530` null content; `tests/test_validate.py:161` | ✅ |
| P1-AC8 | SHA-256 of the normalized URL, except redirects | `tests/test_state.py:71-72` - literal hash; `tests/test_run.py:371` - redirect stored under `rid(1)` | ✅ |
| P1-AC21 | A miss counts only without failed queries, discards or excluded redirects | `tests/test_run.py:228`, `:458` - `miss_count == 2` unchanged; `:242`, `:522` - counted | ⚠️ Code correct, discard clause untested (gap 1) |
| P1-AC24 | SHA-256 of site, title, snippet, normalized, joined by line breaks; URL only if the snippet is empty | `tests/test_state.py:285` - literal hash; `:265`, `:273`, `:279-280` | ✅ |
| P1-AC25 | Redirect false positive stored under its id, no Brave request | `tests/test_run.py:371-372` - `{rid(1): "false_positive"}`, `brave_urls == []` | ✅ |
| P1-AC26 | Request `https://search.brave.com` + URL in the same run | `tests/test_run.py:380`; `tests/test_resolve.py:61` - literal URL | ✅ |
| P1-AC27 | Exactly one distinct quoted `http(s)` link on the site; else failure | `tests/test_resolve.py:78`, `:112` - expected URL; `:106-107` - `ResolveError`, 8 cases | ⚠️ Gaps 3 and 4 |
| P1-AC28 | Known real URL: linked, found, no second classification, flags kept | `tests/test_run.py:430-438` - `jev_urls == [TOKEN]`, `(verdict, notified, 0, [rid(1)])` | ✅ |
| P1-AC29 | Unknown real URL: classified again, stored under the real id and URL, linked | `tests/test_run.py:381-389`, `:403-407` | ⚠️ Code correct, gap 2 |
| P1-AC30 | Excluded, failure with its title, neither id stored, retried | `tests/test_run.py:457-463`, `:469-470`, `:510-513` | ✅ |
| P1-AC31 | Known redirect id: found, no Jev or Brave | `tests/test_run.py:418-421` | ✅ |
| P1-AC32 | Unusable URL discarded, one failure per query with the count | `tests/test_search.py:79-87` | ✅ |
| P2b-AC1 | One failure report for unresolved redirects and discards | `tests/test_run.py:460-461`; discards: `tests/test_search.py:86` plus the path at `tests/test_run.py:230-231`; end-to-end probe passed | ✅ |

**Edge cases**: the same call as direct and redirect results gives one entry, classified once (`tests/test_run.py:485-490`, `:498-501`) ✅. Old `/go/v1/` entries wait for T27: 885 of 989 entries, 2 of them still open and in the README.

### Regression check

| Area | `file:line` + assertion | Status |
| --- | --- | --- |
| Fallback verdicts and degraded failure (P1-AC6, AC19) | `tests/test_validate.py:133`, `:143`, `:192-195`; `tests/test_run.py:252-255` | ✅ |
| Miss counting and removal (P1-AC13) | `tests/test_run.py:242-243`; `tests/test_state.py:131-132` | ✅ |
| Emails (P1-AC10, AC23, P2b-AC5) | `tests/test_run.py:181-183`, `:221`, `:291`, `:303` | ✅ |
| README (P1-AC12) and no `/go/v1/` link published | `tests/test_run.py:174`, `:393` | ✅ |
| Crash path (P2b-AC6) and AD-001 | `tests/test_run.py:309-314`, `:184`, `:296` | ✅ |

### Discrimination sensor

Each mutant ran the full suite in its own scratch copy, after checking that `run.__file__` was inside that copy. The unmutated copy passed 140 tests.

| # | File:line | Mutation | Outcome |
| --- | --- | --- | --- |
| F01 | `validate.py:105` | Do not catch `AttributeError` | Killed |
| F02, F03 | `validate.py:107` | Fallback failure becomes "no" / "yes" (2 mutants) | Killed |
| F04 | `validate.py:97` | Null content read as "sim" | Killed |
| F05 | `run.py:86` | No record for a repeated failure | Killed |
| F06 | `run.py:86` | Repeated failure without its title | Killed |
| F07 | `run.py:84` | Skip the already-failed check | Killed |
| F08 | `run.py:51` | Classify a failed URL again for a direct result | Killed |
| F09 | `run.py:47` | Failure not marked excluded | Killed |
| F10 | `run.py:86` | Repeated failure typed `resolve` | **Survived** - gap 5, value not in the spec |
| F11 | `run.py:86` | Repeated failure targets the token URL | **Survived** - gap 5, value not in the spec |
| F12 | `run.py:81` | Resolve failure without its title | Killed |
| F13 | `run.py:84` | Any earlier failure excludes the redirect | **Survived** - gap 2 |
| F14 | `run.py:68` | Remember the title instead of the id | Killed |
| F15, F16 | `resolve.py:13` | Double quotes only / single quotes only (2 mutants) | Killed |
| F17 | `resolve.py:13` | Closing quote may differ from the opening one | **Survived** - gap 3 |
| F18 | `resolve.py:13` | Greedy match | Killed |
| F19 | `resolve.py:13` | `https` only | Killed |
| R02 | `run.py:103` | Any excluded result blocks misses (iteration 1 survivor) | Killed |
| T06 | `state.py:39` | MD5 (iteration 1 survivor) | Killed |
| T09, T10 | `state.py:36-39` | Space separator / other field order (2 mutants) | Killed |
| C01 | `run.py:126` | Discarded results do not block misses | **Survived** - gap 1 |
| C02 | `run.py:126` | Failed queries do not block misses | Killed |
| Sample | `run.py`, `state.py`, `resolve.py`, `search.py` | 17 iteration 1 mutants again: R01, R04-R06, R08-R11, T01, T03, T07, V01, V02, V04, V06, Q02, Q04 | Killed |
| P19, P20 | `validate.py:129`, `:133` | Degraded failure dropped / exclusion not marked (2 mutants) | Killed |

**Sensor depth**: expanded. 44 injected, 39 killed, 5 survived (3 break the spec, 2 change values it does not define).

### Gate and scope

- **Gate**: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`: ruff check clean, 18 files formatted, 140 passed, 0 failed, 0 skipped.
- **Tests**: 88 before OPW-12, 134 at iteration 1, 140 now. One assertion changed (justified above); none was removed or weakened.
- **Code quality**: the fix is small and in scope, and the stale `run.py` comment from iteration 1 is corrected.
- **Isolation**: `git status --porcelain` was empty before and after the sensor, before this report was written.
- **Still open**: T27, T28 and T29 (phase 9) are not started, on purpose, and are not part of this verdict.
- **Not checked**: Brave's real page format and token lifetime, OpenRouter, Gmail and the workflow (no live calls).

### Fix plan

1. **P1-AC21**: run-level test with a seeded entry and only an unusable URL in the results; assert that `miss_count` is unchanged and the alert reports the discard (kills C01).
2. **P1-AC29 / AC30**: run-level test with two redirects to different real URLs, where the first one fails; assert that the second is stored (kills F13). The test at `tests/test_run.py:504` can also assert `type: validation` and the real URL as target (kills F10 and F11).
3. **P1-AC27**: resolver test with an apostrophe inside a double-quoted link (kills F17).
4. **P1-AC27**: let the link pattern match line breaks, with a test for two links where one contains a line break.

---

## OPW-12 iteration 1 (history, superseded by iteration 2)

The findings below are unchanged. Their line numbers refer to `cd972dc`, and the verdict then was FAIL. Gaps 1 to 7 are now closed.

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

The evidence below is unchanged. Its line numbers refer to the files at that time (`b4aa2b5` plus the iteration-2 test changes), and its P1-AC7 result is superseded by OPW-12 iteration 1 gap 1.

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
