"""PoE2 每日行情報告（國際服）。

資料來源：poe.ninja 官方支援的經濟 API（只讀，一天跑一次）。
譯名來源：pob4agents2 的離線港台資料。
輸出：reports/YYYY-MM-DD.md、reports/YYYY-MM-DD.html、reports/latest.html、snapshots/YYYY-MM-DD.json
"""
import datetime as dt
import html
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
API = "https://poe.ninja/poe2/api/economy"
UA = "poe2-daily-report/0.1"
TYPES = [
    ("Currency", "通貨"), ("Fragments", "碎片"), ("Runes", "符文"),
    ("SoulCores", "靈核"), ("Idols", "雕像"), ("Essences", "精華"),
    ("Ritual", "儀式"), ("Delirium", "譫妄"), ("Breach", "裂痕"),
    ("Abyss", "深淵"), ("Expedition", "探險"), ("Verisium", "維里西姆"),
    ("UncutGems", "未切割寶石"), ("LineageSupportGems", "傳承輔助寶石"),
]
TW_FILES = ["ggpk_display.json", "gems.json", "uniques.json", "items.json", "ui.json"]


def fetch(path, params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def load_tw():
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "pob4agents2", "engine",
                        "Data", "poe2", "zh-rTW")
    m = {}
    for f in TW_FILES:
        p = os.path.join(base, f)
        if not os.path.exists(p):
            continue
        entries = json.load(open(p, encoding="utf-8")).get("entries", {})
        if isinstance(entries, dict):
            for k, v in entries.items():
                if isinstance(v, str):
                    m.setdefault(k, v)
    if not m:  # 雲端沒有 pob2 離線資料，改讀隨 repo 附上的譯名表
        p = os.path.join(ROOT, "tw_names.json")
        if os.path.exists(p):
            m = json.load(open(p, encoding="utf-8"))
    return m


