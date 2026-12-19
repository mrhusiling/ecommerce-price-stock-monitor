"""Compare public catalog price & stock snapshots, export diff Excel, and build webhook alerts."""

from __future__ import annotations

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path


class CatalogParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: dict[str, dict] = {}
        self._cur: dict | None = None
        self._field: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        cls = (dict(attrs).get("class") or "").split()
        if tag == "article" and "sku-card" in cls:
            self._cur = {}
        elif self._cur is not None and cls:
            for key in ("sku", "title", "brand", "price", "stock"):
                if key in cls:
                    self._field = key

    def handle_data(self, data: str) -> None:
        if self._cur is not None and self._field:
            self._cur[self._field] = self._cur.get(self._field, "") + data.strip()

    def handle_endtag(self, tag: str) -> None:
        if tag == "span" and self._field:
            self._field = None
        elif tag == "article" and self._cur is not None:
            sku = self._cur.get("sku", "").strip()
            if sku:
                price = float(re.sub(r"[^0-9.]", "", self._cur.get("price", "0")) or 0)
                self.items[sku] = {
                    "sku": sku,
                    "title": self._cur.get("title", ""),
                    "brand": self._cur.get("brand", ""),
                    "price_usd": round(price, 2),
                    "stock": self._cur.get("stock", ""),
                }
            self._cur = None


def parse_snapshot(html_text: str) -> dict[str, dict]:
    parser = CatalogParser()
    parser.feed(html_text)
    return parser.items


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
        diffs.append({
            **curr,
            "prev_price": prev["price_usd"],
            "delta_usd": delta,
            "event": " | ".join(event_parts),
        })
    return diffs


def export_report(diffs: list[dict], day2: dict[str, dict], out_xlsx: Path, out_webhook: Path) -> None:
    import openpyxl
    from openpyxl.styles import Font, PatternFill

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Price & Stock Diff"
    ws.append(["SKU", "Product", "Brand", "Prev Price", "Curr Price", "Delta ($)", "Stock", "Alert Event"])

    hdr_fill = PatternFill("solid", fgColor="0B132B")
    hdr_font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font

    drop_fill = PatternFill("solid", fgColor="DCFCE7")
    warn_fill = PatternFill("solid", fgColor="FEE2E2")

    for d in diffs:
        ws.append([d["sku"], d["title"], d["brand"], d["prev_price"], d["price_usd"], d["delta_usd"], d["stock"], d["event"]])
        r = ws.max_row
        for c in (4, 5, 6):
            if ws.cell(row=r, column=c).value is not None:
                ws.cell(row=r, column=c).number_format = "$#,##0.00"
        ev_cell = ws.cell(row=r, column=8)
        ev_cell.fill = drop_fill if "PRICE_DROP" in d["event"] else warn_fill

    ws.freeze_panes = "A2"
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = min(max(len(str(c.value or "")) for c in col) + 4, 42)

    cat = wb.create_sheet("Current Catalog")
    cat.append(["SKU", "Product", "Brand", "Price (USD)", "Stock"])
    for cell in cat[1]:
        cell.fill = PatternFill("solid", fgColor="0369A1")
        cell.font = hdr_font
    for item in day2.values():
        cat.append([item["sku"], item["title"], item["brand"], item["price_usd"], item["stock"]])
        cat.cell(row=cat.max_row, column=4).number_format = "$#,##0.00"
    for col in cat.columns:
        cat.column_dimensions[col[0].column_letter].width = min(max(len(str(c.value or "")) for c in col) + 4, 42)

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_xlsx)

    payload = {
        "alerts_count": len(diffs),
        "summary": f"{len(diffs)} price/stock changes detected across {len(day2)} tracked SKUs",
        "changes": diffs,
    }
    out_webhook.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Monitor public catalog price and stock changes.")
    ap.add_argument("--day1", type=Path, default=Path("sample_data/snapshot_day1.html"))
    ap.add_argument("--day2", type=Path, default=Path("sample_data/snapshot_day2.html"))
    ap.add_argument("--xlsx", type=Path, default=Path("sample_data/price_stock_diff.xlsx"))
    ap.add_argument("--webhook", type=Path, default=Path("sample_data/webhook_alert.json"))
    args = ap.parse_args()

    s1 = parse_snapshot(args.day1.read_text(encoding="utf-8"))
    s2 = parse_snapshot(args.day2.read_text(encoding="utf-8"))
    diffs = compute_diff(s1, s2)
    export_report(diffs, s2, args.xlsx, args.webhook)
    print(f"[DONE] Tracked {len(s2)} SKUs, found {len(diffs)} changes -> {args.xlsx}, {args.webhook}")


if __name__ == "__main__":
    main()
