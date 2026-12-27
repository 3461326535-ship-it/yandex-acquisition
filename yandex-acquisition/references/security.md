# Security

- The OAuth token is a full-account credential. Read it from the environment variable `YD_TOKEN` or `~/.yandex-acquisition/token.txt` (outside the skill directory). Never put it in command arguments, plan files, logs, reports, or replies.
- Never send the token anywhere except `api.direct.yandex.com` / `api-sandbox.direct.yandex.com`.
- Redact token-shaped strings (`y0_…`, `AQAAAA…`) before recording errors or audit entries.
- Points are money-adjacent budget: report the `Units` header after every call, batch pagination efficiently, and stop when remaining points drop below 5 000.
- Treat every write as high impact until a workflow explicitly classifies it. Require current-value lookup, dry-run preview with verbatim payload, explicit user confirmation, execution, re-query verification, and an audit record.
- `negative-add` merges into the existing list after a fresh read; never blind-replace ad group negative keywords.
- On partial success, retry only the failed operations identified by the API's per-item results; never re-send the whole batch.
- Writes in this skill have not been exercised against live data. The first live write must be a single minimal operation approved by the user with the dry-run payload shown verbatim.
