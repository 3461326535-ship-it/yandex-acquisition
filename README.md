# yandex-acquisition

LISUN 俄语站（ru.lisungroup.com）Yandex Direct 广告投放的分析脚本、报告与配置备份（2026-11 ~ 2026-12）。

## 目录

- `yandex-acquisition/` — Yandex Direct API 工具包
  - `scripts/cli.py` — 唯一的 API 入口（需要环境变量 `YD_TOKEN` 或 `~/.yandex-acquisition/token.txt`，仓库内不含任何令牌）
  - `SKILL.md`、`references/`、`tests/`
- `*.py` — 分析 / 核对脚本（报告、关键词、否词、转化归因等）
- `*.json` / `*.tsv` / `*.txt` — 报告与配置快照（投放数据，非机密）
- `yandex-feed.xml` — 已公开的 20 商品 feed 文件
- `russian-landing-map.json`、`russian-display-paths.json` — 20 条广告的俄语落地页与展示路径
- `deploy-yclid/` — yclid 捕获改造的部署文件备份（mu-plugin v1.9.2 + 主题 JS）

## 敏感信息排除

本仓库为公开备份，以下内容已通过 `.gitignore` 排除，不在版本库内：

- ERP 登录凭据（`erp-fetch-products.js`、`erp-probe*.js` 等）
- ERP 原始产品数据与成本价（`erp-products-raw.json`、`erp-*-map.*`、`feed-rows.json`、`feed-prices.txt`、`feed-view.txt`、`final-map-view.txt` 等）
- 含 ERP 成本价与定价公式的 feed 生成脚本（`build_feed.py`、`gen_feed_xml.py`、`final_erp_map.py`）
- 含历史报价/订单金额的产品范围分析（`product_scope_analysis.json`、`analyze_product_scope.py`）

原始文件仍保留在本地工作目录 `D:\20261126-cis-ads`，未删除。
