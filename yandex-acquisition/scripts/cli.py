#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Yandex Direct API v5 acquisition CLI — read-only diagnosis + guarded writes.

唯一 API 入口（见 SKILL.md）。OAuth token 从环境变量 YD_TOKEN 或
~/.yandex-acquisition/token.txt 读取，绝不写入本目录。

用法示例：
    python cli.py account get
    python cli.py campaign list
    python cli.py adgroup list --campaign-ids 29685287
    python cli.py keyword list --campaign-ids 29685287 --limit 5000
    python cli.py report --report-type campaign --date-range LAST_30_DAYS
    python cli.py diagnose keywords --start-date 2026-10-01 --end-date 2026-11-10
    python cli.py write dry-run --plan plan.json
    python cli.py write execute --plan plan.json --confirm TOKEN
"""

import argparse
import datetime
import hashlib
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request

BASE = "https://api.direct.yandex.com/json/v5/"
SANDBOX = "https://api-sandbox.direct.yandex.com/json/v5/"
HOME_STORE = os.path.join(os.path.expanduser("~"), ".yandex-acquisition")
AUDIT_PATH = os.path.join(HOME_STORE, "audit.jsonl")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

STATE = {"sandbox": False, "client_login": ""}

FIELDS = {
    "campaigns": ["Id", "Name", "State", "Status", "Type", "StartDate"],
    "adgroups": ["Id", "CampaignId", "Name", "Status", "Type", "ServingStatus", "RegionIds"],
    "ads": ["Id", "CampaignId", "AdGroupId", "Status", "Type"],
    "keywords": ["Id", "Keyword", "AdGroupId", "CampaignId", "State", "Status", "Bid", "ContextBid"],
}
RESULT_KEYS = {
    "campaigns": "Campaigns",
    "adgroups": "AdGroups",
    "ads": "Ads",
    "keywords": "Keywords",
    "clients": "Clients",
}
NEEDS_FILTER = {"adgroups", "ads", "keywords"}

REPORT_PRESETS = {
    "campaign": ("CAMPAIGN_PERFORMANCE_REPORT",
                 ["CampaignId", "CampaignName", "Impressions", "Clicks", "Cost"]),
    "ad": ("AD_PERFORMANCE_REPORT",
           ["Date", "CampaignId", "AdGroupId", "AdId", "Impressions", "Clicks", "Cost"]),
    "keyword": ("CRITERIA_PERFORMANCE_REPORT",
                ["CriteriaId", "Criteria", "AdGroupId", "CampaignId", "Impressions", "Clicks", "Cost"]),
    "search-query": ("SEARCH_QUERY_PERFORMANCE_REPORT",
                     ["Query", "AdGroupId", "CampaignId", "Impressions", "Clicks", "Cost"]),
}

# ---------------------------------------------------------------- 纯函数（可单测）

def money_to_micros(value):
    """货币单位 → micros（API 对象金额整数单位）。"""
    return int(round(float(value) * 1000000))


def micros_to_money(value):
    try:
        return float(value) / 1000000
    except (TypeError, ValueError):
        return None


def to_float(value):
    try:
        return float(str(value).replace(" ", "").replace(",", "."))
    except (TypeError, ValueError):
        return 0.0


def to_int(value):
    try:
        return int(float(str(value).replace(" ", "")))
    except (TypeError, ValueError):
        return 0


def normalize_ids(text):
    if not text or not str(text).strip():
        return []
    out = []
    for item in str(text).replace(",", " ").split():
        if item.isdigit():
            out.append(int(item))
    return out


def parse_tsv(text):
    """解析 Reports TSV：第 1 行是报表名（带引号），第 2 行列头，之后数据。"""
    lines = [ln for ln in text.splitlines() if ln.strip() != ""]
    if len(lines) < 2:
        return [], []
    header = lines[1].split("\t")
    rows = [dict(zip(header, ln.split("\t"))) for ln in lines[2:]]
    return header, rows


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def confirmation_token(plan):
    return hashlib.sha256(canonical(plan).encode("utf-8")).hexdigest()[:12]


def validate_plan(plan):
    errors = []
    if not isinstance(plan, dict) or not isinstance(plan.get("operations"), list) or not plan["operations"]:
        return ["plan 必须是包含非空 operations 数组的 JSON 对象"]
    for index, op in enumerate(plan["operations"]):
        kind = op.get("type") if isinstance(op, dict) else None
        label = "op[%d]" % index
        if kind in ("keyword-suspend", "keyword-resume"):
            if not op.get("ids"):
                errors.append("%s %s 需要非空 ids" % (label, kind))
        elif kind == "keyword-bid":
            if not isinstance(op.get("id"), int):
                errors.append("%s keyword-bid 需要整数 id" % label)
            if "searchBid" not in op and "contextBid" not in op:
                errors.append("%s keyword-bid 需要 searchBid 或 contextBid" % label)
        elif kind == "negative-add":
            if not isinstance(op.get("adGroupId"), int):
                errors.append("%s negative-add 需要整数 adGroupId" % label)
            if not op.get("words"):
                errors.append("%s negative-add 需要非空 words" % label)
        elif kind in ("autotarget-strict", "autotarget-alternative-on"):
            ids = op.get("ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s %s 需要非空整数 ids" % (label, kind))
        elif kind == "adgroup-regions":
            ids = op.get("ids")
            region_ids = op.get("regionIds")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s adgroup-regions 需要非空整数 ids" % label)
            if not isinstance(region_ids, list) or not region_ids or not all(isinstance(x, int) for x in region_ids):
                errors.append("%s adgroup-regions 需要非空整数 regionIds" % label)
        elif kind == "ad-moderate":
            ids = op.get("ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s ad-moderate 需要非空整数 ids" % label)
        elif kind in ("campaign-resume", "campaign-suspend"):
            ids = op.get("ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s %s 需要非空整数 ids" % (label, kind))
        elif kind == "campaign-startdate":
            ids = op.get("ids")
            value = str(op.get("startDate", ""))
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s campaign-startdate 需要非空整数 ids" % label)
            if not (len(value) == 10 and value[4] == "-" and value[7] == "-"):
                errors.append("%s campaign-startdate 需要 YYYY-MM-DD" % label)
        elif kind == "campaign-budget":
            ids = op.get("ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s campaign-budget 需要非空整数 ids" % label)
            limit = op.get("weeklyLimit")
            if not isinstance(limit, (int, float)) or limit <= 0:
                errors.append("%s campaign-budget 需要正数 weeklyLimit" % label)
            if "bidCeiling" in op and (not isinstance(op["bidCeiling"], (int, float)) or op["bidCeiling"] <= 0):
                errors.append("%s campaign-budget bidCeiling 必须是正数" % label)
        elif kind == "keyword-add":
            if not isinstance(op.get("adGroupId"), int):
                errors.append("%s keyword-add 需要整数 adGroupId" % label)
            words = op.get("keywords")
            if not isinstance(words, list) or not words:
                errors.append("%s keyword-add 需要非空 keywords" % label)
            else:
                for term in words:
                    if len(str(term).split()) > 7:
                        errors.append("%s 关键词超 7 个单词：%s" % (label, term))
                    bad = import_bad_chars(term)
                    if bad:
                        errors.append("%s 关键词含非法字符 %s：%s" % (label, bad, term))
        elif kind == "campaign-counter":
            ids = op.get("ids")
            counters = op.get("counterIds")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s campaign-counter 需要非空整数 ids" % label)
            if not isinstance(counters, list) or not counters or not all(isinstance(x, int) for x in counters):
                errors.append("%s campaign-counter 需要非空整数 counterIds" % label)
        elif kind == "autotarget-custom":
            ids = op.get("ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(x, int) for x in ids):
                errors.append("%s autotarget-custom 需要非空整数 ids" % label)
            cats = op.get("categories")
            if not isinstance(cats, dict) or not cats:
                errors.append("%s autotarget-custom 需要非空 categories" % label)
            else:
                allowed = {"Exact", "Narrow", "Alternative", "Accessory", "Broader"}
                for key, value in cats.items():
                    if key not in allowed:
                        errors.append("%s 未知类别 %s" % (label, key))
                    if value not in ("YES", "NO"):
                        errors.append("%s 类别 %s 必须是 YES/NO" % (label, key))
        else:
            errors.append("%s 未知类型 %r" % (label, kind))
    return errors

# ---------------------------------------------------------------- HTTP 层

def resolve_token():
    token = os.environ.get("YD_TOKEN", "").strip()
    if token:
        return token
    path = os.path.join(HOME_STORE, "token.txt")
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as handle:
            token = handle.read().strip()
        if token:
            return token
    sys.exit("缺少 OAuth token：设置环境变量 YD_TOKEN，或创建 %s" % path)


def get_header(headers, name):
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return ""


def post(service, payload, extra_headers=None):
    headers = {
        "Authorization": "Bearer " + resolve_token(),
        "Content-Type": "application/json; charset=utf-8",
        "Accept-Language": "en",
    }
    if STATE["client_login"]:
        headers["Client-Login"] = STATE["client_login"]
    if extra_headers:
        headers.update(extra_headers)
    url = (SANDBOX if STATE["sandbox"] else BASE) + service
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    # 2026-11-27：偶发 SSL UNEXPECTED_EOF（Yandex 侧短连接抖动）。网络层错误在
    # 请求发出前/响应未返回时重试是安全的；HTTP 4xx/5xx 是真实业务响应，不重试。
    last_error = None
    for attempt in range(1, 5):
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=90) as resp:
                return resp.status, dict(resp.headers), resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace") if hasattr(exc, "fp") and exc.fp else ""
            try:
                return exc.code, dict(exc.headers), body
            except Exception:
                return exc.code, {}, body
        except (urllib.error.URLError, ssl.SSLError, ConnectionError, TimeoutError) as exc:
            last_error = getattr(exc, "reason", exc)
            if attempt < 4:
                print("网络重试 %d/4（%s）：%s" % (attempt, url, last_error), file=sys.stderr)
                time.sleep(3 * attempt)
                continue
            sys.exit("网络错误（%s）：%s" % (url, last_error))


def note_units(headers):
    units = get_header(headers, "Units")
    if units:
        print("Units: " + units, file=sys.stderr)
        spent, remaining, daily = (units.split("/") + ["", "", ""])[:3]
        try:
            if remaining and int(remaining) < 5000:
                print("警告：剩余点数低于 5000，建议停止批量调用", file=sys.stderr)
        except ValueError:
            pass


def emit(status, headers, text, out_path=""):
    note_units(headers)
    if status >= 400:
        print("HTTP %s | RequestId %s" % (status, get_header(headers, "RequestId")), file=sys.stderr)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        print("已写入 " + out_path, file=sys.stderr)
    else:
        print(text)


def service_get_all(service, selection, fields, limit=10000, max_pages=50, extra_params=None):
    """分页拉取全部对象。clients 不走此函数（无 Page/SelectionCriteria）。"""
    items = []
    offset = 0
    key = RESULT_KEYS[service]
    for _ in range(max_pages):
        payload = {"method": "get", "params": {
            "SelectionCriteria": selection,
            "FieldNames": fields,
            "Page": {"Limit": max(1, min(limit, 10000)), "Offset": offset},
        }}
        if extra_params:
            payload["params"].update(extra_params)
        status, headers, text = post(service, payload)
        note_units(headers)
        if status >= 400:
            sys.exit("API 错误（%s）：%s" % (service, text))
        result = json.loads(text).get("result", {})
        items.extend(result.get(key, []))
        if "LimitedBy" not in result:
            return items
        offset = int(result["LimitedBy"])
    sys.exit("分页超过 %d 页，中止以防点数耗尽" % max_pages)

# ---------------------------------------------------------------- 业务命令

def cmd_account(_args):
    payload = {"method": "get", "params": {"FieldNames": ["Login", "ClientId", "Currency", "ClientInfo", "Type", "CreatedAt"]}}
    status, headers, text = post("clients", payload)
    emit(status, headers, json.dumps(json.loads(text), ensure_ascii=False, indent=2), _args.out)


def resolve_campaign_ids(args):
    ids = normalize_ids(getattr(args, "campaign_ids", ""))
    if ids:
        return ids
    campaigns = service_get_all("campaigns", {}, ["Id"])
    ids = [item["Id"] for item in campaigns]
    if not ids:
        sys.exit("账号没有广告系列，请直接指定 --campaign-ids")
    print("自动解析 campaign ids: %s" % ids, file=sys.stderr)
    return ids


def cmd_generic_list(service):
    def handler(args):
        custom = [x.strip() for x in (getattr(args, "fields", "") or "").split(",") if x.strip()]
        fields = custom or FIELDS[service]
        if service == "campaigns":
            extra = {"TextCampaignFieldNames": ["BiddingStrategy", "Settings", "CounterIds"]}
            items = service_get_all("campaigns", {}, fields, args.limit, extra_params=extra)
        elif service in NEEDS_FILTER:
            ids = resolve_campaign_ids(args)
            extra = None
            if service == "ads":
                extra = {"TextAdFieldNames": ["Title", "Title2", "Text", "Href", "Mobile", "DisplayUrlPath", "VCardId", "SitelinkSetId"]}
            items = service_get_all(service, {"CampaignIds": ids}, fields, args.limit, extra_params=extra)
        else:
            sys.exit("不支持的服务：%s" % service)
        emit(200, {}, json.dumps({"result": {RESULT_KEYS[service]: items}, "count": len(items)},
                                 ensure_ascii=False, indent=2), args.out)
    return handler


def run_report_request(report_type, fields, report_name, date_range, date_from, date_to):
    params = {
        "SelectionCriteria": {},
        "FieldNames": fields,
        "ReportName": report_name,
        "ReportType": report_type,
        "DateRangeType": date_range,
        "Format": "TSV",
        "IncludeVAT": "NO",
        "IncludeDiscount": "NO",
    }
    if date_range == "CUSTOM_DATE":
        if not (date_from and date_to):
            sys.exit("CUSTOM_DATE 需要 --date-from 与 --date-to")
        params["SelectionCriteria"] = {"DateFrom": date_from, "DateTo": date_to}
    extra = {"skipReportSummary": "true", "returnMoneyInMicros": "false"}
    for attempt in range(1, 6):
        status, headers, text = post("reports", {"params": params}, extra)
        if status == 200:
            note_units(headers)
            return text
        if status in (201, 202):
            retry = get_header(headers, "retryIn") or "2"
            try:
                wait = min(max(int(retry), 1), 30)
            except ValueError:
                wait = 2
            print("报告生成中，%s 秒后重试（%d/5）" % (wait, attempt), file=sys.stderr)
            time.sleep(wait)
            continue
        if status >= 500:
            print("服务端错误 HTTP %s，5 秒后重试（%d/5）" % (status, attempt), file=sys.stderr)
            time.sleep(5)
            continue
        # 400 等客户端错误：立即失败，绝不重试
        sys.exit("报表请求被拒绝（HTTP %s）：%s" % (status, text))
    sys.exit("报告未在限定次数内生成；用相同 --report-name 重跑")


def cmd_report(args):
    report_type, default_fields = REPORT_PRESETS[args.report_type]
    fields = [item.strip() for item in (args.fields or "").split(",") if item.strip()] or default_fields
    stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    name = args.report_name or ("acq-%s-%s" % (args.report_type, stamp))
    text = run_report_request(report_type, fields, name, args.date_range, args.date_from, args.date_to)
    emit(200, {}, text, args.out)


def cmd_diagnose_structure(args):
    campaigns = service_get_all("campaigns", {}, FIELDS["campaigns"])
    campaign_ids = [item["Id"] for item in campaigns] or [0]
    # 注意：AdGroups/Keywords 的空 SelectionCriteria 会静默返回空结果，必须按 CampaignIds 过滤
    adgroups = service_get_all("adgroups", {"CampaignIds": campaign_ids}, FIELDS["adgroups"])
    keywords = service_get_all("keywords", {"CampaignIds": campaign_ids}, ["Id", "CampaignId"])
    by_campaign = {}
    for group in adgroups:
        entry = by_campaign.setdefault(group["CampaignId"], {"adgroups": 0, "keywords": 0, "draft": 0})
        entry["adgroups"] += 1
        if group.get("Status") == "DRAFT":
            entry["draft"] += 1
    for word in keywords:
        if word["CampaignId"] in by_campaign:
            by_campaign[word["CampaignId"]]["keywords"] += 1
    rows = []
    for campaign in campaigns:
        stats = by_campaign.get(campaign["Id"], {"adgroups": 0, "keywords": 0, "draft": 0})
        rows.append({
            "campaignId": campaign["Id"], "name": campaign["Name"], "type": campaign.get("Type"),
            "state": campaign.get("State"), "status": campaign.get("Status"),
            "adGroups": stats["adgroups"], "draftAdGroups": stats["draft"],
            "keywords": stats["keywords"],
        })
    print(json.dumps({"generatedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                      "campaigns": rows}, ensure_ascii=False, indent=2))


def cmd_diagnose_keywords(args):
    fields = ["CriteriaId", "Criteria", "AdGroupId", "CampaignId", "Impressions", "Clicks", "Cost"]
    stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    text = run_report_request("CRITERIA_PERFORMANCE_REPORT", fields,
                              "acq-diag-kw-" + stamp, "CUSTOM_DATE", args.start_date, args.end_date)
    _, rows = parse_tsv(text)
    campaign_ids = resolve_campaign_ids(args)
    keywords = service_get_all("keywords", {"CampaignIds": campaign_ids},
                               ["Id", "Keyword", "Bid", "ContextBid", "State", "Status"])
    bids = {item["Id"]: item for item in keywords}
    findings = []
    for row in rows:
        cost = to_float(row.get("Cost"))
        clicks = to_int(row.get("Clicks"))
        impressions = to_int(row.get("Impressions"))
        ctr = clicks * 100.0 / impressions if impressions else 0.0
        if cost < args.min_cost:
            continue
        if clicks == 0 or ctr < args.min_ctr:
            keyword_id = to_int(row.get("CriteriaId"))
            info = bids.get(keyword_id, {})
            findings.append({
                "keywordId": keyword_id, "keyword": row.get("Criteria"),
                "campaignId": to_int(row.get("CampaignId")), "adGroupId": to_int(row.get("AdGroupId")),
                "impressions": impressions, "clicks": clicks, "ctr": round(ctr, 2),
                "cost": cost, "searchBid": micros_to_money(info.get("Bid")),
                "state": info.get("State"), "status": info.get("Status"),
                "reason": "zero-click" if clicks == 0 else "low-ctr",
            })
    findings.sort(key=lambda item: -item["cost"])
    print(json.dumps({"period": [args.start_date, args.end_date],
                      "thresholds": {"minCost": args.min_cost, "minCtr": args.min_ctr},
                      "reviewQueue": findings,
                      "note": "review 队列仅供建议，不得据此直接改词"}, ensure_ascii=False, indent=2))


def cmd_diagnose_search_terms(args):
    fields = ["Query", "AdGroupId", "CampaignId", "Impressions", "Clicks", "Cost"]
    stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    text = run_report_request("SEARCH_QUERY_PERFORMANCE_REPORT", fields,
                              "acq-diag-sq-" + stamp, "CUSTOM_DATE", args.start_date, args.end_date)
    _, rows = parse_tsv(text)
    findings = []
    for row in rows:
        cost = to_float(row.get("Cost"))
        clicks = to_int(row.get("Clicks"))
        if cost >= args.min_cost and clicks == 0:
            findings.append({
                "query": row.get("Query"), "campaignId": to_int(row.get("CampaignId")),
                "adGroupId": to_int(row.get("AdGroupId")),
                "impressions": to_int(row.get("Impressions")), "cost": cost,
            })
    findings.sort(key=lambda item: -item["cost"])
    print(json.dumps({"period": [args.start_date, args.end_date],
                      "reviewQueue": findings,
                      "note": "候选否定词仅供人工复核，不得自动写入"}, ensure_ascii=False, indent=2))

# ---------------------------------------------------------------- 受控写操作

def load_plan(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        sys.exit("无法读取 plan 文件 %s：%s" % (path, exc))


def fetch_keywords_by_ids(ids):
    if not ids:
        return []
    return service_get_all("keywords", {"Ids": ids}, ["Id", "Keyword", "State", "Status", "Bid", "ContextBid"])


def fetch_autotarget_settings(ids):
    if not ids:
        return []
    payload = {"method": "get", "params": {
        "SelectionCriteria": {"Ids": ids},
        "FieldNames": ["Id", "Keyword", "State", "Status", "AdGroupId", "CampaignId", "AutotargetingCategories"],
        "AutotargetingSettingsCategoriesFieldNames": ["Exact", "Narrow", "Alternative", "Accessory", "Broader"],
        "AutotargetingSettingsBrandOptionsFieldNames": ["WithoutBrands", "WithAdvertiserBrand", "WithCompetitorsBrand"],
        "Page": {"Limit": 1000, "Offset": 0},
    }}
    status, headers, text = post("keywords", payload)
    note_units(headers)
    data = json.loads(text)
    if status >= 400 or data.get("error"):
        raise RuntimeError("Keywords.get autotarget settings failed: " + text[:800])
    return data.get("result", {}).get("Keywords", [])


def fetch_campaign_strategy(ids):
    """读取系列当前竞价策略与周预算，用于 dry-run 快照和事后复查。"""
    if not ids:
        return []
    payload = {"method": "get", "params": {
        "SelectionCriteria": {"Ids": ids},
        "FieldNames": ["Id", "Name", "Status", "State", "Type"],
        "TextCampaignFieldNames": ["BiddingStrategy"],
        "Page": {"Limit": 1000, "Offset": 0},
    }}
    status, headers, text = post("campaigns", payload)
    note_units(headers)
    data = json.loads(text)
    if status >= 400 or data.get("error"):
        raise RuntimeError("Campaigns.get strategy failed: " + text[:800])
    return data.get("result", {}).get("Campaigns", [])


def fetch_group_keywords(ad_group_id):
    """读取某个广告组现有（非自动定向）关键词，用于新增前去重。"""
    payload = {"method": "get", "params": {
        "SelectionCriteria": {"AdGroupIds": [ad_group_id]},
        "FieldNames": ["Id", "Keyword", "AdGroupId", "State", "Status"],
        "Page": {"Limit": 10000, "Offset": 0},
    }}
    status, headers, text = post("keywords", payload)
    note_units(headers)
    data = json.loads(text)
    if status >= 400 or data.get("error"):
        raise RuntimeError("Keywords.get by AdGroupIds failed: " + text[:800])
    return [k["Keyword"] for k in data.get("result", {}).get("Keywords", [])
            if k.get("Keyword") != "---autotargeting"]


def fetch_campaign_counters(ids):
    """读取系列已绑定的 Metrica 计数器；CounterIds=null 表示未绑定，转化无法归因。"""
    if not ids:
        return []
    payload = {"method": "get", "params": {
        "SelectionCriteria": {"Ids": ids},
        "FieldNames": ["Id", "Name", "Status", "State"],
        "TextCampaignFieldNames": ["CounterIds"],
        "Page": {"Limit": 1000, "Offset": 0},
    }}
    status, headers, text = post("campaigns", payload)
    note_units(headers)
    data = json.loads(text)
    if status >= 400 or data.get("error"):
        raise RuntimeError("Campaigns.get CounterIds failed: " + text[:800])
    return data.get("result", {}).get("Campaigns", [])


def build_api_payload(op):
    kind = op["type"]
    if kind in ("keyword-suspend", "keyword-resume"):
        method = "suspend" if kind == "keyword-suspend" else "resume"
        return "keywords", {"method": method, "params": {"SelectionCriteria": {"Ids": op["ids"]}}}
    if kind == "keyword-bid":
        # v5 出价必须走 Bids.set 服务；注意搜索出价字段名是 Bid（不是 SearchBid）
        item = {"KeywordId": op["id"]}
        if "searchBid" in op:
            item["Bid"] = money_to_micros(op["searchBid"])
        if "contextBid" in op:
            item["ContextBid"] = money_to_micros(op["contextBid"])
        return "bids", {"method": "set", "params": {"Bids": [item]}}
    if kind == "negative-add":
        return "adgroups", {"method": "update", "params": {"AdGroups": [
            {"Id": op["adGroupId"], "NegativeKeywords": {"Items": op["words"]}}]}}
    if kind in ("autotarget-strict", "autotarget-alternative-on"):
        alternative = "YES" if kind == "autotarget-alternative-on" else "NO"
        settings = {
            "Categories": {"Exact": "YES", "Narrow": "YES", "Alternative": alternative, "Accessory": "NO", "Broader": "NO"},
            "BrandOptions": {"WithoutBrands": "YES", "WithAdvertiserBrand": "YES", "WithCompetitorsBrand": "NO"},
        }
        return "keywords", {"method": "update", "params": {"Keywords": [
            {"Id": item_id, "AutotargetingSettings": settings} for item_id in op["ids"]]}}
    if kind == "adgroup-regions":
        return "adgroups", {"method": "update", "params": {"AdGroups": [
            {"Id": item_id, "RegionIds": op["regionIds"]} for item_id in op["ids"]]}}
    if kind == "ad-moderate":
        return "ads", {"method": "moderate", "params": {"SelectionCriteria": {"Ids": op["ids"]}}}
    if kind in ("campaign-resume", "campaign-suspend"):
        method = "resume" if kind == "campaign-resume" else "suspend"
        return "campaigns", {"method": method, "params": {"SelectionCriteria": {"Ids": op["ids"]}}}
    if kind == "campaign-startdate":
        return "campaigns", {"method": "update", "params": {"Campaigns": [
            {"Id": item_id, "StartDate": op["startDate"]} for item_id in op["ids"]]}}
    if kind == "campaign-budget":
        # HIGHEST_POSITION（手动出价）不支持周预算，必须切到 WB_MAXIMUM_CLICKS 才能设 WeeklySpendLimit。
        search = {"BiddingStrategyType": "WB_MAXIMUM_CLICKS",
                  "WbMaximumClicks": {"WeeklySpendLimit": money_to_micros(op["weeklyLimit"]),
                                      "BudgetType": "WEEKLY_BUDGET"}}
        if "bidCeiling" in op:
            search["WbMaximumClicks"]["BidCeiling"] = money_to_micros(op["bidCeiling"])
        return "campaigns", {"method": "update", "params": {"Campaigns": [
            {"Id": item_id, "TextCampaign": {"BiddingStrategy": {
                "Search": search, "Network": {"BiddingStrategyType": "SERVING_OFF"}}}}
            for item_id in op["ids"]]}}
    if kind == "keyword-add":
        return "keywords", {"method": "add", "params": {"Keywords": [
            {"AdGroupId": op["adGroupId"], "Keyword": term} for term in op["keywords"]]}}
    if kind == "campaign-counter":
        return "campaigns", {"method": "update", "params": {"Campaigns": [
            {"Id": item_id, "TextCampaign": {"CounterIds": {"Items": op["counterIds"]}}}
            for item_id in op["ids"]]}}
    if kind == "autotarget-custom":
        # 逐项指定类别，用于“保留精准+替代、关闭宽泛/相关/竞品”这类比预设更细的组合。
        cats = op["categories"]
        settings = {
            "Categories": {
                "Exact": cats.get("Exact", "YES"),
                "Narrow": cats.get("Narrow", "YES"),
                "Alternative": cats.get("Alternative", "NO"),
                "Accessory": cats.get("Accessory", "NO"),
                "Broader": cats.get("Broader", "NO"),
            },
            "BrandOptions": {
                "WithoutBrands": op.get("WithoutBrands", "YES"),
                "WithAdvertiserBrand": op.get("WithAdvertiserBrand", "YES"),
                "WithCompetitorsBrand": op.get("WithCompetitorsBrand", "NO"),
            },
        }
        return "keywords", {"method": "update", "params": {"Keywords": [
            {"Id": item_id, "AutotargetingSettings": settings} for item_id in op["ids"]]}}
    raise ValueError("unknown op type")


def current_snapshot(plan):
    snapshot = []
    for op in plan["operations"]:
        if op["type"] in ("keyword-suspend", "keyword-resume"):
            snapshot.append({"operation": op, "current": fetch_keywords_by_ids(op["ids"])})
        elif op["type"] == "keyword-bid":
            snapshot.append({"operation": op, "current": fetch_keywords_by_ids([op["id"]])})
        elif op["type"] == "negative-add":
            groups = service_get_all("adgroups", {"Ids": [op["adGroupId"]]},
                                     ["Id", "Name", "NegativeKeywords"])
            existing = []
            for group in groups:
                existing = (group.get("NegativeKeywords") or {}).get("Items", [])
            merged = sorted(set(existing) | set(op["words"]))
            snapshot.append({"operation": op, "existingNegatives": existing, "mergedNegatives": merged})
        elif op["type"] in ("autotarget-strict", "autotarget-alternative-on"):
            snapshot.append({"operation": op, "current": fetch_autotarget_settings(op["ids"])})
        elif op["type"] == "adgroup-regions":
            groups = service_get_all("adgroups", {"Ids": op["ids"]},
                                     ["Id", "CampaignId", "Name", "Status", "ServingStatus", "RegionIds"])
            snapshot.append({"operation": op, "current": groups})
        elif op["type"] == "ad-moderate":
            ads = service_get_all("ads", {"Ids": op["ids"]},
                                  ["Id", "CampaignId", "AdGroupId", "Status", "State", "Type"])
            snapshot.append({"operation": op, "current": ads})
        elif op["type"] in ("campaign-resume", "campaign-suspend", "campaign-startdate"):
            campaigns = service_get_all("campaigns", {"Ids": op["ids"]},
                                        ["Id", "Name", "StartDate", "Status", "State"])
            snapshot.append({"operation": op, "current": campaigns})
        elif op["type"] == "campaign-budget":
            snapshot.append({"operation": op, "current": fetch_campaign_strategy(op["ids"])})
        elif op["type"] == "keyword-add":
            existing = fetch_group_keywords(op["adGroupId"])
            snapshot.append({"operation": op, "existingKeywords": existing})
        elif op["type"] == "autotarget-custom":
            snapshot.append({"operation": op, "current": fetch_autotarget_settings(op["ids"])})
        elif op["type"] == "campaign-counter":
            snapshot.append({"operation": op, "current": fetch_campaign_counters(op["ids"])})
    return snapshot


def cmd_write_dry_run(args):
    plan = load_plan(args.plan)
    errors = validate_plan(plan)
    if errors:
        sys.exit("plan 校验失败：\n  - " + "\n  - ".join(errors))
    snapshot = current_snapshot(plan)
    payloads = []
    for entry in snapshot:
        op = entry["operation"]
        if op["type"] == "negative-add":
            payloads.append({"operation": op,
                             "api": {"service": "adgroups", "method": "update",
                                     "payload": {"AdGroups": [{"Id": op["adGroupId"],
                                                               "NegativeKeywords": {"Items": entry["mergedNegatives"]}}]}},
                             "existingNegatives": entry["existingNegatives"],
                             "mergedNegatives": entry["mergedNegatives"]})
        elif op["type"] == "keyword-add":
            existing = [x.lower() for x in entry["existingKeywords"]]
            dup = [t for t in op["keywords"] if t.lower() in existing]
            payloads.append({"operation": op,
                             "api": {"service": "keywords", "method": "add",
                                     "payload": build_api_payload(op)[1]["params"]},
                             "existingKeywords": entry["existingKeywords"],
                             "alreadyPresent": dup})
        else:
            service, payload = build_api_payload(op)
            payloads.append({"operation": op, "api": {"service": service, "payload": payload},
                             "current": entry["current"]})
    print(json.dumps({
        "mode": "dry-run",
        "confirmationToken": confirmation_token(plan),
        "preview": payloads,
        "notice": "以上为将要发送的真实 API payload；确认无误后用 write execute --confirm 执行",
    }, ensure_ascii=False, indent=2))


def append_audit(record):
    os.makedirs(HOME_STORE, exist_ok=True)
    with open(AUDIT_PATH, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def cmd_write_execute(args):
    plan = load_plan(args.plan)
    if args.confirm != confirmation_token(plan):
        sys.exit("确认 token 不匹配；请先运行 write dry-run 获取 token")
    results = []
    for op in plan["operations"]:
        service, payload = build_api_payload(op)
        # 2026-11-24 17:00 修复：negative-add 的 adgroups.update 是「整表覆盖」语义，
        # 原实现只发 op["words"]，会把组内已有否定词全部抹掉（本次曾误删 4 组共 83 条）。
        # 这里改为先读现有列表、与新增词合并后再写，与 dry-run 预览保持一致。
        if op["type"] == "negative-add":
            groups = service_get_all("adgroups", {"Ids": [op["adGroupId"]]},
                                     ["Id", "Name", "NegativeKeywords"])
            existing = []
            for group in groups:
                existing = (group.get("NegativeKeywords") or {}).get("Items", [])
            merged = sorted(set(existing) | set(op["words"]))
            payload = {"method": "update", "params": {"AdGroups": [
                {"Id": op["adGroupId"], "NegativeKeywords": {"Items": merged}}]}}
        status, headers, text = post(service, payload)
        note_units(headers)
        results.append({"operation": op, "httpStatus": status,
                        "requestId": get_header(headers, "RequestId"), "response": json.loads(text)})
    verification = []
    for op in plan["operations"]:
        if op["type"] in ("keyword-suspend", "keyword-resume"):
            verification.append({"ids": op["ids"], "current": fetch_keywords_by_ids(op["ids"])})
        elif op["type"] == "keyword-bid":
            verification.append({"ids": [op["id"]], "current": fetch_keywords_by_ids([op["id"]])})
        elif op["type"] in ("autotarget-strict", "autotarget-alternative-on"):
            verification.append({"ids": op["ids"], "current": fetch_autotarget_settings(op["ids"])})
        elif op["type"] == "adgroup-regions":
            groups = service_get_all("adgroups", {"Ids": op["ids"]},
                                     ["Id", "CampaignId", "Name", "Status", "ServingStatus", "RegionIds"])
            verification.append({"ids": op["ids"], "current": groups})
        elif op["type"] == "ad-moderate":
            ads = service_get_all("ads", {"Ids": op["ids"]},
                                  ["Id", "CampaignId", "AdGroupId", "Status", "State", "Type"])
            verification.append({"ids": op["ids"], "current": ads})
        elif op["type"] in ("campaign-resume", "campaign-suspend", "campaign-startdate"):
            campaigns = service_get_all("campaigns", {"Ids": op["ids"]},
                                        ["Id", "Name", "StartDate", "Status", "State"])
            verification.append({"ids": op["ids"], "current": campaigns})
        elif op["type"] == "campaign-budget":
            verification.append({"ids": op["ids"], "current": fetch_campaign_strategy(op["ids"])})
        elif op["type"] == "keyword-add":
            verification.append({"adGroupId": op["adGroupId"],
                                 "current": fetch_group_keywords(op["adGroupId"])})
        elif op["type"] == "autotarget-custom":
            verification.append({"ids": op["ids"], "current": fetch_autotarget_settings(op["ids"])})
        elif op["type"] == "campaign-counter":
            verification.append({"ids": op["ids"], "current": fetch_campaign_counters(op["ids"])})
    record = {"timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
              "operations": [op["type"] for op in plan["operations"]],
              "results": results, "verification": verification}
    append_audit(record)
    print(json.dumps(record, ensure_ascii=False, indent=2))

# ---------------------------------------------------------------- 地域字典

def emit_json(obj, out_path=""):
    text = json.dumps(obj, ensure_ascii=False, indent=2)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("已写入 " + out_path, file=sys.stderr)
    else:
        print(text)


def cmd_dictionary_geo_regions(args):
    status, headers, text = post("dictionaries", {
        "method": "get", "params": {"DictionaryNames": ["GeoRegions"]}})
    note_units(headers)
    if status >= 400:
        sys.exit("Dictionaries.get 失败（HTTP %s）：%s" % (status, text[:800]))
    regions = json.loads(text).get("result", {}).get("GeoRegions", [])
    flt = [x.strip().lower() for x in (getattr(args, "filter", "") or "").split(",") if x.strip()]
    if flt:
        regions = [r for r in regions
                   if any(f in str(r.get("GeoRegionName", "")).lower() for f in flt)]
    emit_json({"count": len(regions), "regions": [
        {"id": r.get("GeoRegionId"), "name": r.get("GeoRegionName"),
         "type": r.get("GeoRegionType"), "parentId": r.get("ParentId")}
        for r in regions]}, args.out)


# ---------------------------------------------------------------- 草稿导入（draft-only）
# 设计约束：只调用 add，绝不发送 moderate / resume / unarchive / delete / State / 出价。
# 链式依赖：campaigns.add -> adgroups.add -> ads.add / keywords.add，用 ref 映射真实 Id。

IMPORT_LIMITS = {"title": 56, "title2": 30, "text": 81, "href": 1024}
IMPORT_BATCH = 100
IMPORT_STAGES = 4
# Yandex error 5002: 只允许 字母(拉丁/西里尔/土耳其)、数字、引号、方括号、- + ! 与空格
IMPORT_ALLOWED_EXTRA = set(' "[]-+!')


def import_char_ok(ch):
    if ch in IMPORT_ALLOWED_EXTRA or ch.isdigit():
        return True
    o = ord(ch)
    return (0x41 <= o <= 0x5A or 0x61 <= o <= 0x7A or
            0xC0 <= o <= 0x17F or   # Latin-1 + Latin Extended-A (Turkish)
            0x400 <= o <= 0x52F)    # Cyrillic + supplements (RU/UA/BY/KZ)


def import_bad_chars(text):
    return sorted({ch for ch in str(text) if not import_char_ok(ch)})


def validate_import_plan(plan):
    errors = []
    if not isinstance(plan, dict) or plan.get("mode") != "draft-only":
        return ["mode 必须为 'draft-only'"]
    sd = str(plan.get("startDate", ""))
    if not (len(sd) == 10 and sd[4] == "-" and sd[7] == "-" and sd.replace("-", "").isdigit()):
        errors.append("startDate 必须为 YYYY-MM-DD")
    camps = plan.get("campaigns")
    if not isinstance(camps, list) or not camps:
        return errors + ["campaigns 必须是非空数组"]
    seen_c, seen_g, names = set(), set(), set()
    for ci, c in enumerate(camps):
        cl = "campaigns[%d]" % ci
        for key in ("ref", "name"):
            if not c.get(key):
                errors.append("%s 缺少 %s" % (cl, key))
        if c.get("ref") in seen_c:
            errors.append("%s ref 重复：%s" % (cl, c.get("ref")))
        seen_c.add(c.get("ref"))
        if c.get("name") in names:
            errors.append("%s name 重复：%s" % (cl, c.get("name")))
        names.add(c.get("name"))
        if not isinstance(c.get("regionIds"), list) or not c["regionIds"]:
            errors.append("%s 缺少 regionIds" % cl)
        groups = c.get("groups")
        if not isinstance(groups, list) or not groups:
            errors.append("%s 缺少 groups" % cl)
            continue
        for gi, g in enumerate(groups):
            gl = "%s.groups[%d]" % (cl, gi)
            for key in ("ref", "name"):
                if not g.get(key):
                    errors.append("%s 缺少 %s" % (gl, key))
            if g.get("ref") in seen_g:
                errors.append("%s ref 重复" % gl)
            seen_g.add(g.get("ref"))
            ad = g.get("ad") or {}
            for field, limit in IMPORT_LIMITS.items():
                val = str(ad.get(field, "") or "")
                if not val:
                    errors.append("%s ad.%s 为空" % (gl, field))
                elif len(val) > limit:
                    errors.append("%s ad.%s 长度 %d > %d：%s" % (gl, field, len(val), limit, val))
            if not str(ad.get("href", "")).startswith("https://"):
                errors.append("%s ad.href 必须是 https URL" % gl)
            for word in str(ad.get("title", "")).split():
                if len(word) > 22:
                    errors.append("%s 主标题单词超 22 字符：%s" % (gl, word))
            kws = g.get("keywords")
            if not isinstance(kws, list) or not kws:
                errors.append("%s keywords 为空" % gl)
            else:
                for term in kws:
                    if len(str(term).split()) > 7:
                        errors.append("%s 关键词超 7 个单词：%s" % (gl, term))
                    bad = import_bad_chars(term)
                    if bad:
                        errors.append("%s 关键词含非法字符 %s：%s（API 5002）" % (gl, bad, term))
            for neg in g.get("negativeKeywords", []):
                if len(str(neg).split()) > 7:
                    errors.append("%s 否定词超 7 个单词：%s" % (gl, neg))
                bad = import_bad_chars(neg)
                if bad:
                    errors.append("%s 否定词含非法字符 %s：%s（API 5002）" % (gl, bad, neg))
    return errors


def load_resume(path):
    if not path:
        return {}, None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        sys.exit("无法读取 --resume-from：%s" % exc)
    if data.get("status") != "PARTIAL":
        sys.exit("--resume-from 需要 status=PARTIAL 的结果文件")
    return dict(data.get("createdIds") or {}), data.get("failedStage")


def skipped_stages(plan, id_map):
    """只有该阶段所有 ref 都已有真实 Id 时才跳过；阶段 3/4 无 Id 记录，永不跳过。"""
    skip = set()
    if id_map and all("campaign:" + c["ref"] in id_map for c in plan["campaigns"]):
        skip.add(1)
    if id_map and all("group:" + g["ref"] in id_map
                      for c in plan["campaigns"] for g in c["groups"]):
        skip.add(2)
    return skip


def verify_resume(plan, id_map):
    expected = {c["name"]: id_map["campaign:" + c["ref"]] for c in plan["campaigns"]}
    live = service_get_all("campaigns", {"Ids": list(expected.values())},
                           ["Id", "Name", "State", "Status"])
    by_id = {x.get("Id"): x for x in live}
    for name, cid in expected.items():
        if cid not in by_id:
            sys.exit("resume 校验失败：campaign %s (%s) 不存在" % (name, cid))
        if by_id[cid].get("Name") != name:
            sys.exit("resume 校验失败：ID %s 名称不匹配（期望 %s，实际 %s）" %
                     (cid, name, by_id[cid].get("Name")))
    return [by_id[cid] for cid in expected.values()]


def import_conflicts(plan):
    existing = service_get_all("campaigns", {}, ["Id", "Name", "State", "Status"])
    wanted = {c["name"] for c in plan["campaigns"]}
    return ([c for c in existing if c.get("Name") in wanted], existing)


def build_import_stages(plan, id_map):
    def cid(ref):
        return id_map.get("campaign:" + ref, "${campaign:%s}" % ref)

    def gid(ref):
        return id_map.get("group:" + ref, "${group:%s}" % ref)

    camps = [{
        "Name": c["name"],
        "StartDate": plan["startDate"],
        "TextCampaign": {"BiddingStrategy": {
            "Search": {"BiddingStrategyType": "HIGHEST_POSITION"},
            "Network": {"BiddingStrategyType": "SERVING_OFF"}}},
    } for c in plan["campaigns"]]
    stages = [("campaigns", "Campaigns", camps,
               ["campaign:" + c["ref"] for c in plan["campaigns"]])]

    groups, grefs = [], []
    for c in plan["campaigns"]:
        for g in c["groups"]:
            groups.append({
                "Name": g["name"],
                "CampaignId": cid(c["ref"]),
                "RegionIds": g.get("regionIds") or c["regionIds"],
                "NegativeKeywords": {"Items": g.get("negativeKeywords", [])},
            })
            grefs.append("group:" + g["ref"])
    stages.append(("adgroups", "AdGroups", groups, grefs))

    ads = []
    for c in plan["campaigns"]:
        for g in c["groups"]:
            ad = g["ad"]
            ads.append({"AdGroupId": gid(g["ref"]), "TextAd": {
                "Title": ad["title"], "Title2": ad["title2"], "Text": ad["text"],
                "Href": ad["href"], "Mobile": "NO"}})
    stages.append(("ads", "Ads", ads, []))

    kws = []
    for c in plan["campaigns"]:
        for g in c["groups"]:
            for term in g["keywords"]:
                kws.append({"AdGroupId": gid(g["ref"]), "Keyword": term})
    stages.append(("keywords", "Keywords", kws, []))
    return stages


def import_batches(items, refs):
    if not items:
        return []
    return [(items[i:i + IMPORT_BATCH], refs[i:i + IMPORT_BATCH])
            for i in range(0, len(items), IMPORT_BATCH)]


def import_payloads(plan, id_map):
    out = []
    for si, (service, key, items, refs) in enumerate(build_import_stages(plan, id_map)):
        for bi, (batch, brefs) in enumerate(import_batches(items, refs)):
            out.append({"stage": si + 1, "batch": bi + 1, "service": service,
                        "payload": {"method": "add", "params": {key: batch}},
                        "refTargets": brefs})
    return out


def import_counts(plan):
    groups = [g for c in plan["campaigns"] for g in c["groups"]]
    return {"campaigns": len(plan["campaigns"]), "adGroups": len(groups),
            "ads": len(groups), "keywords": sum(len(g["keywords"]) for g in groups)}


def cmd_import_dry_run(args):
    plan = load_plan(args.plan)
    errors = validate_import_plan(plan)
    if errors:
        sys.exit("plan 校验失败：\n  - " + "\n  - ".join(errors))
    conflicts, existing = import_conflicts(plan)
    resume_map, failed_stage = load_resume(getattr(args, "resume_from", ""))
    skip = skipped_stages(plan, resume_map)
    payloads = [p for p in import_payloads(plan, resume_map) if p["stage"] not in skip]
    emit_json({
        "mode": "dry-run", "planMode": plan["mode"],
        "confirmationToken": confirmation_token(plan),
        "startDate": plan["startDate"], "counts": import_counts(plan),
        "existingCampaigns": [{"Id": c.get("Id"), "Name": c.get("Name"),
                               "State": c.get("State")} for c in existing],
        "nameConflicts": conflicts,
        "resume": {"source": getattr(args, "resume_from", "") or None,
                   "failedStage": failed_stage, "skippedStages": sorted(skip),
                   "knownIds": len(resume_map)},
        "deliveryGuards": [
            "只调用 add；绝不发送 moderate / resume / unarchive / delete",
            "不传 State 字段（Campaigns.add 也不接受）",
            "不设词级出价、不充值",
            "add 后 campaign/ad 默认 Status=DRAFT；StartDate 为未来日期作为二次保险",
        ],
        "pending": "确认后用 import execute --confirm TOKEN 执行（续跑需再带 --resume-from）",
        "payloads": payloads,
    }, args.out)
    if conflicts and not resume_map:
        print("警告：检测到同名系列，execute 会拒绝执行（除非带 --resume-from）", file=sys.stderr)


def cmd_import_execute(args):
    plan = load_plan(args.plan)
    if args.confirm != confirmation_token(plan):
        sys.exit("确认 token 不匹配；请先运行 import dry-run")
    errors = validate_import_plan(plan)
    if errors:
        sys.exit("plan 校验失败：\n  - " + "\n  - ".join(errors))
    resume_map, _failed = load_resume(getattr(args, "resume_from", ""))
    if resume_map:
        verify_resume(plan, resume_map)
    else:
        conflicts, _before = import_conflicts(plan)
        if conflicts:
            sys.exit("同名系列已存在，中止以免重复创建：%s" %
                     ", ".join("%s(%s)" % (c.get("Name"), c.get("Id")) for c in conflicts))
    id_map, log = dict(resume_map), []
    skip = skipped_stages(plan, id_map)
    stamp = datetime.datetime.now().isoformat(timespec="seconds")

    def abort(reason, stage):
        record = {"timestamp": stamp, "mode": "import/draft-only", "status": "PARTIAL",
                  "reason": reason, "failedStage": stage, "stages": log,
                  "createdIds": id_map,
                  "rollbackHint": "已创建对象可用 campaigns.delete 清理；本次未执行任何删除"}
        append_audit(record)
        emit_json(record, args.out)
        sys.exit("阶段 %s 失败，已中止后续阶段；见上方 partial 记录" % stage)

    for stage_idx in range(IMPORT_STAGES):
        if stage_idx + 1 in skip:
            log.append({"stage": stage_idx + 1, "skipped": True,
                        "reason": "--resume-from 已提供该阶段全部对象 ID"})
            continue
        service, key, items, refs = build_import_stages(plan, id_map)[stage_idx]
        for batch, brefs in import_batches(items, refs):
            payload = {"method": "add", "params": {key: batch}}
            status, headers, text = post(service, payload)
            note_units(headers)
            try:
                resp = json.loads(text)
            except ValueError:
                resp = {}
            results = resp.get("result", {}).get("AddResults", [])
            api_error = resp.get("error")
            failed = [r for r in results if r.get("Errors")]
            log.append({"stage": stage_idx + 1, "service": service,
                        "sent": len(batch), "httpStatus": status,
                        "requestId": get_header(headers, "RequestId"),
                        "createdIds": [r.get("Id") for r in results if r.get("Id")],
                        "errors": api_error or [r["Errors"] for r in failed],
                        # 与 batch 按索引一一对齐（保留空列表），否则无法回溯是哪条词触发警告
                        "warnings": [r.get("Warnings", []) for r in results],
                        "items": [b.get("Keyword") or b.get("Name") for b in batch]})
            if status >= 400 or api_error or failed or len(results) != len(batch):
                abort("HTTP %s / %s" % (status, text[:400]), stage_idx + 1)
            for ref, result in zip(brefs, results):
                if result.get("Id"):
                    id_map[ref] = result["Id"]

    new_cids = [id_map["campaign:" + c["ref"]] for c in plan["campaigns"]]
    check = service_get_all("campaigns", {"Ids": new_cids},
                            ["Id", "Name", "State", "Status", "StartDate"])
    serving = [c for c in check if c.get("State") == "ON"]
    new_gids = [id_map["group:" + g["ref"]] for c in plan["campaigns"] for g in c["groups"]]
    ads_check = []
    for i in range(0, len(new_gids), 1000):
        ads_check += service_get_all("ads", {"AdGroupIds": new_gids[i:i + 1000]},
                                     ["Id", "AdGroupId", "Status", "Type"])
    not_draft = [a for a in ads_check if a.get("Status") != "DRAFT"]
    record = {
        "timestamp": stamp, "mode": "import/draft-only", "status": "OK",
        "startDate": plan["startDate"], "counts": import_counts(plan),
        "resumedFrom": getattr(args, "resume_from", "") or None,
        "skippedStages": sorted(skip),
        "stages": log, "createdCampaignIds": new_cids,
        "verification": {
            "campaigns": check,
            "campaignsWithStateON": serving,
            "adsTotal": len(ads_check),
            "adsNotDraft": not_draft,
        },
        "rollbackHint": "清理用 campaigns.delete（会连带删除组/广告/词）；本次未执行任何删除",
    }
    append_audit(record)
    emit_json(record, args.out)
    if serving or not_draft:
        print("警告：检测到 State=ON 或非 DRAFT 广告，请立即人工核查", file=sys.stderr)


# ---------------------------------------------------------------- CLI 装配

def add_common(parser):
    parser.add_argument("--sandbox", action="store_true", help="使用沙箱端点")
    parser.add_argument("--client-login", default="", help="代理 token 指定的广告主登录名")
    parser.add_argument("--out", default="", help="输出文件路径（UTF-8），留空打印到终端")


def build_parser():
    parser = argparse.ArgumentParser(prog="cli.py", description="Yandex Direct API v5 acquisition CLI")
    top = parser.add_subparsers(dest="group")

    p_account = top.add_parser("account")
    sub = p_account.add_subparsers(dest="action", required=True)
    p_get = sub.add_parser("get")
    add_common(p_get)
    p_get.set_defaults(func=cmd_account)

    for name, service in (("campaign", "campaigns"), ("adgroup", "adgroups"), ("ad", "ads"), ("keyword", "keywords")):
        p = top.add_parser(name)
        sub = p.add_subparsers(dest="action", required=True)
        p_list = sub.add_parser("list", parents=[])
        add_common(p_list)
        p_list.add_argument("--campaign-ids", default="", help="逗号分隔 CampaignId；留空自动解析全部")
        p_list.add_argument("--limit", type=int, default=10000)
        p_list.add_argument("--fields", default="", help="逗号分隔 FieldNames；留空用内置预设")
        p_list.set_defaults(func=cmd_generic_list(service))

    p_report = top.add_parser("report")
    add_common(p_report)
    p_report.add_argument("--report-type", choices=sorted(REPORT_PRESETS), default="campaign")
    p_report.add_argument("--date-range", default="LAST_30_DAYS",
                          help="LAST_30_DAYS / ALL_TIME / CUSTOM_DATE 等")
    p_report.add_argument("--date-from", default="")
    p_report.add_argument("--date-to", default="")
    p_report.add_argument("--fields", default="", help="逗号分隔字段，留空用预设")
    p_report.add_argument("--report-name", default="", help="报告名，留空自动生成（需唯一）")
    p_report.set_defaults(func=cmd_report)

    p_diag = top.add_parser("diagnose")
    sub = p_diag.add_subparsers(dest="action", required=True)

    p_struct = sub.add_parser("structure")
    add_common(p_struct)
    p_struct.set_defaults(func=cmd_diagnose_structure)

    p_kw = sub.add_parser("keywords")
    add_common(p_kw)
    p_kw.add_argument("--campaign-ids", default="")
    p_kw.add_argument("--start-date", required=True)
    p_kw.add_argument("--end-date", required=True)
    p_kw.add_argument("--min-cost", type=float, default=0.0)
    p_kw.add_argument("--min-ctr", type=float, default=1.0, help="CTR 百分比阈值，默认 1.0")
    p_kw.set_defaults(func=cmd_diagnose_keywords)

    p_sq = sub.add_parser("search-terms")
    add_common(p_sq)
    p_sq.add_argument("--start-date", required=True)
    p_sq.add_argument("--end-date", required=True)
    p_sq.add_argument("--min-cost", type=float, default=0.0)
    p_sq.set_defaults(func=cmd_diagnose_search_terms)

    p_write = top.add_parser("write")
    sub = p_write.add_subparsers(dest="action", required=True)
    p_dry = sub.add_parser("dry-run")
    add_common(p_dry)
    p_dry.add_argument("--plan", required=True, help="plan JSON 文件路径")
    p_dry.set_defaults(func=cmd_write_dry_run)
    p_exec = sub.add_parser("execute")
    add_common(p_exec)
    p_exec.add_argument("--plan", required=True)
    p_exec.add_argument("--confirm", required=True, help="dry-run 输出的确认 token")
    p_exec.set_defaults(func=cmd_write_execute)

    p_dict = top.add_parser("dictionary")
    sub = p_dict.add_subparsers(dest="action", required=True)
    p_geo = sub.add_parser("geo-regions")
    add_common(p_geo)
    p_geo.add_argument("--filter", default="", help="按名称过滤，逗号分隔，大小写不敏感")
    p_geo.set_defaults(func=cmd_dictionary_geo_regions)

    p_import = top.add_parser("import", help="draft-only 批量创建（系列/组/广告/词，绝不投放）")
    sub = p_import.add_subparsers(dest="action", required=True)
    p_idry = sub.add_parser("dry-run")
    add_common(p_idry)
    p_idry.add_argument("--plan", required=True, help="import plan JSON")
    p_idry.add_argument("--resume-from", default="", help="PARTIAL 结果文件，用于续跑")
    p_idry.set_defaults(func=cmd_import_dry_run)
    p_iexec = sub.add_parser("execute")
    add_common(p_iexec)
    p_iexec.add_argument("--plan", required=True)
    p_iexec.add_argument("--confirm", required=True, help="import dry-run 输出的确认 token")
    p_iexec.add_argument("--resume-from", default="", help="PARTIAL 结果文件，用于续跑")
    p_iexec.set_defaults(func=cmd_import_execute)

    return parser


def main():
    args = build_parser().parse_args()
    STATE["sandbox"] = bool(getattr(args, "sandbox", False))
    STATE["client_login"] = getattr(args, "client_login", "") or ""
    args.func(args)


if __name__ == "__main__":
    main()
