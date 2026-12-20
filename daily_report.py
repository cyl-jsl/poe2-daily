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

import builds
import feedback
import filter_overlay
import mechanics
import streamers
import upgrades
import site_builder
import verify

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
    p = os.path.join(ROOT, "overrides.json")  # 手動修正永遠優先
    if os.path.exists(p):
        m.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if not k.startswith("_")})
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
                "chg7_raw": spark.get("totalChange"),  # 相對 base 通貨的漲跌
                "base": ln.get("maxVolumeCurrency"),
            })
        time.sleep(1.5)
    return rows, rates


def to_divine_change(rows):
    """poe.ninja 的 7 日漲跌是相對各自主要交易通貨算的；統一換算成相對神聖石。"""
    cur = {r["id"]: r for r in rows if r["type"] == "Currency"}

    def chg(r, depth=0):
        if r["id"] == "divine":
            return 0.0
        x = r.get("chg7_raw")
        if x is None or depth > 3:
            return None
        base = r.get("base")
        if base in (None, "divine"):
            return x
        b = cur.get(base)
        bc = chg(b, depth + 1) if b else None
        return None if bc is None else ((1 + x / 100) * (1 + bc / 100) - 1) * 100

    for r in rows:
        r["chg7"] = chg(r)


def fmt_price(div, ex_per_div):
    if div is None:
        return "-"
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
    to_divine_change(rows)

    thr = float(cfg.get("pickup_threshold_ex", 1.0))
    minvol = float(cfg.get("min_volume_div", 20.0))
    by_name = {}
    for r in rows:
        by_name.setdefault(r["tw"], r)
        by_name.setdefault(r["en"], r)
    watch_rows = [by_name[w] for w in cfg.get("watch", []) if w in by_name]
    top = sorted(rows, key=lambda r: -r["div"])[:20]
    liquid = [r for r in rows if r["vol"] >= minvol and r["chg7"] is not None]
    up = sorted(liquid, key=lambda r: -r["chg7"])[:15]

    # 官方掛單交叉驗證：關注清單 → 最值錢 → 漲最多
    order = [r["id"] for r in watch_rows + top + up]
    # 官方交易 API 似乎有沒公開的總限流（約 30 次就鎖 10 分鐘），所以隔天輪流：
    # 單數日驗證兌換所物品，雙數日驗證傳承輔助寶石；沒驗證的那類沿用前一份快照的官方價。
    gem_day = dt.date.fromisoformat(today).toordinal() % 2 == 0
    if gem_day:
        n_ok, vstatus = verify.verify_by_search(league, rows, rates, int(cfg.get("max_gem_checks", 12)))
        vstatus = f"今天驗證傳承輔助寶石，{vstatus}"
    else:
        n_ok, vstatus = verify.verify(league, rows, rates, order, int(cfg.get("max_verify_calls", 30)))
        vstatus = f"今天驗證兌換所物品，{vstatus}"
    pd_, pv = load_prev(today)
    n_carry = verify.carry(rows, pv, pd_)
    if n_carry:
        vstatus += f"；另有 {n_carry} 項沿用 {pd_} 的官方價"

    upg = upgrades.run(ROOT, league, rates, rows)  # 共用官方交易 API 的額度，放在驗證之後
    try:
        fb = feedback.parse(feedback.fetch(), today)
    except Exception as e:  # 回饋讀不到不影響報告
        print("feedback:", e)
        fb = []
    pins = feedback.apply(rows, fb)
    try:
        st = streamers.run(ROOT, today)
    except Exception as e:
        print("streamers:", e)
        st = None

    try:
        bstat = builds.with_change(ROOT, today, builds.fetch(league))
    except Exception as e:  # 構築統計抓不到不影響報告
        print("builds:", e)
        bstat = None

    os.makedirs(os.path.join(ROOT, "snapshots"), exist_ok=True)
    prev_date, prev = load_prev(today)
    json.dump({"date": today, "league": league, "rates": rates, "rows": rows, "builds": bstat},
              open(os.path.join(ROOT, "snapshots", f"{today}.json"), "w", encoding="utf-8"),
              ensure_ascii=False)

    P = lambda r: fmt_price(r["div"], ex_per_div)

    def O(r):  # 官方欄位
        if r.get("flag") == "不在兌換所":
            return "不在兌換所"
        if r.get("id") in verify.CORE:
            return "（基準通貨）"
        if "off" not in r:
            return "未驗證"
        if r["off"] is None:
            return "無掛單"
        few = "（掛單少，僅供參考）" if r["flag"] == "掛單少" else ""
        few += f"（{r['stale']}）" if r.get("stale") else ""
        mark = f" ⚠{r['flag']}" if r["flag"] in ("高估", "低估") else ""
        return f"{fmt_price(r['off'], ex_per_div)}{mark}{few}"

    S = []  # (title, note, header, rows)
    if watch_rows or cfg.get("watch"):
        wr = [[r["tw"], r["cat"], P(r), O(r), pct(r["chg7"])] for r in watch_rows]
        wr += [[w, "-", "查不到", "-", "-"] for w in cfg.get("watch", []) if w not in by_name]
        S.append(("你的關注清單", "在 watchlist.json 增減。",
                  ["物品", "類別", "poe.ninja", "官方最低掛單", "7 日"], wr))

    S.append(("最值錢 20 項", "地上看到一定要撿。標 ⚠ 的表示 poe.ninja 跟官方掛單差超過 2 倍，請以官方為準。",
              ["物品", "英文", "類別", "poe.ninja", "官方最低掛單", "7 日"],
              [[r["tw"], r["en"], r["cat"], P(r), O(r), pct(r["chg7"])] for r in top]))

    hot = sorted(rows, key=lambda r: -r["vol"])[:15]
    S.append(("poe.ninja 估計交易額最大 15 項",
              "交易額＝poe.ninja 的量×估價（神聖石），僅供參考：成對交易會重複計算，估價錯時也會跟著失真。",
              ["物品", "類別", "poe.ninja", "估計交易額", "7 日"],
              [[r["tw"], r["cat"], P(r), f"{r['vol']:.0f}", pct(r["chg7"])] for r in hot]))

    up_ok = [r for r in up if r.get("flag") not in ("高估", "無掛單")][:10]
    down = sorted(liquid, key=lambda r: r["chg7"])[:10]
    S.append(("7 日漲最多", f"相對神聖石計算；只算估計交易額 ≥ {minvol:g} 神聖石，並排除官方掛單對不上的。",
              ["物品", "類別", "poe.ninja", "官方最低掛單", "7 日"],
              [[r["tw"], r["cat"], P(r), O(r), pct(r["chg7"])] for r in up_ok]))
    S.append(("7 日跌最多", "相對神聖石計算。手上有的話考慮早點賣。",
              ["物品", "類別", "poe.ninja", "7 日"],
              [[r["tw"], r["cat"], P(r), pct(r["chg7"])] for r in down]))

    if prev:
        moves = []
        for r in rows:
            p = prev.get((r["type"], r["id"]))
            if p and p["div"] > 0 and r["vol"] >= minvol:
                moves.append((r["div"] / p["div"] - 1, r, p))
        moves.sort(key=lambda x: -abs(x[0]))
        S.append((f"跟上次（{prev_date}）比變動最大", "相對神聖石計算。",
                  ["物品", "類別", "上次", "現在", "變動"],
                  [[r["tw"], r["cat"], fmt_price(p["div"], ex_per_div), P(r), pct(c * 100)]
                   for c, r, p in moves[:10]]))

    pick = []
    for t, label in TYPES:
        cat = [r for r in rows if r["type"] == t]
        skip = sorted([r for r in cat if round(r["ex"], 1) < thr], key=lambda r: r["div"])
        sus = [r["tw"] for r in cat if r.get("flag") == "高估" and r not in skip]
        if cat:
            pick.append([label, f"{len(cat) - len(skip)} / {len(cat)}",
                         "、".join(r["tw"] for r in skip) or "（全部值得撿）",
                         "、".join(sus) or "-"])
    S.insert(0, upgrades.section(upg, lambda d: fmt_price(d, ex_per_div)))
    mech = mechanics.rank(rows)
    if fb:
        S.append(feedback.section(fb))
    if st:
        S.append(streamers.section(st))

    S.append((f"撿取門檻：低於 {thr:g} 崇高石的可以不撿",
              "清單以外的同類物品都值得撿。「價格可疑」是 poe.ninja 高估、官方實際便宜很多的，做過濾器時不要當成高價。",
              ["類別", "值得撿 / 總數", "可以不撿", "價格可疑"], pick))

    flagged = sum(1 for r in rows if r.get("flag") in ("高估", "低估"))  # 掛單少的不算
    head = (f"賽季 {league}｜{today}｜1 神聖石 = {ex_per_div:.0f} 崇高石"
            f" = {rates.get('chaos', 0):.1f} 混沌石｜共 {len(rows)} 項｜"
            f"官方掛單驗證 {n_ok} 項（{vstatus}），其中 {flagged} 項對不上")
    ctx = {"rows": rows, "league": league, "ex_per_div": ex_per_div, "m": m, "rates": rates,
           "today": today, "n_ok": n_ok, "vstatus": vstatus, "flagged": flagged,
           "watch": [r["id"] for r in watch_rows], "watch_missing": [w for w in cfg.get("watch", []) if w not in by_name],
           "top": [r["id"] for r in top], "up": [r["id"] for r in up_ok], "down": [r["id"] for r in down],
           "minvol": minvol, "thr": thr, "builds": bstat, "upgrades": upg, "upgrades_cfg": upgrades.load(ROOT),
           "feedback": fb, "pins": sorted(pins), "streamers": st, "mech": mech}
    return today, head, S, ctx


