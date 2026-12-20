"""把每日行情轉成疊加在 NeverSink 過濾器最上方的規則（docs/overlay.filter）。

只「升級」今天值錢的可堆疊物品，不隱藏任何東西；其他物品照 NeverSink 原本的規則。
價格：有官方掛單驗證（3 筆以上）就用官方價，否則用 poe.ninja；被標「高估」的一律不升級。
"""
import re

UNCUT = re.compile(r"^(Uncut (?:Skill|Spirit|Support) Gem) \(Level (\d+)\)$")
SKIP_IDS = {"divine", "chaos", "exalted"}  # 基準通貨交給 NeverSink，不重複升級

TIERS = [  # (名稱, 最低神聖石, 樣式)
    ("T0 頂級", 20.0, ["SetFontSize 45", "SetTextColor 255 0 0 255", "SetBorderColor 255 0 0 255",
                     "SetBackgroundColor 255 255 255 255", "PlayAlertSound 6 300", "PlayEffect Red",
                     "MinimapIcon 0 Red Star"]),
    ("T1 高價", 2.0, ["SetFontSize 45", "SetTextColor 255 255 255 255", "SetBorderColor 255 0 255 255",
                    "SetBackgroundColor 140 0 140 255", "PlayAlertSound 1 300", "PlayEffect Purple",
                    "MinimapIcon 0 Purple Star"]),
    ("T2 值得撿", None, ["SetFontSize 42", "SetTextColor 0 0 0 255", "SetBorderColor 0 0 0 255",
                       "SetBackgroundColor 240 200 60 255", "PlayAlertSound 2 250", "PlayEffect Yellow",
                       "MinimapIcon 1 Yellow Circle"]),
]
WATCH_STYLE = ["SetFontSize 45", "SetTextColor 0 0 0 255", "SetBorderColor 0 255 255 255",
               "SetBackgroundColor 0 220 220 255", "PlayAlertSound 3 300", "PlayEffect Cyan",
               "MinimapIcon 0 Cyan Diamond"]


def price(r):
    """過濾器用的價格（神聖石），不可信時回傳 None。"""
    if r.get("flag") == "高估":
        return None
    if r.get("off") and r.get("flag") in ("相符", "低估"):
        return min(r["div"], r["off"])  # 保守取低
    return r["div"]


def q(names):
    return " ".join('"' + n.replace('"', "") + '"' for n in sorted(names))


def build_overlay(rows, today, league, t2_div, watch_names, valid_names):
    tiers = {name: [] for name, _, _ in TIERS}
    gems = {name: [] for name, _, _ in TIERS}
    watch = []
    for r in rows:
        if r["id"] in SKIP_IDS:
            continue
        en = r["en"]
        if en in watch_names or r["tw"] in watch_names:
            if en in valid_names and not UNCUT.match(en):
                watch.append(en)
            continue
        p = price(r)
        if p is None:
            continue
        for name, lo, _ in TIERS:
            if p >= (lo if lo is not None else t2_div):
                m = UNCUT.match(en)
                if m:
                    gems[name].append((m.group(1), int(m.group(2))))
                elif en in valid_names:
                    tiers[name].append(en)
                break

    out = ["#" + "=" * 100,
           f"# Jin 每日行情疊加規則｜{today}｜{league}",
           "# 由 poe2-daily 自動產生：https://cyl-jsl.github.io/poe2-daily/",
           "# 這段放在 NeverSink 過濾器最上方，只把今天值錢的物品升級，不隱藏任何東西。",
           "#" + "=" * 100, ""]
    if watch:
        out += ["Show # Jin 關注清單", f"\tBaseType == {q(watch)}"] + ["\t" + s for s in WATCH_STYLE] + [""]
    for name, _, style in TIERS:
        if tiers[name]:
            out += [f"Show # {name}", f"\tBaseType == {q(tiers[name])}"] + ["\t" + s for s in style] + [""]
        by_base = {}
        for base, lvl in gems[name]:
            by_base.setdefault(base, []).append(lvl)
        for base, lvls in sorted(by_base.items()):
            for lvl in sorted(lvls):
                out += [f"Show # {name}（{base} 等級 {lvl}）", f"\tGemLevel == {lvl}",
                        f'\tBaseType == "{base}"'] + ["\t" + s for s in style] + [""]
    out += ["# Jin 每日行情疊加規則結束", "#" + "=" * 100, ""]
    summary = {name: len(tiers[name]) + len(gems[name]) for name, _, _ in TIERS}
    summary["關注清單"] = len(watch)
    return "\n".join(out), summary, tiers