def export_tw():
    """在本機執行：把 pob2 離線譯名匯出成 tw_names.json，供雲端使用。"""
    m = load_tw()
    json.dump(dict(sorted(m.items())), open(os.path.join(ROOT, "tw_names.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print(f"tw_names.json: {len(m)} 項")


def tw(m, en):
    return m.get(en) or m.get(en.replace("'", "\u2019")) or en


def collect(league):
    rows, rates = [], {}
    for t, label in TYPES:
        d = fetch("exchange/current/overview", {"league": league, "type": t})
        if t == "Currency":
            rates = d.get("core", {}).get("rates", {})
        names = {i["id"]: i for i in d.get("items", [])}
        for ln in d.get("lines", []):
            it = names.get(ln["id"], {})
            spark = ln.get("sparkline") or {}
            rows.append({
                "id": ln["id"], "type": t, "cat": label,
                "en": it.get("name", ln["id"]),
                "div": ln.get("primaryValue") or 0.0,
                "vol": ln.get("volumePrimaryValue") or 0.0,
                "chg7": spark.get("totalChange"),
            })
        time.sleep(1.5)
    return rows, rates


def fmt_price(div, ex_per_div):
    if div >= 1:
        return f"{div:.1f} 神聖石"
    ex = div * ex_per_div
    return f"{ex:.1f} 崇高石" if ex >= 0.1 else f"{ex:.2f} 崇高石"


def load_prev(today):
    snap_dir = os.path.join(ROOT, "snapshots")
    if not os.path.isdir(snap_dir):
        return None, None
    files = sorted(f for f in os.listdir(snap_dir) if f.endswith(".json") and f[:10] < today)
    if not files:
        return None, None
    prev = json.load(open(os.path.join(snap_dir, files[-1]), encoding="utf-8"))
    return files[-1][:10], {(r["type"], r["id"]): r for r in prev["rows"]}


def build(cfg):
    league = cfg.get("league") or fetch("leagues", {})[0]["id"]
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date().isoformat()  # 台灣日期
    m = load_tw()
    rows, rates = collect(league)
    ex_per_div = rates.get("exalted") or 1.0
    for r in rows:
        r["tw"] = tw(m, r["en"])
        r["ex"] = r["div"] * ex_per_div

    os.makedirs(os.path.join(ROOT, "snapshots"), exist_ok=True)
    prev_date, prev = load_prev(today)
    json.dump({"date": today, "league": league, "rates": rates, "rows": rows},
              open(os.path.join(ROOT, "snapshots", f"{today}.json"), "w", encoding="utf-8"),
              ensure_ascii=False)

    thr = float(cfg.get("pickup_threshold_ex", 1.0))
    minvol = float(cfg.get("min_volume_div", 2.0))
    P = lambda r: fmt_price(r["div"], ex_per_div)
    S = []  # (title, note, header, rows)

    top = sorted(rows, key=lambda r: -r["div"])[:20]
    S.append(("最值錢 20 項", "地上看到一定要撿。價格是 poe.ninja 的成交估價。",
              ["物品", "英文", "類別", "價格", "7 日"],
              [[r["tw"], r["en"], r["cat"], P(r), pct(r["chg7"])] for r in top]))

    hot = sorted(rows, key=lambda r: -r["vol"])[:15]
    S.append(("交易量最大 15 項", "最好賣、最不用擔心賣不掉的東西（交易量以神聖石計）。",
              ["物品", "類別", "價格", "交易量", "7 日"],
              [[r["tw"], r["cat"], P(r), f"{r['vol']:.0f}", pct(r["chg7"])] for r in hot]))

    liquid = [r for r in rows if r["vol"] >= minvol and r["chg7"] is not None]
    up = sorted(liquid, key=lambda r: -r["chg7"])[:10]
    down = sorted(liquid, key=lambda r: r["chg7"])[:10]
    S.append(("7 日漲最多", f"只算交易量 ≥ {minvol:g} 神聖石的，排除沒人買賣的假漲幅。",
              ["物品", "類別", "價格", "7 日"],
              [[r["tw"], r["cat"], P(r), pct(r["chg7"])] for r in up]))
    S.append(("7 日跌最多", "手上有的話考慮早點賣。",
              ["物品", "類別", "價格", "7 日"],
              [[r["tw"], r["cat"], P(r), pct(r["chg7"])] for r in down]))

    if prev:
        moves = []
        for r in rows:
            p = prev.get((r["type"], r["id"]))
            if p and p["div"] > 0 and r["vol"] >= minvol:
                moves.append((r["div"] / p["div"] - 1, r, p))
        moves.sort(key=lambda x: -abs(x[0]))
        S.append((f"跟上次（{prev_date}）比變動最大", "",
                  ["物品", "類別", "上次", "現在", "變動"],
                  [[r["tw"], r["cat"], fmt_price(p["div"], ex_per_div), P(r), pct(c * 100)]
                   for c, r, p in moves[:10]]))

    pick = []
    for t, label in TYPES:
        cat = [r for r in rows if r["type"] == t]
        skip = sorted([r for r in cat if round(r["ex"], 1) < thr], key=lambda r: r["div"])
        if cat:
            pick.append([label, f"{len(cat) - len(skip)} / {len(cat)}",
                         "、".join(r["tw"] for r in skip) or "（全部值得撿）"])
    S.append((f"撿取門檻：低於 {thr:g} 崇高石的可以不撿", "清單以外的同類物品都值得撿。之後做疊加過濾器時，這份清單會直接變成「隱藏」規則。",
              ["類別", "值得撿 / 總數", "可以不撿"], pick))

    watch = cfg.get("watch", [])
    if watch:
        wr = []
        for w in watch:
            hit = [r for r in rows if w in (r["tw"], r["en"])]
            wr += [[r["tw"], r["cat"], P(r), pct(r["chg7"])] for r in hit] or [[w, "-", "查不到", "-"]]
        S.insert(0, ("你的關注清單", "在 watchlist.json 增減。",
                     ["物品", "類別", "價格", "7 日"], wr))

    head = (f"賽季 {league}｜{today}｜1 神聖石 = {ex_per_div:.0f} 崇高石"
            f" = {rates.get('chaos', 0):.1f} 混沌石｜共 {len(rows)} 項")
    return today, head, S


def pct(v):
    return "-" if v is None else f"{v:+.0f}%"


def to_md(head, S):
    out = ["# PoE2 每日行情報告", "", head, "",
           "> 資料來源 poe.ninja（成交估價，不含傳奇裝備）。只讀資料，沒有交易。", ""]
    for title, note, hdr, rows in S:
        out += [f"## {title}", ""] + ([note, ""] if note else [])
        out += ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
        out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]
    return "\n".join(out)


def to_html(head, S):
    css = ("body{font-family:system-ui,'Microsoft JhengHei',sans-serif;max-width:980px;margin:2rem auto;"
           "padding:0 1rem;background:#1b1b1b;color:#e6e6e6;line-height:1.6}"
           "h1{font-weight:500}h2{font-weight:500;margin-top:2rem;border-bottom:1px solid #333}"
           "table{border-collapse:collapse;width:100%;font-size:14px}"
           "td,th{padding:4px 8px;border-bottom:1px solid #2c2c2c;text-align:left}"
           "th{color:#9a9a9a;font-weight:500}.note{color:#9a9a9a;font-size:13px}"
           ".up{color:#7bc96f}.down{color:#e07070}")

    def cell(c):
        s = html.escape(str(c))
        if s.startswith("+") and s.endswith("%"):
            return f'<td class="up">{s}</td>'
        if s.startswith("-") and s.endswith("%"):
            return f'<td class="down">{s}</td>'
        return f"<td>{s}</td>"

    b = [f"<!DOCTYPE html><html lang='zh-Hant'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>PoE2 每日行情</title>"
         f"<style>{css}</style><h1>PoE2 每日行情報告</h1><p>{html.escape(head)}</p>"
         "<p class='note'>資料來源 poe.ninja（成交估價，不含傳奇裝備）。只讀資料，沒有交易。</p>"]
    for title, note, hdr, rows in S:
        b.append(f"<h2>{html.escape(title)}</h2>")
        if note:
            b.append(f"<p class='note'>{html.escape(note)}</p>")
        b.append("<table><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in hdr) + "</tr>")
        b += ["<tr>" + "".join(cell(c) for c in r) + "</tr>" for r in rows]
        b.append("</table>")
    return "".join(b)


def main():
    if "--export-tw" in sys.argv:
        return export_tw()
    cfg = json.load(open(os.path.join(ROOT, "watchlist.json"), encoding="utf-8"))
    today, head, S = build(cfg)
    rep = os.path.join(ROOT, "reports")
    os.makedirs(rep, exist_ok=True)
    md = to_md(head, S)
    open(os.path.join(rep, f"{today}.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(rep, "latest.md"), "w", encoding="utf-8").write(md)
    page = to_html(head, S)
    open(os.path.join(rep, f"{today}.html"), "w", encoding="utf-8").write(page)
    open(os.path.join(rep, "latest.html"), "w", encoding="utf-8").write(page)
    publish_site(today, page)
    print(os.path.join(rep, f"{today}.html"))


def publish_site(today, page):
    """GitHub Pages 網站：docs/index.html 是最新一份，底下附歷史報告連結。"""
    site = os.path.join(ROOT, "docs")
    os.makedirs(site, exist_ok=True)
    open(os.path.join(site, ".nojekyll"), "w").close()
    open(os.path.join(site, f"{today}.html"), "w", encoding="utf-8").write(page)
    days = sorted((f[:10] for f in os.listdir(site) if f[:4].isdigit() and f.endswith(".html")),
                  reverse=True)
    links = "".join(f"<li><a href='{d}.html' style='color:#8ab4f8'>{d}</a></li>" for d in days[:60])
    archive = f"<h2>歷史報告</h2><ul>{links}</ul>"
    open(os.path.join(site, "index.html"), "w", encoding="utf-8").write(page + archive)


if __name__ == "__main__":
    sys.exit(main())
