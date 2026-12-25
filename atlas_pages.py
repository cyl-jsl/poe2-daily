"""輿圖玩法頁：總覽（atlas.html）與各機制的收益攻略（atlas-*.html）。

價格每天從 ctx["rows"] 帶入；玩法、掉落來源是手寫的，改版時要人工更新 CHECKED。
掉率沒有可靠資料，所以只算「掉多少次才回本」，不估每小時收益。
新增機制：寫一個 xxx_body(ctx)，再到 GUIDES 加一行。
"""
import html
import json


E = html.escape
CHECKED = "1.0.1（2026-12-25）"
GAMERCH = "https://gamerch.com/poe2/896944?hl=zh-TW"
REMNANT = "https://gamerch.com/poe2/995926?hl=zh-TW"
LOGBOOK = "https://gamerch.com/poe2/999759?hl=zh-TW"
MONEY = "https://gamerch.com/poe2/997706?hl=zh-TW"
DEVILCAT = "https://devilcatpoe.com/leagues/expedition-0-5-5"
RUMOURS_URL = "https://poe2db.tw/tw/Island_Rumours"
PATCH = "https://pathofexile2.com/community/post/24252"

# (英文名, 從哪裡來, 怎麼處理)
LOOT = [
    ("Aldur's Legacy", "遺物獎勵", "遺物選項裡看到就選"),
    ("Perfect Flux", "遺物獎勵、殞空荒原", "看到就選；PoE2DB 的配方要 8 個符文，孔少的遺物湊不出來"),
    ("Uhtred's Exodus", "頭目奧爾羅斯", "直接賣"),
    ("Vorana's Siege", "頭目梅德偉", "直接賣"),
    ("Uhtred's Augury", "頭目奧爾羅斯", "直接賣"),
    ("Uhtred's Omen", "頭目奧爾羅斯", "直接賣"),
    ("Medved's Felling", "頭目沃拉娜（0.5.5 資料）", "直接賣"),
    ("Uhtred's Saga", "遺物獎勵", "賣掉，不要自己用"),
    ("Celestial Alloy", "遺物獎勵", "沒有更貴的選項時選它"),
]

# (頭目, 傳言, 傳奇英文名, 高價掉落英文名, 備註)
BOSSES = [
    ("梅德偉", "圓環的終點……", "Medved's Saga", ["Vorana's Siege"], ""),
    ("奧爾羅斯", "墮落的起源……", "Olroth's Saga", ["Uhtred's Exodus", "Uhtred's Augury", "Uhtred's Omen"], ""),
    ("沃拉娜", "最後倒下者……", "Vorana's Saga", ["Medved's Felling"], "掉落來源是 0.5.5 資料"),
    ("烏特雷", "飲星者……", "Uhtred's Saga", [], "查不到高價掉落"),
]

