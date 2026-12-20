"""本機執行：下載今天的疊加規則，接在你的 NeverSink 過濾器最上方，存成「Jin-Daily.filter」。

用法：python apply_filter.py [基底過濾器檔名]
遊戲裡選一次「Jin-Daily」，之後每天更新只要在遊戲的過濾器選單重新選一次（或重登）就會套用。
"""
import os
import re
import sys
import urllib.request

OVERLAY_URL = "https://cyl-jsl.github.io/poe2-daily/overlay.filter"
DEFAULT_BASE = "NeverSink's filter 2 - 3-STRICT.filter"  # 大推圖用：多隱藏弱稀有裝與雜物
OUT_NAME = "Jin-Daily.filter"
MARK = "# Jin 每日行情疊加規則結束"
ANCHOR = "# [[0400]] IDENTIFIED MODS: RECOMBINATOR MODS"  # 放在珍稀基底／機會石區段之後，那些特殊白底照樣顯示
NO_WHITE = (
    "# Jin custom: hide all Normal (white) gear + Magic gear with 0 sockets (flasks/charms not hidden)\n\n"
    "Hide # custom: hide magic gear without sockets\n"
    "\tRarity Magic\n"
    "\tSockets 0\n"
    '\tClass == "Amulets" "Belts" "Body Armours" "Boots" "Bows" "Bucklers" "Crest Shields" "Crossbows" "Daggers" "Foci" "Gloves" "Helmets" "One Hand Maces" "One Hand Swords" "Quarterstaves" "Quivers" "Rings" "Sceptres" "Spears" "Staves" "Talismans" "Targes" "Tower Shields" "Traps" "Two Hand Maces" "Two Hand Swords" "Wands"\n'
    "\tDisableDropSound True\n"
    "\n"
    "Hide # custom: hide white gear\n"
    "\tRarity Normal\n"
    '\tClass == "Amulets" "Belts" "Body Armours" "Boots" "Bows" "Bucklers" "Crest Shields" "Crossbows" "Daggers" "Foci" "Gloves" "Helmets" "One Hand Maces" "One Hand Swords" "Quarterstaves" "Quivers" "Rings" "Sceptres" "Spears" "Staves" "Talismans" "Targes" "Tower Shields" "Traps" "Two Hand Maces" "Two Hand Swords" "Wands"\n'
    "\tDisableDropSound True\n"
    "\n"
)


RARE_HIDE = "# [[1700]] Hide Layer 2 - Rare Gear"


def place_bases(overlay, base):
    """「你的構築基底」小聲規則：從疊加規則拿出來，插在 NeverSink 隱藏稀有裝那段之前，
    這樣 NeverSink 本來就會標亮的好基底照它的樣式，只有本來要藏的才用小聲提示。"""
    a, b = overlay.find("# Jin-Bases-Start"), overlay.find("# Jin-Bases-End")
    if a < 0 or b < 0:
        return overlay, base
    block = overlay[a:b + len("# Jin-Bases-End")]
    overlay = overlay[:a] + overlay[b + len("# Jin-Bases-End"):]
    k = base.find("=\n" + RARE_HIDE)
    if k < 0:
        return overlay, base
    k = base.rfind("#=====", 0, k)
    rules, _ = keep_known(block, base)
    rules = "\n".join(l for l in rules.split("\n") if not l.startswith("# Jin-Bases"))
    return overlay, base[:k] + ascii_comments(rules).strip() + "\n\n" + base[k:]


def hide_white(base):
    """在基底過濾器裡插入「隱藏白裝與沒插槽藍裝」（Jin 一開始就要的設定）。"""
    if "hide white gear" in base:
        return base
    k = base.find("=\n" + ANCHOR)  # 段落標題（前一行是 #=====），不是檔頭目錄
    if k < 0:
        sys.exit("基底過濾器找不到插入位置，這次不更新。")
    k = base.rfind("#=====", 0, k)
    return base[:k] + NO_WHITE + base[k:]


def filter_dir():
    import ctypes.wintypes
    buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
    ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)  # 5 = 我的文件（含 OneDrive 轉向）
    return os.path.join(buf.value, "My Games", "Path of Exile 2")


def game_bases():
    """pob2 離線資料裡的遊戲基底清單（有裝 pob2 才有）。"""
    p = os.path.join(os.environ.get("LOCALAPPDATA", ""), "pob4agents2", "engine", "Data", "poe2", "zh-rTW", "items.json")
    try:
        import json
        return set(json.load(open(p, encoding="utf-8"))["entries"])
    except (OSError, ValueError, KeyError):
        return set()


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


def keep_known(overlay, base):
    """只保留基底過濾器（NeverSink）用過的物品名稱，遊戲不認得的名稱會讓整個過濾器載入失敗。"""
    known = set(re.findall(r'"([^"]+)"', base))
    gear = known | game_bases()  # 傳奇裝的基底可以多信任遊戲資料的基底清單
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


def main():
    base_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE
    d = filter_dir()
    base_path = os.path.join(d, base_name)
    if not os.path.exists(base_path):
        sys.exit(f"找不到基底過濾器：{base_path}")
    req = urllib.request.Request(OVERLAY_URL, headers={"User-Agent": "poe2-daily-apply/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        overlay = r.read().decode("utf-8").replace("\r\n", "\n")
    if MARK not in overlay or "Show #" not in overlay:
        sys.exit("下載的疊加規則不完整，這次不更新（保留舊的 Jin-Daily.filter）。")
    base = open(base_path, encoding="utf-8").read().replace("\r\n", "\n")
    base = hide_white(base)
    overlay, base = place_bases(overlay, base)
    overlay, dropped = keep_known(overlay, base)
    overlay, same = drop_downgrades(overlay, base)
    header = (f"# Jin-Daily: daily price overlay + {base_name}\n"
              "# Generated by poe2-daily/apply_filter.py - do not edit (overwritten daily).\n\n")
    overlay = ascii_comments(overlay)
    out_path = os.path.join(d, OUT_NAME)
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(header + overlay + "\n" + base)
    os.replace(tmp, out_path)
    first = overlay.splitlines()[1] if len(overlay.splitlines()) > 1 else ""
    print(f"已更新：{out_path}\n{first.strip('# ')}")
    print(f"交給 NeverSink（它已經一樣或更醒目）：{len(same)} 項")
    if dropped:
        print(f"剔除 {len(dropped)} 個基底過濾器沒有的名稱：{'、'.join(dropped)}")


if __name__ == "__main__":
    main()
