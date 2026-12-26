"""合併規則：輸入輸出都是文字，不讀檔、不上網，方便測試。"""
import re

MARK = "# Jin 每日行情疊加規則結束"
ANCHOR = "# [[0400]] IDENTIFIED MODS: RECOMBINATOR MODS"  # 放在珍稀基底／機會石區段之後，那些特殊白底照樣顯示
MAPS_ANCHOR = "# [[0500]] Rare Item Decorators"  # 放在珍稀底材、好詞綴區段之後，那些照樣顯示
RARE_HIDE = "# [[1700]] Hide Layer 2 - Rare Gear"
GEAR = '"Amulets" "Belts" "Body Armours" "Boots" "Bows" "Bucklers" "Crest Shields" "Crossbows" "Daggers" "Foci" "Gloves" "Helmets" "One Hand Maces" "One Hand Swords" "Quarterstaves" "Quivers" "Rings" "Sceptres" "Spears" "Staves" "Talismans" "Targes" "Tower Shields" "Traps" "Two Hand Maces" "Two Hand Swords" "Wands"'  # 武器、防具、首飾；不含藥劑和護符


MY_BASE_STYLE = ["SetFontSize 34", "SetBorderColor 200 120 40 200", "PlayAlertSound 12 60", "MinimapIcon 2 Orange Kite"]


def drop_shared_bases(overlay):
    """舊版的公開行情規則夾帶了作者自己的構築基底，拿掉；基底只看使用者自己的設定。"""
    a, b = overlay.find("# Jin-Bases-Start"), overlay.find("# Jin-Bases-End")
    return overlay if a < 0 or b < 0 else overlay[:a] + overlay[b + len("# Jin-Bases-End"):]


def place_bases(base, names, min_ilvl=75, game_bases=frozenset()):
    """「你的構築基底」小聲規則：插在 NeverSink 隱藏稀有裝那段之前，
    這樣 NeverSink 本來就會標亮的好基底照它的樣式，只有本來要藏的才用小聲提示。回傳 (基底, 不認得的名稱)。"""
    if not names:
        return base, []
    block = "\n".join(["Show # my build bases (quiet)", "\tRarity Rare", f"\tItemLevel >= {min_ilvl}",
                       "\tBaseType == " + " ".join(f'"{n}"' for n in sorted(names)), *("\t" + s for s in MY_BASE_STYLE)])
    k = base.find("=\n" + RARE_HIDE)
    if k < 0:
        raise ValueError("基底過濾器找不到構築基底規則的插入位置")
    k = base.rfind("#=====", 0, k)
    rules, dropped = keep_known(block, base, game_bases)
    return base[:k] + (rules.strip() + "\n\n" if rules.strip() else "") + base[k:], dropped


def hide_rule(title, *conds):
    return "\n".join([f"Hide # custom: {title}", *("\t" + c for c in conds), f"\tClass == {GEAR}",
                      "\tDisableDropSound True"]) + "\n\n"


def hide_gear(base, white=True, socketless_magic=True):
    """在基底過濾器裡插入「隱藏白裝」與「隱藏沒插槽藍裝」。"""
    rules = ""
    if socketless_magic:
        rules += hide_rule("hide magic gear without sockets", "Rarity Magic", "Sockets 0")
    if white:
        rules += hide_rule("hide white gear", "Rarity Normal")
    if not rules or "Hide # custom: hide " in base:
        return base
    k = base.find("=\n" + ANCHOR)  # 段落標題（前一行是 #=====），不是檔頭目錄
    if k < 0:
        raise ValueError("基底過濾器找不到隱藏規則的插入位置")
    k = base.rfind("#=====", 0, k)
    title = "# custom: hide all Normal (white) gear + Magic gear with 0 sockets (flasks/charms not hidden)\n\n"
    return base[:k] + title + rules + base[k:]


def hide_items(names, base, game_bases=frozenset()):
    """使用者點名不要看到的物品。規則放在整份過濾器最上面，不分等級與稀有度都藏。回傳 (規則, 不認得的名稱)。"""
    known = set(re.findall(r'"([^"]+)"', base)) | game_bases
    ok = sorted(n for n in set(names) if n in known)
    dropped = sorted(set(names) - set(ok))
    if not ok:
        return "", dropped
    return "\n".join(["Hide # custom: hidden items", "\tBaseType == " + " ".join(f'"{n}"' for n in ok),
                      "\tDisableDropSound True"]) + "\n\n", dropped


