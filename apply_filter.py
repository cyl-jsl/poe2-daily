"""本機執行：下載今天的疊加規則，接在你的 NeverSink 過濾器最上方，存成「Jin-Humber.filter」。

用法：python apply_filter.py [基底過濾器檔名]
遊戲裡選一次「Jin-Humber」，之後每天更新只要在遊戲的過濾器選單重新選一次（或重登）就會套用。
"""
import os
import re
import sys
import urllib.request

OVERLAY_URL = "https://cyl-jsl.github.io/poe2-daily/overlay.filter"
DEFAULT_BASE = "NeverSink's filter 2 - 3-STRICT.filter"  # 大推圖用：多隱藏弱稀有裝與雜物
OUT_NAME = "Jin-Humber.filter"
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


# 四層音效：同一段旋律，越貴重唱得越完整、越大聲；越常掉越短越小聲。
# jin-cute-*.wav 由 make_sounds.py 合成，放在過濾器資料夾；缺檔就改用原本的提示音。
MIRROR = ("jin-cute-mirror.wav", 300) # 第 1 層：大獎
JACKPOT = ("jin-cute-epic-s.wav", 300)
HIGH = ("jin-cute-epic-a.wav", 270)   # 第 2 層：高價
TODAY = ("jin-cute-sparkle.wav", 220)   # 第 3 層：看一眼
MAYBE = ("jin-cute-question.wav", 220)
LOOK = ("jin-cute-chirp.wav", 200)
SOUND_BY_TAG = {  # NeverSink 的樣式標籤（! 後面）-> (音檔或提示音編號, 音量)
    "apex_stier": JACKPOT,
    **dict.fromkeys(["currency_a", "xeno_a", "fragments_a", "fragments_splinter1", "uniques_a",
                     "itemproperty_achancing", "itemproperty_aecocraft"], HIGH),
    "uniques_exceptional": MAYBE,
    **dict.fromkeys(["exotics_artifact", "exotics_artifacthigh", "exotics_btier", "uniques_x"], LOOK),
    # 第 4 層：背景
    **dict.fromkeys(["currency_b", "xeno_b", "fragments_b", "fragments_splinter2", "typebased_gems1"], ("jin-cute-drop-b.wav", 180)),
    **dict.fromkeys(["currency_c", "xeno_c", "fragments_c", "fragments_splinter3", "gear_tieredjewellery",
                     "gear_jewelrare", "gear_jewelmagic"], ("jin-cute-drop-c.wav", 150)),
    **dict.fromkeys(["currency_d", "xeno_d", "fragments_splinter4", "fragments_splinter5", "typebased_gems2"], ("jin-cute-drop-d.wav", 120)),
    "maps_specialb": ("jin-cute-bell-high.wav", 180), "maps_regularhighest": ("jin-cute-bell.wav", 150),
    "maps_specialc": ("jin-cute-bell.wav", 150),
    **dict.fromkeys(["maps_regularhigh", "maps_regularmid", "maps_regularlow"], ("jin-cute-tok.wav", 120)),
    **dict.fromkeys(["typebased_quest", "utility_unknownitem"], ("jin-cute-dingdong.wav", 200)),  # 不能漏撿，留大聲一點
    **dict.fromkeys(["exotics_ctier", "exotics_dtier", "exotics_identifiedmod", "itemproperty_becocraft",
                     "uniques_b", "uniques_xbossdrop"], ("jin-cute-xylo.wav", 160)),
    "uniques_c": ("jin-cute-xylo-low.wav", 120),
}
SOUND_BY_HEAD = [  # 沒有標籤的規則（每日行情疊加）與例外，優先於標籤
    (re.compile(r"^Show # Unique maybe|\$type->uniques \$tier->multispecial"), MAYBE),
    (re.compile(r"^Show # (Unique )?T0\b"), JACKPOT),
    (re.compile(r"^Show # (Unique )?T1\b"), HIGH),
    (re.compile(r"^Show # (T2\b|Jin$)"), TODAY),  # Jin = 關注清單
    (re.compile(r"^Show # Jin my build bases"), (LOOK[0], 110)),  # 你的構築底材：同樣的啾啾聲，小聲版
]
SOUND_BY_ID = {6: JACKPOT, 1: HIGH, 5: ("jin-cute-bell.wav", 150), 4: ("jin-cute-tok.wav", 120),
               3: ("jin-cute-xylo.wav", 160), 2: ("jin-cute-drop-c.wav", 150)}  # NeverSink 日後新增標籤時的備援
