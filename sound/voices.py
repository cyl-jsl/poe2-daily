"""四層音效：同一段旋律，越貴重唱得越完整、越大聲；越常掉越短越小聲。

這裡只決定「哪條規則屬於哪一階」；每一階用哪個音檔、多大聲，由設定的 sounds 決定（profile/filter.json）。
"""
import re

LEVEL_BY_TAG = {  # NeverSink 的樣式標籤（! 後面）-> 階層
    "apex_stier": "jackpot",
    **dict.fromkeys(["currency_a", "xeno_a", "fragments_a", "fragments_splinter1", "uniques_a",
                     "itemproperty_achancing", "itemproperty_aecocraft"], "high"),
    "uniques_exceptional": "maybe",
    **dict.fromkeys(["exotics_artifact", "exotics_artifacthigh", "exotics_btier", "uniques_x"], "look"),
    **dict.fromkeys(["typebased_quest", "utility_unknownitem"], "must_see"),  # 不能漏撿，留大聲一點
    **dict.fromkeys(["currency_b", "xeno_b", "fragments_b", "fragments_splinter2", "typebased_gems1"], "currency_b"),
    **dict.fromkeys(["currency_c", "xeno_c", "fragments_c", "fragments_splinter3", "gear_tieredjewellery",
                     "gear_jewelrare", "gear_jewelmagic"], "currency_c"),
    **dict.fromkeys(["currency_d", "xeno_d", "fragments_splinter4", "fragments_splinter5", "typebased_gems2"],
                    "currency_d"),
    "maps_specialb": "map_top", "maps_regularhighest": "map_high", "maps_specialc": "map_high",
    **dict.fromkeys(["maps_regularhigh", "maps_regularmid", "maps_regularlow"], "map_low"),
    **dict.fromkeys(["exotics_ctier", "exotics_dtier", "exotics_identifiedmod", "itemproperty_becocraft",
                     "uniques_b", "uniques_xbossdrop"], "unique_normal"),
    "uniques_c": "unique_low",
}
LEVEL_BY_HEAD = [  # 沒有標籤的規則（每日行情疊加）與例外，優先於標籤
    (re.compile(r"^Show # Unique maybe|\$type->uniques \$tier->multispecial"), "maybe"),
    (re.compile(r"^Show # (Unique )?T0\b"), "jackpot"),
    (re.compile(r"^Show # (Unique )?T1\b"), "high"),
    (re.compile(r"^Show # (T2\b|Jin$)"), "today"),  # Jin = 關注清單
    (re.compile(r"^Show # Jin my build bases"), "my_bases"),
]
LEVEL_BY_ID = {6: "jackpot", 1: "high", 5: "map_high", 4: "map_low", 3: "unique_normal",
               2: "currency_c"}  # 不認得的標籤：依原本的提示音編號
ALERT = re.compile(r"^(\s+)PlayAlertSound (\d+)( \d+)?[ \t]*$", re.M)
RULES = re.compile(r"\n(?=(?:Show|Hide)\b)")


def pick_level(head, sound_id):
    """依規則標題決定階層；不該動的回傳 None。"""
    for pat, level in LEVEL_BY_HEAD:
        if pat.search(head):
            return level
    tag = re.search(r"!(\S+)", head)
    return (LEVEL_BY_TAG.get(tag.group(1)) if tag else None) or LEVEL_BY_ID.get(sound_id)


def add_voices(text, sounds, have):
    """套用四層音效。sounds 是 {階層: [音檔或提示音編號, 音量]}，have 是實際存在的音檔名。
    回傳 (文字, 改了幾條)。缺音檔時用原本的提示音。"""
    count = 0

    def voiced(block, fixed=None):
        head = block.split("\n", 1)[0]

        def sub(m):
            nonlocal count
            s = sounds.get(fixed or pick_level(head, int(m.group(2))))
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

    mirror = sounds.get("mirror")
    out, mirror_done = [], not mirror or (isinstance(mirror[0], str) and mirror[0] not in have)
    for b in RULES.split(text):
        if not b.startswith("Show"):
            out.append(b)
            continue
        if not mirror_done and re.search(r'^\tBaseType.*"Mirror of Kalandra"', b, re.M) and ALERT.search(b):
            # 魔鏡獨立一條，放在原本那條前面；樣式照抄
            rule = "\n".join(l for l in b.split("\n") if l.startswith("\t"))
            rule = re.sub(r"^\tBaseType.*$", '\tBaseType == "Mirror of Kalandra"', rule, flags=re.M)
            out.append(voiced("Show # Jin voice: mirror\n" + rule + "\n", "mirror"))
            mirror_done = True
        out.append(voiced(b))
    return "\n".join(out), count


def mute_drops(text):
    """關掉所有規則（含隱藏的）的遊戲落地聲，只留自訂音效。Continue 規則只是裝飾，最後套用的規則會處理。"""
    out = []
    for b in RULES.split(text):
        if b.startswith(("Show", "Hide")) and not re.search(r"^\s+(DisableDropSound|Continue)\b", b, re.M):
            lines = b.split("\n")
            end = next((i for i, l in enumerate(lines[1:], 1) if not l.startswith("\t")), len(lines))
            lines.insert(end, "\tDisableDropSound True")
            b = "\n".join(lines)
        out.append(b)
    return "\n".join(out)