def trim_maps(base, magic=False, rare_tier=0, jewellery_tier=0, skill_gem=0):
    """異界地圖（區域等級 65 以上）再精簡：藍裝、低階未鑑定黃裝、低等級未切割技能寶石。0 或 False 就不藏。"""
    jewels = '"Amulets" "Belts" "Rings"'
    other = " ".join(c for c in re.findall(r'"[^"]+"', GEAR) if c not in jewels)

    def hide(title, *conds):
        return "\n".join([f"Hide # custom maps: {title}", *("\t" + c for c in conds), "\tAreaLevel >= 65",
                          "\tDisableDropSound True"]) + "\n\n"

    rules = ""
    if skill_gem:
        rules += hide("low uncut skill gems", f"GemLevel <= {skill_gem}", 'BaseType "Uncut Skill Gem"')
    if magic:
        rules += hide("magic gear", "AlwaysShow False", "Rarity Magic", f"Class == {GEAR}")
    if rare_tier > 1:
        # 構築底材的小聲提示原本在很後面，要搬到隱藏規則之前才不會被一起藏掉
        m = re.search(r"^Show # my build bases.*\n(?:\t.*\n)+\n?", base, re.M)
        if m:
            base = base[:m.start()] + base[m.end():]
            rules += m.group().rstrip("\n").replace("\tRarity Rare", f"\tRarity Rare\n\tUnidentifiedItemTier < {rare_tier}", 1) + "\n\n"
        rules += hide("low tier rare gear", "AlwaysShow False", f"UnidentifiedItemTier < {rare_tier}", "Rarity Rare", f"Class == {other}")
    if jewellery_tier > 1:
        rules += hide("low tier rare jewellery", "AlwaysShow False", f"UnidentifiedItemTier < {jewellery_tier}", "Rarity Rare",
                      f"Class == {jewels}")
    if not rules:
        return base
    k = base.find("=\n" + MAPS_ANCHOR)
    if k < 0:
        raise ValueError("基底過濾器找不到地圖精簡規則的插入位置")
    k = base.rfind("#=====", 0, k)
    return base[:k] + "# custom: trim drops in maps\n\n" + rules + base[k:]


PLAIN = re.compile(r"^\t(Rarity|Class|BaseType|AreaLevel|SetFontSize|SetTextColor|SetBorderColor|"
                   r"SetBackgroundColor|PlayAlertSound|PlayEffect|MinimapIcon|DisableDropSound|Continue)\b")


def rank(block):
    """樣式醒目程度：3=頂級（白底紅字），2=大字有光柱，1=有光柱，0=普通，-1=隱藏。"""
    if block.startswith("Hide"):
        return -1
    if "PlayEffect Red" in block and "SetBackgroundColor 255 255 255" in block:
        return 3
    if "SetFontSize 45" in block and "PlayEffect" in block:
        return 2
    return 1 if "PlayEffect" in block else 0


def base_ranks(base):
    """NeverSink 對每個名稱的最高樣式（只看沒有額外條件、一定會套用的規則）。"""
    ranks = {}
    for b in re.split(r"\n(?=(?:Show|Hide)\b)", base):
        if not b.startswith("Show"):
            continue
        lines = [l for l in b.split("\n")[1:] if l.strip() and not l.lstrip().startswith("#")]
        if not all(PLAIN.match(l) for l in lines):
            continue
        bt = next((l for l in lines if l.startswith("\tBaseType")), None)
        if not bt:
            continue
        uniq = any(l.startswith("\tRarity Unique") for l in lines)
        for n in re.findall(r'"([^"]+)"', bt):
            ranks[(n, uniq)] = max(ranks.get((n, uniq), -1), rank(b))
    return ranks


def gem_rank(base, name, level):
    """NeverSink 對某等級未切割寶石的第一條符合規則的樣式。"""
    for b in re.split(r"\n(?=(?:Show|Hide)\b)", base):
        if f'"{name}"' not in b or not b.startswith(("Show", "Hide")):
            continue
        conds = re.findall(r"^\tGemLevel\s*(==|>=|<=|>|<)?\s*(\d+)", b, re.M)
        if not conds:
            continue
        ok = all({"==": level == int(v), None: level == int(v), "": level == int(v), ">=": level >= int(v),
                  "<=": level <= int(v), ">": level > int(v), "<": level < int(v)}[op] for op, v in conds)
        if ok:
            return rank(b)
    return -1