ALERT = re.compile(r"^(\s+)PlayAlertSound (\d+)( \d+)?[ \t]*$", re.M)


def pick_sound(head, sound_id):
    """依規則標題決定 (聲音, 音量)；不該動的回傳 None。"""
    for pat, s in SOUND_BY_HEAD:
        if pat.search(head):
            return s
    tag = re.search(r"!(\S+)", head)
    return (SOUND_BY_TAG.get(tag.group(1)) if tag else None) or SOUND_BY_ID.get(sound_id)


def add_voices(text, have):
    """套用四層音效。have 是過濾器資料夾裡實際存在的檔名。回傳 (文字, 改了幾條)。"""
    count = 0

    def voiced(block, fixed=None):
        head = block.split("\n", 1)[0]

        def sub(m):
            nonlocal count
            s = fixed or pick_sound(head, int(m.group(2)))
            if not s:
                return m.group(0)
            count += 1
            name, vol = s
            if isinstance(name, int):
                return f"{m.group(1)}PlayAlertSound {name} {vol}"
            if name in have:
                return f'{m.group(1)}CustomAlertSound "{name}" {vol}'
            return f"{m.group(1)}PlayAlertSound {m.group(2)} {vol}"
        return ALERT.sub(sub, block)

    out, mirror_done = [], MIRROR[0] not in have
    for b in re.split(r"\n(?=(?:Show|Hide)\b)", text):
        if not b.startswith("Show"):
            out.append(b)
            continue
        if not mirror_done and re.search(r'^\tBaseType.*"Mirror of Kalandra"', b, re.M) and ALERT.search(b):
            # 魔鏡獨立一條，放在原本那條前面；樣式照抄
            rule = "\n".join(l for l in b.split("\n") if l.startswith("\t"))
            rule = re.sub(r"^\tBaseType.*$", '\tBaseType == "Mirror of Kalandra"', rule, flags=re.M)
            out.append(voiced("Show # Jin voice: mirror\n" + rule + "\n", MIRROR))
            mirror_done = True
        out.append(voiced(b))
    return "\n".join(out), count


def mute_drops(text):
    """關掉所有規則（含隱藏的）的遊戲落地聲，只留自訂音效。Continue 規則只是裝飾，最後套用的規則會處理。"""
    out = []
    for b in re.split(r"\n(?=(?:Show|Hide)\b)", text):
        if b.startswith(("Show", "Hide")) and not re.search(r"^\s+(DisableDropSound|Continue)\b", b, re.M):
            lines = b.split("\n")
            end = next((i for i, l in enumerate(lines[1:], 1) if not l.startswith("\t")), len(lines))
            lines.insert(end, "\tDisableDropSound True")
            b = "\n".join(lines)
        out.append(b)
    return "\n".join(out)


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
        sys.exit("下載的疊加規則不完整，這次不更新（保留舊的 Jin-Humber.filter）。")
    base = open(base_path, encoding="utf-8").read().replace("\r\n", "\n")
    base = hide_white(base)
    overlay, base = place_bases(overlay, base)
    overlay, dropped = keep_known(overlay, base)
    overlay, same = drop_downgrades(overlay, base)
    header = (f"# Jin-Humber: daily price overlay + {base_name}\n"
              "# Generated by poe2-daily/apply_filter.py - do not edit (overwritten daily).\n\n")
    overlay = ascii_comments(overlay)
    text, voices = add_voices(header + overlay + "\n" + base, set(os.listdir(d)))
    text = mute_drops(text)
    out_path = os.path.join(d, OUT_NAME)
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, out_path)
    first = overlay.splitlines()[1] if len(overlay.splitlines()) > 1 else ""
    print(f"已更新：{out_path}\n{first.strip('# ')}")
    print(f"交給 NeverSink（它已經一樣或更醒目）：{len(same)} 項")
    print(f"四層音效：{voices} 條規則")
    if dropped:
        print(f"剔除 {len(dropped)} 個基底過濾器沒有的名稱：{'、'.join(dropped)}")


if __name__ == "__main__":
    main()
