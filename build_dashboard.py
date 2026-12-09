#!/usr/bin/env python3
"""Build northgate-vdr-ver-dashboard.html from dashboard_template.html.

This script only embeds files into the template: the vendored SheetJS and
Chart.js libraries, the workbook (base64), a "last updated" stamp, and the
trend history seeded from status_history.csv if it exists. All parsing,
cleaning, flagging, and metrics happen in the page's JavaScript, so the
initial view and a workbook loaded in the browser always produce the same
numbers. The page adds the embedded workbook's snapshot to the history when
it opens.

Usage:
    python3 build_dashboard.py [--workbook FILE.xlsx] [--out FILE.html]
"""
import argparse
import base64
import csv
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY_FIELDS = ["date", "vdr_implemented", "vdr_total", "ver_implemented",
                  "ver_total", "required_implemented", "required_total"]


def json_for_script(obj):
    return (json.dumps(obj, ensure_ascii=False)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


def load_history(path):
    if not path.exists():
        return []
    snapshots = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            if not row.get("date"):
                continue
            snap = {"date": row["date"]}
            for k in HISTORY_FIELDS[1:]:
                snap[k] = int(float(row[k])) if row.get(k) else 0
            snapshots.append(snap)
    return snapshots


def inline(template, token, content):
    if token not in template:
        raise SystemExit(f"Placeholder {token} not found in template")
    return template.replace(token, content, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workbook", default=str(HERE / "Northgate-Cloud-Services-VDR-VER-Requirements.xlsx"))
    ap.add_argument("--template", default=str(HERE / "dashboard_template.html"))
    ap.add_argument("--history", default=str(HERE / "status_history.csv"))
    ap.add_argument("--out", default=str(HERE / "northgate-vdr-ver-dashboard.html"))
    args = ap.parse_args()

    workbook = Path(args.workbook)
    template = Path(args.template).read_text(encoding="utf-8")
    sheetjs = (HERE / "vendor" / "xlsx.mini.min.js").read_text(encoding="utf-8")
    chartjs = (HERE / "vendor" / "chart.umd.min.js").read_text(encoding="utf-8")
    for name, code in (("SheetJS", sheetjs), ("Chart.js", chartjs)):
        if "</script" in code.lower():
            raise SystemExit(f"{name} contains '</script' and cannot be inlined safely")

    history = load_history(Path(args.history))
    meta = {
        "filename": workbook.name,
        "updated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "build",
    }

    html = template
    html = inline(html, "__WORKBOOK_B64__", base64.b64encode(workbook.read_bytes()).decode("ascii"))
    html = inline(html, "__META_JSON__", json_for_script(meta))
    html = inline(html, "__HISTORY_JSON__", json_for_script({"snapshots": history, "workbookSnapshotDate": None}))
    html = inline(html, "/*__VENDOR_SHEETJS__*/", sheetjs)
    html = inline(html, "/*__VENDOR_CHARTJS__*/", chartjs)

    out = Path(args.out)
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out.name} ({out.stat().st_size / 1024:.0f} KB) from {workbook.name}; "
          f"{len(history)} seeded history snapshot(s).")


if __name__ == "__main__":
    main()