def drop_downgrades(overlay, base):
    """疊加規則只升級：NeverSink 已經一樣或更醒目的名稱，交給 NeverSink。"""
    ranks = base_ranks(base)
    out, kept_down = [], []
    for b in re.split(r"\n(?=Show)", overlay):
        if not b.startswith("Show"):
            out.append(b)
            continue
        lv = re.search(r"^\tGemLevel == (\d+)", b, re.M)
        if lv:  # 未切割寶石：跟 NeverSink 同基底、同等級的規則比
            bt = re.findall(r'"([^"]+)"', re.search(r"^\tBaseType.*$", b, re.M).group())
            if gem_rank(base, bt[0], int(lv.group(1))) >= rank(b):
                kept_down.append(f"{bt[0]} Lv{lv.group(1)}")
                out.append("\n".join(l for l in b.split("\n") if not l.startswith(("Show", "\t"))))
            else:
                out.append(b)
            continue
        ours, uniq = rank(b), "\tRarity Unique" in b
        lines = b.split("\n")
        for i, l in enumerate(lines):
            if l.startswith("\tBaseType"):
                names = re.findall(r'"([^"]+)"', l)
                keep = [n for n in names if ranks.get((n, uniq), -1) < ours]
                kept_down += [n for n in names if n not in keep]
                lines[i] = "\tBaseType == " + " ".join(f'"{n}"' for n in keep) if keep else None
        if any(l is None for l in lines):
            tail = [l for l in lines if l is not None and not l.startswith(("Show", "\t"))]
            out.append("\n".join(tail))
        else:
            out.append("\n".join(lines))
    return "\n".join(out), kept_down


def keep_known(overlay, base, game_bases=frozenset()):
    """只保留基底過濾器（NeverSink）用過的物品名稱，遊戲不認得的名稱會讓整個過濾器載入失敗。"""
    known = set(re.findall(r'"([^"]+)"', base))
    gear = known | game_bases  # 傳奇裝的基底可以多信任遊戲資料的基底清單
    dropped, out, block = [], [], []

    def flush():
        if not block:
            return
        if any(l.startswith("\tBaseType") for l in block) or not block[0].startswith("Show"):
            out.extend(block)
        block.clear()

    for line in overlay.split("\n"):
        if line.startswith("Show") or line.startswith("#") or not line.strip():
            flush()
        if line.startswith("\tBaseType"):
            names = re.findall(r'"([^"]+)"', line)
            ok_set = gear if any(l.startswith("\tRarity Unique") for l in block) else known
            ok = [n for n in names if n in ok_set]
            dropped += [n for n in names if n not in ok_set]
            if not ok:
                continue
            line = "\tBaseType == " + " ".join(f'"{n}"' for n in ok)
        (block if (block or line.startswith("Show")) and not line.startswith("#") and line.strip() else out).append(line)
    flush()
    return "\n".join(out), dropped


def ascii_comments(text):
    """註解只留英數（跟 NeverSink 一樣），避免遊戲對非 ASCII 註解有意見。"""
    def fix(line):
        if line.startswith("#") or line.startswith("Show #"):
            head, _, rest = line.partition("#")
            rest = "".join(c for c in rest if ord(c) < 128).strip(" |")
            return f"{head}# {rest}".rstrip() if rest else head.rstrip() + ("" if head.strip() else "#")
        return line
    return "\n".join(fix(l) for l in text.split("\n"))


def merge(overlay, base, white=True, socketless_magic=True, game_bases=frozenset(), maps=None,
          my_bases=(), my_bases_ilvl=75, hidden=()):
    """回傳 (疊加規則, 基底, 摘要)。overlay 可以是空字串（不套行情）。"""
    base = hide_gear(base, white, socketless_magic)
    overlay = drop_shared_bases(overlay)
    base, unknown = place_bases(base, my_bases, my_bases_ilvl, game_bases)
    base = trim_maps(base, **(maps or {}))
    overlay, dropped = keep_known(overlay, base, game_bases)
    overlay, same = drop_downgrades(overlay, base)
    hide, unknown_hidden = hide_items(hidden, base, game_bases)
    return hide + ascii_comments(overlay), base, {"dropped": unknown + unknown_hidden + dropped, "same": same}
