"""Writes as01_report.html and as01_trades_sep-dec2026.csv: AS 01 on the TradingView comparison period."""
import csv
import os

import as_view

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AS 01 backtest</title><style>
:root{--bg:#fff;--card:#f4f4f2;--text:#1a1a1a;--muted:#666;--line:#ddd;--good:#0a7d28;--bad:#c22f2f;--blue:#257de0}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--card:#222;--text:#eee;--muted:#999;--line:#333;--good:#3fbf62;--bad:#f07070;--blue:#4c9bf0}}
body{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 system-ui,sans-serif}main{max-width:1100px;margin:0 auto;padding:20px}
h1{font-size:20px;font-weight:500;margin:0 0 6px}.muted{color:var(--muted)}.good{color:var(--good)}.bad{color:var(--bad)}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:5px 6px;border-bottom:1px solid var(--line);text-align:right;font-weight:400}
td:first-child,th:first-child{text-align:left}
</style></head><body><main><h1>AS 01 BB MMS/MSS backtest</h1>@@BODY@@</main></body></html>"""


def main():
    cfg = dict(as_view.BASELINE)
    r = as_view.build(cfg)
    with open(os.path.join(HERE, "as01_report.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(PAGE.replace("@@BODY@@", r["html"]))
    with open(os.path.join(HERE, "as01_trades_sep-dec2026.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["no", "side", "entry_ist", "exit_ist", "entry_fill", "stop", "exit_price", "exit_reason", "score", "conditions", "pnl_usd", "fees_usd"])
        for t in r["trades"]:
            w.writerow([t[k] for k in ("no", "side", "entry", "exit", "fill", "stop", "exitPrice", "why", "score", "flags", "pnl", "fee")])
    print(r["n"], "trades", round(r["net"], 2), "net", round(r["netAfterFees"], 2), "after fees", r["matched"], "matched")


if __name__ == "__main__":
    main()