def _tbl(head, rows, cls=""):
    return (f"<div class='tbl {cls}'><table><thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def _src(*links):
    return "<p class='note src'>來源：" + "、".join(f"<a href='{u}'>{E(t)}</a>" for t, u in links) + "</p>"


def _item(r):
    return f"<b>{E(r['tw'])}</b><br><small class='muted'>{E(r['en'])}</small>"


def boss_rows(by):
    """每個頭目島：成本＝日誌＋對應傳奇；回本場數用最便宜的那顆高價掉落算，寧可低估。"""
    log, out = by.get("Expedition Logbook"), []
    for name, rumour, saga_en, loot, note in BOSSES:
        saga, prizes = by.get(saga_en), [by[x] for x in loot if x in by]
        if not saga or not log or not saga["div"]:
            continue
        cost = log["div"] + saga["div"]
        low = min((r["div"] for r in prizes), default=None)
        out.append({"name": name, "rumour": rumour, "saga": saga, "prizes": sorted(prizes, key=lambda r: -r["div"]),
                    "cost": cost, "n": low / cost if low else None, "note": note})
    return sorted(out, key=lambda b: -(b["n"] or 0))


def _crumb(name):
    return f"<nav class='crumb' aria-label='位置'><a href='atlas.html'>輿圖玩法</a><span>›</span><b>{E(name)}</b></nav>"


def quick30(key, cells):
    """頁面最上面的「30 秒看懂」。cells 是四格：(圖示路徑, 標題, 一句話)，
    依序為「在地圖裡看到什麼 / 你要做什麼 / 會拿到什麼 / 值錢的是哪個」。看過可收起，瀏覽器會記住。"""
    li = "".join(f"<li><img class='q30-i' src='icons/{E(i)}.webp' alt=''><b>{E(t)}</b><span>{d}</span></li>" for i, t, d in cells)
    k = json.dumps("q30-" + key)
    return (f"<details class='q30' id='q30' open><summary>30 秒看懂</summary><ol>{li}</ol></details>"
            f"<script>(()=>{{const d=document.getElementById('q30'),k={k};try{{if(localStorage.getItem(k)==='0')d.open=false;"
            f"d.addEventListener('toggle',()=>localStorage.setItem(k,d.open?'1':'0'))}}catch(e){{}}}})()</script>")


def term(text, tip):
    """專有名詞：滑過、點一下或鍵盤聚焦就顯示一句說明。"""
    return f"<span class='tm' tabindex='0' data-tip='{E(tip)}'>{E(text)}</span>"


# ── 巔峰頭目路線：每頁「30 秒看懂」下面的一行 ──
# 代號: (步驟, 地點, 頭目, [專屬掉落英文名，有行情才顯示], 補充一句)；步驟是文字，或 (圖示, 中文, 英文) 會帶今天價格
# 來源：PoE2DB 繁中輿圖頁的任務線、各頭目頁的社群掉落表；共通規則來自 poe2wiki Pinnacle encounter（2026-12-18）
PINNACLE = {
    "Expedition": (["頭目奧爾羅斯必掉", ("trisk-broken", "破碎三曲", "Shattered Triskelion"), "維里西姆鐵砧修復",
                    ("trisk", "再鑄三曲", "The Triskelion Reforged")], "金司馬區廢墟找瑪寇魯", "異變體",
                   ["Revered Starlit Ore", "Olroth's Conviction"], "探險的巔峰頭目不給輿圖天賦點。"),
    "Ritual": ([("ritual/audience", "覲見國王", "An Audience with the King"), "打迷霧之王",
                ("ritual/head", "國王首級", "Head of the King"), "無名之儀集 5 個部位"], "凱爾塔斯的雕像", "博德克",
               ["Carved Majesty", "Mórrigan's Insight", "Carved Tenacity", "Carved Cunning", "Carved Mischief"], ""),
    "Delirium": (["幻像異界掉", ("delirium/raven", "渡鴉之映", "Raven's Reflection")], "凋萎敗柳的鏡子", "湯馬祖",
                 [], "必掉一件專屬傳奇（poe2wiki）。"),
    "Breach": (["巢裔聚落中央頭目掉", ("breach/sac", "裂痕領主囊腫", "Breachlord Sac")], "看守者的修道院，創生之樹旁", "萬眾歸一．烈許",
               ["Xesht's Reliquary Key"], ""),
    "Abyss": (["深淵頭目掉", ("abyss/invite", "骷髏馬克的邀請", "Kulemak's Invitation")], "靈魂之井，跳下去", "骷髏馬克",
              ["Tecrod's Revenge"], "前三次點牆上的雕像強化戒指、第四次歸還戒指，才會出完全體。"),
    "Vaal": (["烽塔充能水晶", "蓋廟，把路接到皇家通道室"], "神廟內的密室", "阿茲里",
             ["Atziri's Communion"], "神廟等級 75 以上才會出現皇家通道室。"),
}
PIN_RULE = ("第一次用任務給的鑰匙，可以無限復活；之後用可交易的鑰匙只有 2 次復活，怪物等級也更高。"
            "多數巔峰頭目戰沒有經驗，死了也不扣。")
PIN_POINTS = "每次擊殺給該玩法 3 點輿圖天賦。"


def pinnacle(key, ctx):
    """一行：鑰匙 → 地點 → 巔峰頭目 → 今天最貴的專屬掉落；點開才有規則。"""
    if key not in PINNACLE:
        return ""
    from site_builder import price
    steps, place, boss, drops, note = PINNACLE[key]
    xd, by = ctx.get("ex_per_div") or 0, {r["en"]: r for r in ctx.get("rows", []) if r.get("div")}
    keys = [x for x in steps if not isinstance(x, str) and x[2] in by and xd]
    last = keys[-1] if keys else None  # 最後一把有行情的鑰匙：它的市價就是市場對「打一場」的估值
    cost = lambda x: f"<small>{'一場約 ' if x is last else ''}{price(by[x[2]]['div'], xd)}</small>" if x in keys else ""
    seg = [E(x) if isinstance(x, str) else f"<span class='pin-k'><img src='icons/{E(x[0])}.webp' alt=''>{E(x[1])}{cost(x)}</span>" for x in steps]
    seg += [E(place), f"<strong>{E(boss)}</strong>"]
    got = sorted((by[d] for d in drops if d in by), key=lambda r: -r["div"])
    if got and xd:
        seg.append(f"掉 {E(got[0]['tw'])}<small>{price(got[0]['div'], xd)}</small>")
    more = "、".join(f"{E(r['tw'])}（{price(r['div'], xd)}）" for r in got[1:]) if xd else ""
    ref = ""
    if last:
        thin = "這把成交很少，參考性低。" if (by[last[2]].get("vol") or 0) < 50 else ""
        ref = (f"<b>參考線</b>：{E(last[1])}今天賣 {price(by[last[2]]['div'], xd)}，等於市場估打一場平均賺這麼多（買的人還要賺，實際會略高）。"
               f"打不過就直接賣鑰匙。{thin}<a href='ledger.html'>用記帳算你自己的每小時收益</a>。<br>")
    body = ref + (f"其他專屬掉落：{more}。" if more else "") + E(note) + E(PIN_RULE) + ("" if key == "Expedition" else PIN_POINTS)
    return (f"<details class='pin'><summary><b>巔峰頭目</b>{'<i>→</i>'.join(seg)}</summary>"
            f"<p>{body}<span class='note'>掉落表是 PoE2DB 的社群資料，掉率沒有公開。</span></p></details>")


def _with_pinnacle(key, body, ctx):
    """插在「30 秒看懂」後面；頁面沒有 30 秒看懂就不加。"""
    i = body.find("id='q30'")
    j = body.find("</script>", i) if i >= 0 else -1
    line = pinnacle(key, ctx) if j >= 0 else ""
    return body[:j + 9] + line + body[j + 9:] if line else body


# ── 探險決策工具的資料（畫面在 web/expedition.js）──
# 傳言：(傳言, 島, 一句話, 類型, 寶箱型分數, 符文型分數)；類型 x=探險島、b:頭目名=頭目島、u=其他
# 分數 5 最優先、4 高、3 中、2 看需求、1 低、0 不掉物品；頭目島的分數改用今天的回本場數算
RUMOURS = [
    ("殞落群星……", "殞空荒原", "強力遺物、完美熔劑", "x", 5, 5),
    ("冷如寒冰……", "寒風峭壁", "瓦爾遺物、頭目", "x", 4, 4),
    ("沒東西可喝……", "靜滯盆地", "炸藥強化", "x", 4, 4),
    ("圓環的終點……", "蔓延叢林", "頭目梅德偉", "b:梅德偉", 0, 0),
    ("墮落的起源……", "幽隱島嶼", "頭目奧爾羅斯", "b:奧爾羅斯", 0, 0),
    ("最後倒下者……", "哀泣崖壁", "頭目沃拉娜", "b:沃拉娜", 0, 0),
    ("飲星者……", "隱密神廟", "頭目烏特雷", "b:烏特雷", 0, 0),
    ("至少很乾燥……", "滑塌溪谷", "怪物效用增加", "x", 3, 4),
    ("硫酸！", "焦灼孤島", "稀有度增加", "x", 4, 3),
    ("無盡懸崖……", "崎嶇半島", "稀有度增加", "x", 4, 3),
    ("未知的遺跡……", "廢棄挖掘場", "炸 3 座峰塔，揭露後續地圖", "x", 3, 3),
    ("有點可疑……", "貧瘠環礁", "保險箱", "x", 3, 2),
    ("閃光的未必是金……", "漂流者之所", "金幣 +500–1000%，物品全變金幣", "u", 2, 2),
    ("溫暖但危險……", "闊牧遼原", "阿茲莫里魂靈", "x", 2, 2),
    ("荒涼又糟糕……", "白化淺灘", "珠光項鍊", "x", 2, 2),
    ("瘋狂酋長……", "翠玉群島", "頭目瑪諾奇，死亡即失敗", "u", 2, 2),
    ("映照水域……", "破裂迷湖", "稀有怪 +150–300%，有複生體", "x", 1, 2),
    ("野性自由遊蕩……", "蓊鬱群島", "汙染", "x", 1, 1),
    ("好人一個……", "禪意時刻", "行商", "u", 1, 1),
    ("近乎天堂。", "純淨樂園", "經驗 +200–400%，怪物不掉物品", "u", 0, 0),
]

# 詞綴：(名稱, 搜尋字, 預設門檻或 None, 數字最多幾位, 是否為要避開的, 數值範圍說明)
AVOID = [("額外混沌傷害", "外混"), ("怪物暴擊率", "擊率"), ("最大抗性降低", "大抗"), ("元素穿透", "穿透"),
         ("恢復變少", "護盾恢復率"), ("偷取能量球", "偷取暴擊"), ("冷卻變慢", "卻時間恢復")]
MODS = {
    "ws": [("階級", "階級 {n}", 15, 2, False, "遺物數量到 15 封頂"),
           ("物品稀有度", "物品稀有度.*{n}", 40, 3, False, ""),
           ("怪物效用", "怪物效.*{n}", 30, 3, False, ""),
           ("稀有怪物", "稀有怪物.*{n}", 40, 3, False, ""),
           ("怪群大小", "群大小.*{n}", 20, 3, False, ""),
           ("換界石掉落機率", "落機率.*{n}", 120, 3, False, "")] + [(n, q, None, 0, True, "") for n, q in AVOID],
    "exp": [("探險日誌數量", "{n}%.*日誌", 20, 2, False, "15–25%"),
            ("複製符文怪物", "{n}%.*複製", 35, 2, False, "30–40%"),
            ("符文怪物印記", "{n}%.*印記", 20, 2, False, "15–25%"),
            ("額外符文詞綴", "{n}%機率添", 30, 2, False, "25–35%"),
            ("額外一個遺物", "{n}%.*一個維", 35, 2, False, "30–40%"),
            ("探險怪物稀有度", "{n}%.*險怪物稀", 20, 2, False, "15–25%"),
            ("炸藥放置距離", "{n}%.*放置炸藥", 15, 2, False, "10–20%"),
            ("炸藥爆炸範圍", "{n}%.*炸藥的範圍", 8, 2, False, "5–10%"),
            ("爆破物數量", "爆破物", None, 0, False, "20%"),
            ("瓦爾遺物", "瓦爾遺物", None, 0, False, ""),
            ("維里西姆守望", "姆守望", None, 0, False, ""),
            ("召喚法陣", "召喚法陣", None, 0, True, "會讓探險頭目打不開")],
    "irr": [("額外變動詞綴", "變動詞", None, 0, False, "最肥也最難"),
            ("怪物效用", "怪物的效用", None, 0, False, ""),
            ("物品稀有度", "內找到的物品稀", None, 0, False, ""),
            ("怪物稀有度", "%怪物稀", None, 0, False, ""),
            ("怪物群大小", "圖內的怪物群", None, 0, False, ""),
            ("稀有怪物數量", "含有的稀", None, 0, False, ""),
            ("換界石數量", "到的換界", None, 0, False, ""),
            ("召喚法陣", "召喚法陣", None, 0, True, "會讓探險頭目打不開")],
}
BASE_AVOID = ["額外混沌傷害", "怪物暴擊率", "最大抗性降低"]
# 情境：(名稱, 說明, 換界石預設勾選, 碑牌種類, 碑牌預設勾選)
SCENES = [
    ("刷日誌", "一般地圖＋探險碑牌", ["階級"] + BASE_AVOID, "exp", ["探險日誌數量", "複製符文怪物", "符文怪物印記"]),
    ("寶箱島", "大型探險，炸通貨箱", ["物品稀有度"] + BASE_AVOID, "irr", ["物品稀有度"]),
    ("符文島", "大型探險，養遺物", ["怪物效用"] + BASE_AVOID, "irr", ["額外變動詞綴", "怪物效用", "怪物稀有度"]),
    ("頭目島", "大型探險，打頭目", ["換界石掉落機率"] + BASE_AVOID, "irr", ["換界石數量", "召喚法陣"]),
]
# 會傳給後面遺物的符文：(名稱, 權重)；其餘符文一律用 OTHER_RUNE。權重是每多一種，後面收穫的加成比例
RUNES = [("奢華", .5), ("力量", .3), ("羈絆", .3), ("時間", .3), ("死亡", .3), ("重生", .15), ("生命", -.2)]
OTHER_RUNES = ["火焰", "冰冷", "閃電", "風暴", "動能", "放血", "岩石", "適應", "秘法", "劇毒", "電刑", "守護", "旋風", "視界", "浪潮",
               "稜彩", "火山", "月亮", "星界", "憤怒", "智慧", "天空", "大地", "保護", "靈魂", "誓言"]
OTHER_RUNE = .05
# 圖示：中文名 → web/icons 的檔名（遊戲原圖，取自 PoE2DB）
RUNE_EN = dict(zip("奢華 力量 羈絆 時間 死亡 重生 生命 火焰 冰冷 閃電 風暴 動能 放血 岩石 適應 秘法 劇毒 電刑 守護 旋風 視界 浪潮 稜彩 火山 月亮 星界 憤怒 智慧 天空 大地 保護 靈魂 誓言".split(),
                   "opulent power bond time death rebirth life fire cold lightning tempest momentum bloodletting stone adaptive arcane toxic electrocuting protective cyclonic vision tidal prismatic gasp moon celestial enrage wisdom sky earth ward soul oath".split()))
SAGA_ICO = {"奧爾羅斯": "saga-olroth", "沃拉娜": "saga-vorana", "梅德偉": "saga-medved", "烏特雷": "saga-uhtred"}


def tool_data(ctx, bosses):
    from site_builder import price
    xd = ctx["ex_per_div"]
    txt = lambda v: html.unescape(price(v, xd).replace("<small>", "").replace("</small>", ""))
    return {
        "isl": [{"r": r, "i": i, "d": d, "k": k[0], "b": k[2:], "c": c, "u": u} for r, i, d, k, c, u in RUMOURS],
        "boss": {b["name"]: {"saga": b["saga"]["tw"], "cost": txt(b["cost"]), "n": b["n"] and round(b["n"]),
                             "prize": "、".join(r["tw"] for r in b["prizes"])} for b in bosses},
        "mods": MODS, "scen": [{"name": n, "note": d, "ws": w, "tab": t, "tb": tb} for n, d, w, t, tb in SCENES],
        "runes": RUNES, "others": OTHER_RUNES, "other": OTHER_RUNE,
        "ico": {k: "r-" + v for k, v in RUNE_EN.items()}, "sagaIco": SAGA_ICO,
    }


TOOL = """<div class='ex-steps' role='tablist'><button data-s='3'>① 地圖裡遇到探險</button><button data-s='1'>② 撿到探險日誌</button><button data-s='2'>③ 開圖前</button></div>
<section class='ex-pane' data-p='1'><p class='see'><b>你會看到</b><span>在輿圖上用日誌時，會跳出一塊「未知的海域」木牌，上面寫著幾句__RUMOUR__。照著點下面同樣的句子。</span></p>
<p class='note'>把背包物品拿起再放下，有時會多顯示第 4、5 條。</p>
<div class='ex-row'><span class='muted'>打法</span><div id='exStyle' class='ex-seg'></div></div>
<div id='exRum' class='cx-chips'></div><div id='exVerdict' aria-live='polite'></div>__PRICES__</section>
<section class='ex-pane' data-p='2'><p class='see'><b>你會看到</b><span>倉庫裡一堆換界石和碑牌，不知道拿哪張。選你要打的內容，複製字串貼到倉庫搜尋（Ctrl+F），亮起來的就是能用的。</span></p>
<div id='exScen' class='ex-seg big'></div><div class='two' id='exMods'></div></section>
<section class='ex-pane' data-p='3'>
<p class='see'><b>你會看到</b><span>地圖裡有個__DET__，周圍散著__REM__、寶箱和旗子。先別放炸藥，截一張圖貼進來，算好順序再放。</span></p>
<div class='ex-bar'><div id='exTools' class='ex-seg'></div><label class='cp'>選截圖<input id='exFile' type='file' accept='image/*' hidden></label>
<button class='cp' id='exAuto'>自動辨識</button><button class='cx-link' id='exUndo'>復原</button><button class='cx-link' id='exReset'>清空標點</button></div>
<p class='note' id='exHint'>Ctrl+V 貼上截圖會自動標點；也可以選工具後在圖上點，拖曳移動，右鍵刪除。</p>
<details class='ex-more ex-spec'><summary>截圖規範</summary><ol>
<li>進場後、<b>放第一顆炸藥前</b>截。</li>
<li>按 Tab <b>開啟疊加地圖</b>，讓遺物、寶箱、旗子的圖示顯示出來。</li>
<li>關掉背包、技能樹、暫停選單等面板，不要蓋住場地。</li>
<li>截<b>整個遊戲畫面</b>，不要裁切或縮小；Win+Shift+S 或 PrtSc 後直接 Ctrl+V。</li>
<li>引爆器要在畫面裡。場地比畫面大時，走到中間再截，或只規劃畫面內的部分。</li>
</ol><p class='note'>辨識只認圖示位置；遺物的孔數和金框符文要自己點。</p></details>
<div class='ex-grid'><div class='ex-cv'><canvas id='exCv' width='1000' height='600'></canvas></div>
<div><div id='exSet' class='ex-set'></div><div id='exEdit'></div><div id='exPlan' aria-live='polite'></div></div></div></section>
<div id='cxToast' role='status'></div>"""


def expedition_body(ctx):
    from site_builder import badge, chg, price
    xd, by = ctx["ex_per_div"], {r["en"]: r for r in ctx["rows"]}
    loot = sorted(((by[en], src) for en, src, _a in LOOT if en in by and by[en].get("flag") != "高估"), key=lambda x: -x[0]["div"])
    bosses = boss_rows(by)
    prices = ""
    if loot:
        prices += _tbl(["值錢的收穫", "今天", "7 日", "來源"],
                       [[_item(r) + f"<div class='atl-b'>{badge(r, xd)}</div>", price(r["div"], xd), chg(r.get("chg7")), E(s)]
                        for r, s in loot], "atl")
    if bosses:
        prices += _tbl(["頭目", "傳奇＋日誌", "高價掉落", "幾場掉 1 顆回本"],
                       [[f"<b>{E(x['name'])}</b>", price(x["cost"], xd),
                         "<br>".join(f"{E(r['tw'])}（{price(r['div'], xd)}）" for r in x["prizes"]) or "-",
                         (f"<b class='atl-n'>{x['n']:,.0f} 場</b>" if x["n"] else "賣掉傳奇")
                         + (f"<br><small class='muted'>{E(x['note'])}</small>" if x["note"] else "")] for x in bosses], "atl")
    prices = f"<details class='ex-more'><summary>今天的價格與頭目回本</summary>{prices}</details>" if prices else ""
    data = json.dumps(tool_data(ctx, bosses), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>怎麼算的、哪些不確定</summary><ul class='tips'>"
             "<li>島嶼分數：Gamerch 的建議等級；頭目島用今天的回本場數。</li>"
             "<li>路線：在炸藥數量內，算出總分最高的引爆順序；遺物的金框符文會加成之後炸到的所有東西，同一種不重複。</li>"
             "<li>分數是相對優先度，不是通貨。沒有公開掉率。</li>"
             "<li>炸藥的範圍和放置距離沒有公開數值，要自己對著截圖調整。</li>"
             "<li>截圖辨識是拿遊戲圖示比對，只用一張 0.5.5 的影片畫面測過；搜尋字串還沒在遊戲裡貼過。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li></ul>"
             + _src(("PoE2DB 探險", "https://poe2db.tw/tw/Expedition"), ("PoE2DB 島嶼傳言", RUMOURS_URL), ("Gamerch", GAMERCH),
                    ("Gamerch 遺物", REMNANT), ("惡魔貓 0.5.5", DEVILCAT), ("惡魔貓 1.0 正則", "https://devilcatpoe.com/leagues/tablet-regex-1-0"))
             + f"<p class='note src'>檢查到版本 {CHECKED}。</p></details>")
    top = loot[0][0] if loot else None
    cells = [("det", "地圖裡看到什麼", "一個引爆器，周圍散著發光的遺物、寶箱和旗子"),
             ("bomb", "你要做什麼", "從引爆器一顆接一顆放炸藥，圈住想要的再引爆"),
             ("logbook", "會拿到什麼", "炸出來的怪和寶箱會掉探險日誌，用日誌開大型探險島"),
             ("flux", "值錢的是哪個", f"今天最貴：{E(top['tw'])}（{price(top['div'], xd)}）" if top else "熔劑、維里西姆和頭目掉的寶石")]
    tool = (TOOL.replace("__PRICES__", prices)
            .replace("__RUMOUR__", term("傳言", "每句傳言代表這本日誌會開出的一座島，例如「殞落群星……」是殞空荒原"))
            .replace("__DET__", term("引爆器", "探險的起點；炸藥要從它開始，一顆接著一顆往外放，最後回來按它引爆"))
            .replace("__REM__", term("遺物", "維里西姆遺物：被炸到後，它上面的符文會套用在之後炸出來的怪和寶箱上")))
    return (_crumb("探險") + "<h1 class='ex-h'>死境探險</h1>" + quick30("expedition", cells) + tool + notes
            + f"<script>const EX={data};</script><script src='expedition.js'></script>")


# 機制代號（mechanics.MECH 的 key）→ (檔名, 標題, 產生內容的函式, 一句話)
GUIDES = {"Expedition": ("atlas-expedition.html", "探險", expedition_body, "開日誌、選換界石與碑牌、場內路線，三步驟決策工具")}


def _discover():
    """其他玩法各自一個 atlas_<名稱>.py，裡面放 GUIDE = (機制代號, 檔名, 標題, body 函式, 一句說明)，這裡自動掛上。"""
    import glob, importlib, os
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "atlas_*.py"))):
        name = os.path.basename(f)[:-3]
        if name == "atlas_pages":
            continue
        g = getattr(importlib.import_module(name), "GUIDE", None)
        if g:
            GUIDES[g[0]] = tuple(g[1:])


