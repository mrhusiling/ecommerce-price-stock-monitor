[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

<div dir="rtl">

# أداة مراقبة أسعار ومخزون التجارة الإلكترونية

</div>

[![CI](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml)
[![Portfolio](https://img.shields.io/badge/Portfolio-mrhusiling.github.io-6B21A8?style=flat-square)](https://mrhusiling.github.io)

<div dir="rtl">

> **مقارنة لقطات كتالوجات المتاجر العامة تلقائياً لاكتشاف انخفاض الأسعار أو ارتفاعها أو نفاد المخزون، مع تصدير ملف Excel منسق من ورقتي عمل وتنبيهات JSON جاهزة لـ Slack و Discord.**

---

## عرض التنفيذ الحي ومعاينة النتائج

</div>

![Live Execution Demo](assets/demo.gif)

<div dir="rtl">

### قبل المعالجة (مقارنة اليوم الأول باليوم الثاني) ← بعد المعالجة (تقرير الفروقات والتنبيهات)

</div>

![Before and After Preview](assets/preview.png)

<div dir="rtl">

> **ملاحظة الخصوصية:** تم إخفاء العلامات التجارية بالرمز `**` التزاماً بمعايير السرية. وتستهدف الأداة صفحات المنتجات العامة فقط.

---

## لمن هذا الحل وما المشكلات التي يعالجها؟

| الفئة المستهدفة | المشكلة اليدوية | النتيجة المؤتمتة |
| :--- | :--- | :--- |
| **تجار Shopify و Amazon** | فحص عشرات روابط المنافسين يومياً يدوياً لمراقبة الخصومات أو النفاد | رصد تغيّر السعر بالدولار وتغيّر المخزون وإرسال تنبيهات Webhook فورية |
| **فرق التسعير والتسويق** | الاحتفاظ بسجل منظم لتغيرات أسعار الموردين | ملف `.xlsx` من ورقتين (`Price & Stock Diff` و `Current Catalog`) |
| **فرق المشتريات** | اكتشاف نفاد القطع متأخراً عند محاولة الشراء | تنبيه مبكر بحالة `Out of Stock` مع تلوين تلقائي للحالات |

---

## المزايا ومخطط سير العمل

</div>

```mermaid
flowchart LR
    A["Day 1 Snapshot HTML"] --> C["SKU Diff Engine"]
    B["Day 2 Snapshot HTML"] --> C
    C --> D{"Price or Stock Changed?"}
    D -- "No" --> E["Keep in Current Catalog Tab"]
    D -- "Yes" --> F["Flag PRICE_DROP / PRICE_INCREASE / STOCK"]
    F --> G["2-Tab Styled .xlsx + webhook_alert.json"]
```

<div dir="rtl">

- **كشف تغيّر الأسعار والمخزون:** تمييز `PRICE_DROP` و `PRICE_INCREASE` و `NEW_SKU` وتحولات المخزون.
- **تقرير Excel من ورقتين:** فصل التغييرات العاجلة عن الكتالوج الكامل.
- **تنبيهات Webhook جاهزة:** إنشاء `webhook_alert.json` جاهز للربط مع Slack أو Discord أو n8n.

---

## مقتطف من الكود الأساسي

</div>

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

<div dir="rtl">

---

## التشغيل السريع والاختبارات

</div>

```bash
pip install -r requirements.txt
python monitor.py
python -m unittest discover -s tests -v
```

<div dir="rtl">

---

## اطلب تجربة مجانية لمراقبة 20 منتجاً

أرسل روابط حتى 20 منتجاً عاماً عبر [mrhusiling.github.io](https://mrhusiling.github.io/#estimator) لتحصل على **تقرير مراقبة تجريبي مجاني**.

</div>
