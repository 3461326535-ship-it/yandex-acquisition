# Pitfalls (verified against the live API, 2026-11-10 / 2026-11-11)

All verified on account `lisungroup2017` (production, Full access). Each error request costs ~20–50 points.
Note: write rights were blocked by the agency on 2026-11-10 (error 54) and granted on 2026-11-11 — see the second Writes section.

## Endpoints & auth

- Production JSON: `POST https://api.direct.yandex.com/json/v5/{service}`; sandbox: `https://api-sandbox.direct.yandex.com/json/v5/{service}`.
- Sandbox host was unreachable from this machine (HTTP 000 at TCP level after connect) — check connectivity before promising sandbox tests.
- Required headers: `Authorization: Bearer <token>`, `Content-Type: application/json; charset=utf-8`; recommended `Accept-Language: en` (default ru error messages).
- The token from `https://oauth.yandex.com/verification_code` (implicit flow / debug token) **is** the access token (`y0__…`) — it is not an authorization code requiring exchange.
- The token must be issued for the same OAuth app (client_id) that was approved in the Direct API access request, otherwise authorization fails.

## Field & filter quirks

- `AdGroups.get` FieldNames **rejects `State`** (error 8000). Allowed: Id, CampaignId, Status, Name, RegionIds, RestrictedRegionIds, NegativeKeywords, NegativeKeywordSharedSetIds, Type, TrackingParams, Subtype, ServingStatus.
- `Ads.get` and `Keywords.get` reject empty `SelectionCriteria` (error 4001 "must specify at least one of: Ids, AdGroupIds, CampaignIds").
- `AdGroups.get` with an **empty** `SelectionCriteria` does NOT error — it silently returns an empty list. Always filter by `CampaignIds` (verified 2026-11-10: empty selection returned 0 groups while `CampaignIds` filtering returned all 100).
- `Clients.get` accepts only `FieldNames` — no `Page`, no `SelectionCriteria`.
- A proxy CONNECT adds a first `HTTP/1.1 200 Connection Established` header; always read the **last** HTTP status line.

## Reports

