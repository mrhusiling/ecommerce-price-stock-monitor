[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

# E-Commerce Price & Stock Monitor

[![CI](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml)
[![Portfolio](https://img.shields.io/badge/Portfolio-mrhusiling.github.io-6B21A8?style=flat-square)](https://mrhusiling.github.io)
[![NDA Privacy](https://img.shields.io/badge/Privacy-NDA_Masked_(**)-0B132B?style=flat-square)](https://github.com/mrhusiling)

> **Automatically compare public e-commerce product snapshots to catch competitor price drops, price hikes, and stockouts—delivering a 2-tab Excel diff workbook plus Slack/Discord webhook JSON alerts.**

---

## Live Execution & Deliverable Preview

![Live Execution Demo](assets/demo.gif)

### Before (Day 1 vs Day 2 Catalog Snapshots) → After (Diff Report & Alerts)

![Before and After Preview](assets/preview.png)

> **NDA Privacy Notice:** Sample brands and catalog labels are masked with `**`. Production monitors target strictly public, non-gated catalog pages with polite request pacing.

---

## Who Needs This & Client Pain Points

| Client Profile | Manual Bottleneck | Automated Outcome |
| :--- | :--- | :--- |
| **Shopify / Amazon Sellers** | Manually checking 50–500 competitor URLs every morning for price undercuts or stockouts | Detects exact `$` delta & stock transitions and fires instant Slack/Discord JSON alerts |
| **E-Commerce Merchandising** | Maintaining historical price logs across supplier catalogs | Outputs 2-tab `.xlsx` (`Price & Stock Diff` + `Current Catalog`) ready for margin review |
| **Procurement Teams** | Missing out-of-stock hardware components until order checkout fails | Surfaces `Out of Stock` transitions immediately with green/red status highlighting |

---

## Features & Pipeline Architecture

```mermaid
flowchart LR
    A["Day 1 Snapshot HTML"] --> C["SKU Diff Engine"]
    B["Day 2 Snapshot HTML"] --> C
    C --> D{"Price or Stock Changed?"}
    D -- "No" --> E["Keep in Current Catalog Tab"]
    D -- "Yes" --> F["Flag PRICE_DROP / PRICE_INCREASE / STOCK"]
    F --> G["2-Tab Styled .xlsx + webhook_alert.json"]
```

- **Price Delta & Stock Transition Detection:** Flags `PRICE_DROP`, `PRICE_INCREASE`, `NEW_SKU`, and `STOCK:In Stock->Out of Stock`.
- **2-Tab Styled Excel Workbook:** Separates actionable changes (`Price & Stock Diff`) from the full `Current Catalog` snapshot.
- **Webhook-Ready JSON Payload:** Produces `webhook_alert.json` ready for Slack, Discord, n8n, or email triggers.

---

## Core Code Highlights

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

## Quick Start & Automated Tests

```bash
pip install -r requirements.txt
python monitor.py
python -m unittest discover -s tests -v
```

---

## Request a Free 20-SKU Monitor Prototype

Share up to 20 public product URLs at [mrhusiling.github.io](https://mrhusiling.github.io/#estimator) to test a **free sample price/stock report** before ordering.