def add_filter(cfg, today, S, ctx):
    """產生 docs/overlay.filter，並在報告加一段摘要。"""
    t2_ex = float(cfg.get("filter_t2_ex", 20))
    watch = set(cfg.get("filter_highlight", [])) | set(ctx.get("pins", []))  # 關注＋回饋「漏撿」的物品
    uniques, tablets = [], []
    for t in filter_overlay.UNIQUE_TYPES:
        try:
            got = fetch("stash/current/item/overview", {"league": ctx["league"], "type": t}).get("lines", [])
            uniques += got
            tablets += got if t == "UniqueTablets" else []
        except Exception as e:  # 傳奇裝抓不到不影響其他規則
            print("uniques:", t, e)
        time.sleep(1.5)
    utext, usum = filter_overlay.build_unique_rules(uniques, set(ctx["m"]))
    ctx["uniques"] = usum
    ctx["tablets"] = mechanics.tablets(tablets, ctx["m"])
    S.insert(1, mechanics.section(ctx["mech"], ctx["tablets"], lambda d: fmt_price(d, ctx["ex_per_div"])))
    bases = upgrades.load(ROOT).get("bases", {}).get("names", [])
    text, summary, tiers = filter_overlay.build_overlay(
        ctx["rows"], today, ctx["league"], t2_ex / ctx["ex_per_div"], watch, set(ctx["m"]), utext,
        filter_overlay.build_base_rules(bases))
    site = os.path.join(ROOT, "docs")
    os.makedirs(site, exist_ok=True)
    open(os.path.join(site, "overlay.filter"), "w", encoding="utf-8", newline="\n").write(text)
    ctx.update(filter_summary=summary, filter_tiers=tiers, t2_ex=t2_ex)
    tw = {r["en"]: r["tw"] for r in ctx["rows"]}
    rows = [[k, str(v)] for k, v in summary.items()]
    for name in ("T0 頂級", "T1 高價"):
        if tiers.get(name):
            rows.append([f"{name} 物品", "、".join(tw.get(n, n) for n in tiers[name][:40])])
    S.append(("今天的過濾器疊加規則",
              f"T0 ≥ 20 神聖石、T1 ≥ 2 神聖石、T2 ≥ {t2_ex:g} 崇高石；被標「高估」的不升級。"
              "檔案：https://cyl-jsl.github.io/poe2-daily/overlay.filter",
              ["分級", "數量 / 物品"], rows))