- Request body has no `method` field: `{"params": {...}}`. Same payload must be re-sent to poll an offline report (identified by ReportName).
- Offline answers: `201` or `202`, empty body, `retryIn: N` seconds header. Re-send identical request → `200 OK` + TSV. Verified ready within ~2 s for small reports; the keyword/search-query diagnosis reports needed 2 polls (~11 s).
- **Report type names**: keyword statistics live in `CRITERIA_PERFORMANCE_REPORT` — there is no `KEYWORDS_PERFORMANCE_REPORT`. `SEARCH_QUERY_PERFORMANCE_REPORT` and `CAMPAIGN_PERFORMANCE_REPORT`/`AD_PERFORMANCE_REPORT` are as named.
- **Report field names** (verified): keyword reports accept `CriteriaId`, `Criteria`, `AdGroupId`, `CampaignId`, metrics — but reject `Keyword` (error 4000 names the invalid value). Search-query reports accept `Query`, `AdGroupId`, `CampaignId`, metrics — but reject `KeywordId`.
- Reports field errors return **HTTP 400** (unlike JSON services' 200 + error body) with `error_code 4000/8000` naming the offending value but **not** the allowed list — never retry a 400, fix the request.
- Money is returned in micros (e.g. `7409910000` = 7409.91 USD) unless the header `returnMoneyInMicros: false` is sent.
- ALL_TIME reports returned a labeled range starting 2023-11-01 (≈3 years back) — the API does not serve older statistics.
- LAST_30_DAYS returned an empty table for a paused account — empty report ≠ broken account; cross-check `State` first.

## Units (points)

- Response header `Units: spent/remaining/daily_limit`, e.g. `10/119990/120000`.
- Verified costs: Clients.get 10, Campaigns.get 13, AdGroups.get 25, Ads.get 20, Keywords.get 15 points; errors cost 20–50.
- The Direct web UI shows a separate legacy balance ("API version 4 and API version Live 4": 32 000) — not the v5 pool.
- Max 5 concurrent requests per advertiser; paginate with `Page.Limit` ≤ 10 000 and follow `LimitedBy`.

## Writes (verified 2026-11-10)

- `Keywords.update` has **no bid fields at all** (only Id, Keyword, UserParam1/2, AutotargetingSettings) — `Bid` and `SearchBid` both return error 8000 "unknown parameter". Bid changes must go through the separate **Bids.set** service.
- `Bids.set` element (`BidSetItem`): the search bid field is named **`Bid`** (not `SearchBid`), plus `ContextBid`, `StrategyPriority`, `KeywordId`; `CampaignId` / `AdGroupId` / `KeywordId` are mutually exclusive. Bids are micros (×1 000 000).
- Permission model: account `lisungroup2017` is a **SUBCLIENT** of agency `HuaeGroup` with `EDIT_CAMPAIGNS / IMPORT_XLS / TRANSFER_MONEY` all **NO**. A correctly-formed `Bids.set` from the sub-client's own token returns **error 54 "No rights" with empty `error_detail`** — while all reads (get/report) work fine. Error 54 on writes with empty detail on such accounts means management rights live on the agency side; resolve via the agency token + `Client-Login`, or by granting the agency edit rights in the Direct UI.

## Writes (verified 2026-11-11, after the agency lifted the representative restriction)

- Error 54 **disappears once the agency grants edit rights** — same token, no `Client-Login` header needed. A no-op `Bids.set` (`{"KeywordId":10939507929,"Bid":10000}` = its current bid) returned **HTTP 200, `Errors: []`**, RequestId `1465826854520455330`. Re-probe with one minimal no-op write at the start of every new session; never infer write rights from a UI screenshot alone.
- `Bids.set` may return **Warning 10160 "Bid won't be applied"** (`The Bid bid will not be used because an automatic budget strategy is set`). This is a warning, not a failure: `Errors: []` means the write succeeded. Do not retry or treat as an error.
- `Keywords.get` **does** return `Bid` / `ContextBid` (micros), although `Keywords.update` cannot set them. Use it to derive a genuine no-op from the current value instead of guessing.
- **Paused ≠ Status.** `Status` (DRAFT / MODERATION / ACCEPTED / REJECTED) is the moderation state; `State` (ON / OFF / SUSPENDED / ARCHIVED / ENDED / …) is the serving switch. Verify "not delivering" via `State != ON`, never from `Status`.
- To create objects **without starting delivery**: `add` leaves campaigns and ads at `Status: DRAFT`; simply never call `moderate`, `resume` or `unarchive`. `Campaigns.add` has **no `State` field** — do not try to pass one.
- Safe write-probe sequence: `campaign list` (record every `State`) → `write dry-run` (verbatim payload + current values) → `write execute --confirm TOKEN` (one no-op) → `campaign list` again (confirm nothing flipped to ON) → inspect `~/.yandex-acquisition/audit.jsonl`.
- ~~**Capability gap**: creating campaigns / ad groups / ads / keywords is not implemented.~~ Resolved 2026-11-11 — see below.

## Object creation (verified 2026-11-11, dry-run + field probes)

- **`TextAd.Title2` is ≤30 characters**, not 60. The 60/56 limit belongs to combinatorial (ResponsiveAd) title variants. Other hard limits: `Title` ≤56 (≤22 chars/word), `Text` ≤81 (≤23 chars/word, ≤15 punctuation), `Href` ≤1024, keyword ≤7 words, ≤200 keywords/group, negative phrase ≤7 words, group negatives ≤4096 chars. Sending an over-length `Title2` gets `Ads.add` rejected — always validate before creating.
- `AdGroups.get`/`add` negative keywords use **`{"NegativeKeywords": {"Items": [...]}}`** (verified by reading a live ad group). Campaign-level negatives were deliberately avoided; all negatives are written at group level instead.
- `Dictionaries.get` with `{"DictionaryNames":["GeoRegions"]}` resolves country IDs. Verified CIS set: Russia **225**, Uzbekistan **171**, Kazakhstan **159**, Belarus **149**, Armenia **168**, Azerbaijan **167**, Kyrgyzstan **207**, Tajikistan **209**, Moldova **208**. `Accept-Language: en` returns English region names.
- `Campaigns.add` for a text campaign needs `Name`, `StartDate` (future dates allowed), and `TextCampaign.BiddingStrategy` (`Search: HIGHEST_POSITION` / `Network: SERVING_OFF` works). **No `State` field**, no daily/weekly budget under a manual strategy. `TextAdAdd` needs at least one of `Href`/`TurboPageId`/`VCardId`/`BusinessId`; `Mobile: "NO"` is deprecated but still sent.
- `AddResults[i].Id` maps 1:1 to the i-th input item. With no server-side idempotency, always check existing campaign names before `add` — repeating an import creates duplicates.
- `--limit N` on `adgroup list` sets `Page.Limit` but `service_get_all` keeps paging until `LimitedBy` disappears, so it still fetches everything and costs one request per page. Do not use `--limit` as a cheap probe.
- `import` plan token is derived from the whole plan JSON; editing anything (even whitespace via re-dump) invalidates the token. Regenerate dry-run after any plan edit.

## Import execution (verified 2026-11-11, 9 campaigns / 35 groups / 35 ads / 175 keywords)

- **error 5002 on negative keywords**: `б/у` (slash) rejected the **entire** `AdGroups.add` batch — all 35 groups failed atomically, `AddResults[i].Errors` for every item, 0 objects created. Allowed characters are Latin/Cyrillic/Turkish letters, **digits**, `"`, `[]`, `-`, `+`, `!` and spaces; `/` is forbidden. Digits (`7637`, `16750`) are legal. The CLI now pre-validates this in `validate_import_plan`, so dry-run catches it before any API call.
- Keywords are normalized by Yandex: `LSG-6000` ≡ `lsg 6000`. Adding both in one group returns **Warning 10140 "Keyword already exists"** for the second one (no error, no duplicate created). 29 of 35 groups hit this — no real traffic loss, but the hyphenated model spelling is not stored separately.
- `Keywords.get` returns one extra **`---autotargeting`** pseudo-keyword per ad group (auto-targeting is on by default). 175 submitted + 35 pseudo − 29 deduped = 181 rows. Real keywords are `State=ON / Status=ACCEPTED`; the campaign being `OFF` is what keeps everything non-serving.
- **Warning 10251**: "Создание текстовых баннеров закрыто. Баннер был добавлен как комбинаторный" — Yandex no longer accepts pure TextAds; `Ads.add` with `TextAd` silently creates a combinatorial (responsive-style) ad. Companion warnings: **10253** (`Title2` merged into `Title`, and dropped if the combined title exceeds 56) and **10165** (`Mobile` parameter ignored). `Ads.get` still reports `Type: TEXT_AD`. So selecting `TEXT_CAMPAIGN + TextAd` does **not** preserve a classic 3-field text ad any more — plan creative around combined titles.
- New campaigns come back `State=OFF / Status=DRAFT` with the future `StartDate`; `campaignsWithStateON` was empty after import. `State != ON` is the correct "not delivering" check.
- **Resume pattern that worked**: on a PARTIAL result, do not delete created campaigns and re-run (would duplicate or require `delete`). `import dry-run/execute --resume-from PARTIAL.json` injects `createdIds` as the ref→Id map, verifies the campaign IDs/names still exist, skips completed stages, and continues from the failed one. Stages 3/4 record no ref IDs, so only stages 1/2 are resumable — a failure in 3/4 needs manual reconciliation.
- The stage log must keep `warnings` and `items` **index-aligned** with the batch (including empty lists). A filtered comprehension silently breaks the ability to trace which keyword triggered a warning.
