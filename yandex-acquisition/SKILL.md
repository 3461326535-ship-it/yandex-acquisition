---
name: yandex-acquisition
description: Diagnose and safely operate Yandex Direct advertising accounts through the official Yandex Direct API v5, including account status, campaigns, ad groups, ads, keywords, bids, negative keywords, statistics reports, and search queries. Use for Yandex Direct audits, performance diagnosis, structure reviews, keyword bid checks, and approved account changes. Read-only by default; all writes require a dry-run preview, confirmation token, and audit record. Only use browser inspection when the API cannot provide a required field.
---

# Yandex Acquisition

Use `scripts/cli.py` as the only API entrypoint. Never call Yandex Direct endpoints directly from a workflow.

## Core workflow

1. Resolve the OAuth token from the environment variable `YD_TOKEN` (or `~/.yandex-acquisition/token.txt`), never from arguments or files inside the skill directory.
2. Read-only first: pull account, campaigns, ad groups, ads, and keywords before any conclusion or change.
3. Ads and keywords requests must always filter by `Ids` / `AdGroupIds` / `CampaignIds` (API error 4001 otherwise); the CLI resolves campaign IDs automatically when omitted.
4. Statistics come from the Reports service. Large or all-time ranges return `201 Created` + `retryIn`; the CLI re-sends the identical payload until `200`. Money is micros by default — the CLI always sends `returnMoneyInMicros: false`.
5. Every response header `Units: spent/remaining/daily_limit` must be reported to the user. Error requests also cost points (~20–50). The v5 pool (default 120 000/day) is separate from the legacy v4 balance shown in the Direct web UI.
6. Normalize raw API data before business conclusions: `State` is operational (ON/OFF/SUSPENDED/ARCHIVED), `Status` is moderation (ACCEPTED/MODERATION/DRAFT/…). Never infer "paused" from `Status` alone.
7. Search-query rows are review candidates, never automatic negative keywords. Cross-check relevance and conversion data first.
8. For writes, produce a dry-run preview with current values, obtain explicit user confirmation, execute, query again, and retain an audit record at `~/.yandex-acquisition/audit.jsonl`.
9. Writes were first exercised successfully against live data on 2026-11-11 (one no-op `Bids.set`, HTTP 200, `Errors: []`). Keep the first write of every new session a minimal no-op with user approval and a verbatim dry-run payload. Two write paths exist: `write` (4 op types on existing objects: keyword-suspend / keyword-resume / keyword-bid / negative-add) and `import` (draft-only creation of campaigns / ad groups / ads / keywords with chained ref→Id resolution). To keep an account paused: verify `State != ON` (never infer from `Status`), and never call `moderate`, `resume` or `unarchive`.

## Commands

```bash
export YD_TOKEN='y0__...'   # required; PowerShell: $env:YD_TOKEN='y0__...'
PY=python
SK=~/.workbuddy/skills/yandex-acquisition/scripts/cli.py

$PY "$SK" account get
$PY "$SK" campaign list
$PY "$SK" adgroup list --campaign-ids 29685287
$PY "$SK" ad list --campaign-ids 29685287 --limit 500
$PY "$SK" keyword list --campaign-ids 29685287 --limit 5000
$PY "$SK" report --report-type campaign --date-range LAST_30_DAYS
$PY "$SK" report --report-type search-query --date-from 2026-08-14 --date-to 2026-11-10
$PY "$SK" diagnose structure
$PY "$SK" diagnose keywords --start-date 2026-10-01 --end-date 2026-11-10 --min-cost 5 --min-ctr 1
$PY "$SK" diagnose search-terms --start-date 2026-08-14 --end-date 2026-11-10 --min-cost 3
$PY "$SK" dictionary geo-regions --filter "Russia,Belarus,Kazakhstan"
$PY "$SK" import dry-run --plan import_plan.json --out dryrun.json
$PY "$SK" import execute --plan import_plan.json --confirm TOKEN
$PY "$SK" import dry-run --plan plan_v2.json --resume-from partial.json --out dryrun2.json
$PY "$SK" import execute --plan plan_v2.json --confirm TOKEN2 --resume-from partial.json
```

