#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yandex-acquisition 纯函数单元测试（无网络调用）。

运行：python tests/test_cli.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))

import cli  # noqa: E402


class TestMoney(unittest.TestCase):
    def test_to_micros(self):
        self.assertEqual(cli.money_to_micros(0.6712), 671200)
        self.assertEqual(cli.money_to_micros(7409.91), 7409910000)
        self.assertEqual(cli.money_to_micros(0), 0)

    def test_from_micros(self):
        self.assertAlmostEqual(cli.micros_to_money(7409910000), 7409.91)
        self.assertIsNone(cli.micros_to_money("abc"))

    def test_to_float_handles_space_and_comma(self):
        self.assertEqual(cli.to_float(" 331 864 "), 331864.0)
        self.assertEqual(cli.to_float("7409,91"), 7409.91)
        self.assertEqual(cli.to_float("n/a"), 0.0)

    def test_to_int(self):
        self.assertEqual(cli.to_int("11039"), 11039)
        self.assertEqual(cli.to_int(""), 0)


class TestIds(unittest.TestCase):
    def test_normalize_ids(self):
        self.assertEqual(cli.normalize_ids("29685287,30766965"), [29685287, 30766965])
        self.assertEqual(cli.normalize_ids(" 29685287 30767003 "), [29685287, 30767003])
        self.assertEqual(cli.normalize_ids(""), [])
        self.assertEqual(cli.normalize_ids(None), [])
        self.assertEqual(cli.normalize_ids("abc,12"), [12])


class TestTsv(unittest.TestCase):
    SAMPLE = ('"kite-probe-alltime (2023-11-01 - 2026-11-10)"\n'
              'CampaignId\tCampaignName\tImpressions\tClicks\tCost\n'
              '29685287\tru.lisungroup.com Поиск\t331864\t11039\t7409.91\n')

    def test_parse_rows(self):
        header, rows = cli.parse_tsv(self.SAMPLE)
        self.assertEqual(header, ["CampaignId", "CampaignName", "Impressions", "Clicks", "Cost"])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["CampaignName"], "ru.lisungroup.com Поиск")
        self.assertEqual(rows[0]["Cost"], "7409.91")

    def test_parse_empty_report(self):
        header, rows = cli.parse_tsv('"r (range)"\nDate\tClicks\n')
        self.assertEqual(header, ["Date", "Clicks"])
        self.assertEqual(rows, [])

    def test_parse_blank(self):
        self.assertEqual(cli.parse_tsv(""), ([], []))


class TestPlan(unittest.TestCase):
    def test_valid_plan(self):
        plan = {"operations": [
            {"type": "keyword-suspend", "ids": [10939507929], "reason": "zero conversions"},
            {"type": "keyword-bid", "id": 10939507929, "searchBid": 0.55, "contextBid": 0.30},
            {"type": "negative-add", "adGroupId": 2900720812, "words": ["бесплатно"]},
            {"type": "keyword-resume", "ids": [10939507929]},
        ]}
        self.assertEqual(cli.validate_plan(plan), [])

    def test_invalid_types(self):
        plan = {"operations": [
            {"type": "keyword-suspend"},                          # 缺 ids
            {"type": "keyword-bid", "searchBid": 1},              # 缺整数 id
            {"type": "keyword-bid", "id": 1},                     # 缺出价
            {"type": "negative-add", "words": ["x"]},             # 缺 adGroupId
            {"type": "negative-add", "adGroupId": 1},             # 缺 words
            {"type": "keyword-delete", "ids": [1]},               # 未知类型
        ]}
        errors = cli.validate_plan(plan)
        self.assertEqual(len(errors), 6)

    def test_empty_plan(self):
        self.assertEqual(len(cli.validate_plan({"operations": []})), 1)
        self.assertEqual(len(cli.validate_plan(None)), 1)

    def test_token_stable_and_sensitive(self):
        plan_a = {"operations": [{"type": "keyword-suspend", "ids": [1]}]}
        plan_b = {"operations": [{"type": "keyword-suspend", "ids": [2]}]}
        self.assertEqual(cli.confirmation_token(plan_a), cli.confirmation_token(plan_a))
        self.assertNotEqual(cli.confirmation_token(plan_a), cli.confirmation_token(plan_b))
        self.assertEqual(len(cli.confirmation_token(plan_a)), 12)

    def test_canonical_deterministic(self):
        self.assertEqual(cli.canonical({"b": 1, "a": 2}), cli.canonical({"a": 2, "b": 1}))


class TestApiPayload(unittest.TestCase):
    def test_suspend_payload(self):
        service, payload = cli.build_api_payload({"type": "keyword-suspend", "ids": [7, 8]})
        self.assertEqual(service, "keywords")
        self.assertEqual(payload["method"], "suspend")
        self.assertEqual(payload["params"]["SelectionCriteria"]["Ids"], [7, 8])

    def test_bid_payload_micros(self):
        service, payload = cli.build_api_payload(
            {"type": "keyword-bid", "id": 9, "searchBid": 0.55, "contextBid": 0.3})
        self.assertEqual(service, "bids")
        item = payload["params"]["Bids"][0]
        self.assertEqual(item["KeywordId"], 9)
        self.assertEqual(item["Bid"], 550000)
        self.assertEqual(item["ContextBid"], 300000)

    def test_negative_payload(self):
        service, payload = cli.build_api_payload(
            {"type": "negative-add", "adGroupId": 5, "words": ["a", "b"]})
        self.assertEqual(service, "adgroups")
        self.assertEqual(payload["params"]["AdGroups"][0]["NegativeKeywords"]["Items"], ["a", "b"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
