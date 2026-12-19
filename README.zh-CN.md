[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

# 电商竞品价格与库存自动监控工具

[![CI](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml)
[![Portfolio](https://img.shields.io/badge/作品集官网-mrhusiling.github.io-6B21A8?style=flat-square)](https://mrhusiling.github.io)

> **自动对比公开电商目录不同时间点的价格与库存快照，精准捕获降价、涨价与缺货变动，输出双页签对比 Excel（`.xlsx`）以及可直接推送 Slack / Discord 的告警 JSON。**

---

## 执行过程演示与成品预览

![Live Execution Demo](assets/demo.gif)

### 变动前后对比（Day 1 vs Day 2 快照 → 差异告警表）

![Before and After Preview](assets/preview.png)

> **隐私与合规说明**：样例品牌与商品标签已采用 `**` 脱敏，实际项目仅监控公开免登录网页并遵守礼貌请求频率。

---

## 适用客户与业务痛点

| 客户角色 | 人工痛点 | 自动化效果 |
| :--- | :--- | :--- |
| **独立站 / 亚马逊卖家** | 每天人工打开几十上百个竞品链接检查降价或断货 | 自动计算 `$` 差价与库存状态变化，秒级生成告警 JSON |
| **电商选品与运营** | 长期留存供应商目录历史价格缺少规范台账 | 每次运行输出双 Sheet `.xlsx`（差异表 + 当前全量目录） |
| **采购与供应链团队** | 关键物料悄悄断货直到下单才发现 | 第一时间标红 `Out of Stock` 变动提醒备货 |

---

## 核心功能与流程图

```mermaid
flowchart LR
    A["Day 1 商品快照 HTML"] --> C["SKU 差异对比引擎"]
    B["Day 2 商品快照 HTML"] --> C
    C --> D{"价格或库存有变动?"}
    D -- "否" --> E["仅保留在当前全量目录 Sheet"]
    D -- "是" --> F["标记 PRICE_DROP / PRICE_INCREASE / STOCK"]
    F --> G["双 Sheet 成品 .xlsx + webhook_alert.json"]
```

- **精准事件识别**：自动区分 `PRICE_DROP`（降价）、`PRICE_INCREASE`（涨价）、`NEW_SKU`（新品）与 `STOCK` 库存状态切换。
- **双页签成品 Excel**：把需要立刻处理的 `Price & Stock Diff` 与全量 `Current Catalog` 分页隔离。
- **无缝对接通知流**：生成结构化 `webhook_alert.json`，可直接接入 Slack、Discord、n8n 或邮件告警。

---

## 核心代码片段

```python
def compute_diff(day1: dict[str, dict], day2: dict[str, dict]) -> list[dict]:
    diffs: list[dict] = []
    for sku, curr in day2.items():
        prev = day1.get(sku)
        if not prev:
            diffs.append({**curr, "prev_price": None, "delta_usd": 0.0, "event": "NEW_SKU"})
            continue
        delta = round(curr["price_usd"] - prev["price_usd"], 2)
        stock_changed = curr["stock"] != prev["stock"]
        if delta == 0 and not stock_changed:
            continue
        event_parts = []
        if delta < 0:
            event_parts.append("PRICE_DROP")
        elif delta > 0:
            event_parts.append("PRICE_INCREASE")
        if stock_changed:
            event_parts.append(f"STOCK:{prev['stock']}->{curr['stock']}")
        diffs.append({**curr, "prev_price": prev["price_usd"], "delta_usd": delta, "event": " | ".join(event_parts)})
    return diffs
```

---

## 快速运行与单元测试

```bash
pip install -r requirements.txt
python monitor.py
python -m unittest discover -s tests -v
```

---

## 免费试测 20 个 SKU 监控样例

前往 [mrhusiling.github.io](https://mrhusiling.github.io/#estimator) 发送最多 20 个公开商品链接，即可先免费获得**价格/库存变动试测报表**。