`--sandbox` switches every command to `api-sandbox.direct.yandex.com`. `--client-login` adds the `Client-Login` header for agency tokens. `--out FILE` writes the payload to a UTF-8 file instead of stdout.

Read `references/actions.md` for command inputs and outputs, `references/pitfalls.md` for verified API quirks, and `references/security.md` before adding write operations.

## Guarded writes

Writes use a plan file. Never invent IDs; dry-run resolves current values first. The dry-run prints a confirmation token derived from the plan; execution without that exact token is refused. Every execution is appended to `~/.yandex-acquisition/audit.jsonl`.

```bash
$PY "$SK" write dry-run --plan plan.json
$PY "$SK" write execute --plan plan.json --confirm TOKEN
```

Plan format:

```json
{
  "operations": [
    { "type": "keyword-suspend", "ids": [10939507929], "reason": "zero conversions" },
    { "type": "keyword-resume", "ids": [10939507929], "reason": "restart" },
    { "type": "keyword-bid", "id": 10939507929, "searchBid": 0.55, "contextBid": 0.30, "reason": "bid cap" },
    { "type": "negative-add", "adGroupId": 2900720812, "words": ["бесплатно"], "reason": "irrelevant" }
  ]
}
```

`searchBid` / `contextBid` are decimal currency units (converted to micros internally and sent as `Bid` / `ContextBid` to the **Bids.set** service — `Keywords.update` has no bid fields). Negative adds merge with the ad group's existing negative list instead of replacing it. Always dry-run, show the preview to the user, and execute only after explicit approval.

## Draft-only import (bulk creation)

`import` creates campaigns → ad groups → ads → keywords in 4 chained stages, resolving `${campaign:ref}` / `${group:ref}` placeholders from each stage's returned `AddResults[i].Id`. Plan shape:

```json
{
  "mode": "draft-only",
  "startDate": "2026-11-16",
  "campaigns": [{
    "ref": "RU_Search_Optical", "name": "RU_Search_Optical",
    "regionIds": [225],
    "groups": [{
      "ref": "RU_Search_Optical::G8", "name": "G8_LSG-6000",
      "regionIds": [225], "negativeKeywords": ["б/у"],
      "ad": {"title": "...", "title2": "...", "text": "...", "href": "https://..."},
      "keywords": ["гониофотометр купить"]
    }]
  }]
}
```

Hard constraints enforced by `validate_import_plan`: `mode` must be `draft-only`; Title ≤56, **Title2 ≤30**, Text ≤81, Href ≤1024 + https; keywords/negatives ≤7 words. Payloads only ever use `method: add` — no `State`, `moderate`, `resume`, `unarchive`, `delete`, or bids. `import dry-run` checks for same-name campaigns (idempotency), prints every verbatim payload and a confirmation token; `import execute` refuses without that token, aborts the remaining stages on any error (writing a PARTIAL audit record with created IDs), then re-queries `State != ON` and `Status == DRAFT`.

Format note: `TEXT_CAMPAIGN` + `TextAd` with `Search: HIGHEST_POSITION` / `Network: SERVING_OFF` is the used configuration. Manual strategy has **no daily/weekly budget field** in the API, so plan budgets cannot be written; and `HIGHEST_POSITION` is aggressive — review the strategy before enabling delivery. Note Yandex now converts any added `TextAd` into a combinatorial ad (Warning 10251), merging `Title2` into `Title`.

If a run returns `status: PARTIAL`, **do not delete and restart**. Fix the data, regenerate the plan and dry-run token, then use `--resume-from PARTIAL.json`: it injects the already created IDs, verifies them, skips completed stages and continues. Only stages 1–2 are resumable (3–4 record no ref IDs). Full failure/warning codes live in `references/pitfalls.md`.