_discover()


def index_body(ctx):
    from site_builder import price
    xd, mech = ctx["ex_per_div"], ctx.get("mech") or []
    b = ["<section class='hero atl-hero'><h1>輿圖玩法</h1><p class='lead'>每種機制一頁，只講怎麼賺最多，價格每天更新。</p></section>",
         "<section><h2>攻略</h2><div class='cards'>"]
    b += [f"<a class='card atl-link' href='{f}'><h3>{E(t)}</h3><p>{E(d)}</p></a>" for f, t, _fn, d in GUIDES.values()]
    b.append("</div></section>")
    if mech:
        rows = []
        for i, x in enumerate(mech, 1):
            g = GUIDES.get(x["type"])
            name = f"<a href='{g[0]}'><b>{E(x['name'])}</b></a>" if g else f"<b>{E(x['name'])}</b>"
            rows.append([str(i), name, f"{x['score']:.2f} <small>神聖石</small>",
                         "、".join(f"{E(tw)}（{price(d, xd)}）" for tw, _en, d in x["top"])])
        b.append("<section><h2>今天哪種機制的掉落最值錢</h2><p class='note'>依前 5 名掉落物的平均價格排序，是掉落物值多少，不是每小時收益。"
                 "探險的頭目寶石和阿德爾的傳承屬於其他物品類別，沒有算進這裡，所以探險實際更高。</p>"
                 + _tbl(["名次", "機制", "前 5 名平均", "最值錢的掉落"], rows, "atl") + "</section>")
    return "".join(b)


def pages(ctx):
    """[(檔名, 標題, 內容)]，給 site_builder.publish 用。"""
    return [("atlas.html", "輿圖玩法", index_body(ctx))] + [(f, f"{t}｜輿圖玩法", _with_pinnacle(k, fn(ctx), ctx)) for k, (f, t, fn, _d) in GUIDES.items()]