def pct(v):
    return "-" if v is None else f"{v:+.0f}%"


def to_md(head, S):
    out = ["# PoE2 每日行情報告", "", head, "",
           "> 價格：poe.ninja 估價，並以官方交易所線上掛單（最低 5 筆的中位數）交叉驗證；不含傳奇裝備。只讀資料，沒有交易。", ""]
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
         "<p class='note'>價格：poe.ninja 估價，並以官方交易所線上掛單（最低 5 筆的中位數）交叉驗證；不含傳奇裝備。只讀資料，沒有交易。</p>"]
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
    today, head, S, ctx = build(cfg)
    add_filter(cfg, today, S, ctx)
    rep = os.path.join(ROOT, "reports")
    os.makedirs(rep, exist_ok=True)
    md = to_md(head, S)
    open(os.path.join(rep, f"{today}.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(rep, "latest.md"), "w", encoding="utf-8").write(md)
    page = to_html(head, S)
    open(os.path.join(rep, f"{today}.html"), "w", encoding="utf-8").write(page)
    open(os.path.join(rep, "latest.html"), "w", encoding="utf-8").write(page)
    site_builder.publish(ROOT, today, page, ctx, cfg)
    print(os.path.join(rep, f"{today}.html"))


if __name__ == "__main__":
    sys.exit(main())
