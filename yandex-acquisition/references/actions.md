# Actions

## account-get

`Clients.get` — login, ClientId, currency, type, creation date. Reports the `Units` header (points spent/remaining/daily limit) after the call. `Type: SUBCLIENT` does not imply agency mode; only send `Client-Login` when the user explicitly provides an advertiser login.

## campaign-list

`Campaigns.get` — Id, Name, State, Status, Type, StartDate. Empty `SelectionCriteria` returns all campaigns (safe). Interpretation: `State` = operational (ON/OFF/SUSPENDED/ENDED/ARCHIVED/CONVERTED), `Status` = moderation. "Campaign is paused" means `State: OFF` or `SUSPENDED`, not `Status: MODERATION`.

## adgroup-list

`AdGroups.get` — Id, CampaignId, Name, Status, Type, ServingStatus, RegionIds, NegativeKeywords. Requires `CampaignIds` filter. **`State` is not an allowed field** (error 8000); use `ServingStatus`. RegionIds are Yandex geo dictionary IDs (e.g. 225 = Russia).

## ad-list / keyword-list

`Ads.get` / `Keywords.get` — both require `Ids`, `AdGroupIds`, or `CampaignIds` (error 4001 on empty filter). Keyword fields include `Bid` (search bid, micros), `ContextBid`, `StrategyPriority`, `State`, `Status`. Ads include `Status`, `Type` (e.g. `TEXT_AD`).

## report

Reports service presets:

| --report-type | ReportType | Default fields |
|---|---|---|
| campaign | CAMPAIGN_PERFORMANCE_REPORT | CampaignId, CampaignName, Impressions, Clicks, Cost |
| ad | AD_PERFORMANCE_REPORT | Date, CampaignId, AdGroupId, AdId, Impressions, Clicks, Cost |
| keyword | CRITERIA_PERFORMANCE_REPORT | CriteriaId, Criteria, AdGroupId, CampaignId, Impressions, Clicks, Cost |
| search-query | SEARCH_QUERY_PERFORMANCE_REPORT | Query, AdGroupId, CampaignId, Impressions, Clicks, Cost |

- Body has **no `method` field**; payload is `{"params": {...}}`.
- `ReportName` must be unique per parameter set; re-polling an offline report requires the identical payload.
- Offline reports answer `201`/`202` + `retryIn: N` seconds with an empty body; re-send the same payload until `200` (CLI caps at 5 attempts, 30 s max wait each). A `400` is a rejected request — the CLI fails immediately instead of retrying.
- Search-query reports cover only the **last 180 days** and are offline-only.
- Money: the CLI always sends `returnMoneyInMicros: false` so Cost comes back in decimal currency units.
- Field-name mistakes return `HTTP 400` + `error_code 4000/8000` naming the offending value but **without** listing the allowed values. Keyword reports use `CRITERIA_PERFORMANCE_REPORT` with `CriteriaId`/`Criteria` (the `Keyword` field is rejected); search-query reports accept `Query`/`AdGroupId`/`CampaignId` (not `KeywordId`).

## diagnose structure

Joins Campaigns + AdGroups (+ keyword counts) into one table: per campaign — object counts, State/Status, share of DRAFT vs archived ad groups. No network calls beyond the two gets.

## diagnose keywords

Pulls a CRITERIA_PERFORMANCE_REPORT for the given period, joins it with `Keywords.get` bids, and produces a **review queue** sorted by cost: zero-click spend, CTR below `--min-ctr` (default 1%), and spend above `--min-cost` (default 0). Findings are candidates for the user, never automatic changes.

## diagnose search-terms

SEARCH_QUERY_PERFORMANCE_REPORT for the given range (≤ 180 days). Ranks queries with spend ≥ `--min-cost` and zero clicks for negative-keyword review. Does not write negatives. An empty queue on a recently paused account is expected — cross-check `State` first.

## write dry-run / execute

Plan operations: `keyword-suspend`, `keyword-resume`, `keyword-bid`, `negative-add`. Dry-run fetches current values (bids, existing negatives) and prints the exact API payloads plus a confirmation token = first 12 hex chars of the plan canonical JSON SHA-256. Execute verifies the token, sends the payloads, re-queries affected IDs, and appends one JSONL line per run to `~/.yandex-acquisition/audit.jsonl`.
