"""把每日行情轉成疊加在 NeverSink 過濾器最上方的規則（docs/overlay.filter）。

只「升級」今天值錢的可堆疊物品，不隱藏任何東西；其他物品照 NeverSink 原本的規則。
價格：有官方掛單驗證（3 筆以上）就用官方價，否則用 poe.ninja；被標「高估」的一律不升級。
"""
import re

UNCUT = re.compile(r"^(Uncut (?:Skill|Spirit|Support) Gem) \(Level (\d+)\)$")
MIN_VOL_DIV = 10.0  # 沒有官方驗證時，poe.ninja 估計交易額至少要這麼多才採信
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
    if r.get("flag") == "高估" or r.get("nopick"):
        return None
    if r.get("off") and r.get("flag") in ("相符", "低估"):
        return min(r["div"], r["off"])  # 保守取低
    if r.get("vol", 0) < MIN_VOL_DIV:
        return None  # 成交太少，價格不可靠
    return r["div"]


def q(names):
    return " ".join('"' + n.replace('"', "") + '"' for n in sorted(names))


def build_overlay(rows, today, league, t2_div, watch_names, valid_names, unique_rules="", base_rules=""):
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
    if unique_rules:
        out += [unique_rules]
    out += ["# Jin 每日行情疊加規則結束", "#" + "=" * 100, ""]
    if base_rules:
        out += [base_rules]
    summary = {name: len(tiers[name]) + len(gems[name]) for name, _, _ in TIERS}
    summary["關注清單"] = len(watch)
    return "\n".join(out), summary, tiers


UNIQUE_TYPES = ["UniqueWeapons", "UniqueArmours", "UniqueAccessories", "UniqueJewels",
                "UniqueFlasks", "UniqueCharms", "UniqueTablets"]
VARIANT = re.compile(r"^(Runemastered|Runeforged) ")
MAYBE_STYLE = ["SetFontSize 42", "SetTextColor 255 255 255 255", "SetBorderColor 0 240 240 255",
               "SetBackgroundColor 188 96 37 255", "PlayAlertSound 2 250", "PlayEffect Orange",
               "MinimapIcon 1 Orange Star"]


def unique_groups(uniques, valid_names, min_listings=3):
    """依基底分組地上掉落的傳奇裝。符煉／符鍛是之後做出來的版本，地上不會掉，排除。"""
    groups = {}
    for u in uniques:
        b = u["baseType"]
        if u.get("corrupted") or u.get("listingCount", 0) < min_listings:
            continue
        if VARIANT.match(b) and VARIANT.sub("", b) in valid_names:
            continue
        groups.setdefault(b, []).append(u)
    return groups


def build_unique_rules(uniques, valid_names, sure_t0=20.0, sure_t1=2.0, maybe_div=2.0):
    """回傳 (規則文字, 摘要)：
    T0／T1 傳奇：這個基底上所有傳奇都 ≥ 門檻，不用鑑定就知道值錢。
    可能值錢：這個基底上至少一件 ≥ maybe_div，但也有便宜的，撿起來鑑定看看。"""
    groups = unique_groups(uniques, valid_names)
    t0, t1, maybe = [], [], []
    for b, us in groups.items():
        lo = min(u["primaryValue"] for u in us)
        hi = max(u["primaryValue"] for u in us)
        item = {"base": b, "lo": lo, "hi": hi,
                "names": sorted(((u["name"], u["primaryValue"]) for u in us), key=lambda x: -x[1])}
        if lo >= sure_t0:
            t0.append(item)
        elif lo >= sure_t1:
            t1.append(item)
        elif hi >= maybe_div:
            maybe.append(item)
    style = {name: st for name, _, st in TIERS}
    out = []
    for label, items, st in (("Unique T0", t0, style["T0 頂級"]), ("Unique T1", t1, style["T1 高價"]),
                             ("Unique maybe", maybe, MAYBE_STYLE)):
        if items:
            out += [f"Show # {label}", "\tRarity Unique", f"\tBaseType == {q(i['base'] for i in items)}"] \
                + ["\t" + s for s in st] + [""]
    summary = {"t0": sorted(t0, key=lambda i: -i["lo"]), "t1": sorted(t1, key=lambda i: -i["lo"]),
               "maybe": sorted(maybe, key=lambda i: -i["hi"])}
    return "\n".join(out), summary


BASES_START, BASES_END = "# Jin-Bases-Start", "# Jin-Bases-End"
MY_BASE_STYLE = ["SetFontSize 34", "SetBorderColor 200 120 40 200", "PlayAlertSound 12 60", "MinimapIcon 2 Orange Kite"]


def build_base_rules(names, min_ilvl=75):
    """你的構築用得到的稀有基底：小聲提示（apply_filter 會把它移到 NeverSink 隱藏稀有裝之前）。"""
    if not names:
        return ""
    return "\n".join([BASES_START, "Show # Jin my build bases (quiet)", "\tRarity Rare", f"\tItemLevel >= {min_ilvl}",
                      f"\tBaseType == {q(names)}"] + ["\t" + s for s in MY_BASE_STYLE] + [BASES_END, ""])
