"""譫妄玩法頁（atlas-delirium.html）。互動在 web/atlas-delirium.js，樣式在 web/atlas-delirium.css。

詞綴、天賦、情感的文字與數值取自 PoE2DB 正體中文站（遊戲檔案）；流程細節對照 Maxroll、Metabot、Gamerch。
查不到或互相矛盾的，資料裡用 unsure 標出來，頁面會顯示「未確認」。價格每天從 ctx["rows"] 帶入。
"""
import json

from atlas_pages import E, _crumb, _src, quick30, term

CHECKED = "1.0.1（2026-12-25）"
DB = "https://poe2db.tw/tw/Delirium"
DB_TAB = "https://poe2db.tw/tw/Delirium_Tablet"
DB_SPL = "https://poe2db.tw/tw/Simulacrum_Splinter"
DB_SIM = "https://poe2db.tw/tw/Simulacrum"
MAXROLL = "https://maxroll.gg/poe2/resources/delirium"
METABOT = "https://metabot.gg/en/path-of-exile-2/mechanics/delirium"
GAMERCH = "https://gamerch.com/poe2/897484?hl=zh-TW"
GF = "https://guides-factory.com/guides/poe2-delirium-farming-guide"
WIKI31 = "https://www.poe2wiki.net/wiki/3-to-1"
PATCH = "https://pathofexile2.com/community/post/683"

# 液態情感：(圖示, 英文名, 正體中文名, 滴注換界石的譫妄 %, 滴注換界石的加成, 用途代號)。順序＝階級，3 個同種可合成下一階。
EMOTIONS = [
    ("ire", "Diluted Liquid Ire", "稀釋的液態憤怒", 7, "增加20%魔法怪物", "magic"),
    ("guilt", "Diluted Liquid Guilt", "稀釋的液態罪惡", 9, "增加8%怪物群大小", "pack"),
    ("greed", "Diluted Liquid Greed", "稀釋的液態貪婪", 10, "增加8%找到的物品稀有度", "rarity"),
    ("paranoia", "Liquid Paranoia", "液態偏執", 12, "增加15%稀有怪物", "rare"),
    ("envy", "Liquid Envy", "液態忌妒", 15, "增加30%此區域找到的換界石", "ws"),
    ("disgust", "Liquid Disgust", "液態厭惡", 18, "增加30%區域中找到的碑牌", "tablet"),
    ("despair", "Liquid Despair", "液態絕望", 20, "增加30%你地圖內掉落幻像斷片的堆疊數量", "splinter"),
    ("fear", "Concentrated Liquid Fear", "濃縮液態恐懼", 22, "稀有怪物有25%滿溢機率獲得一條額外詞綴", "raremod"),
    ("suffering", "Concentrated Liquid Suffering", "濃縮液態苦難", 25, "你地圖內的傳奇怪物會擁有1個額外的詞綴", "unique"),
    ("isolation", "Concentrated Liquid Isolation", "濃縮液態孤立", 50, "", ""),
]
# 增幅情感：只從迷霧裡的傳奇怪物掉（要點天賦），不在合成鏈上。(圖示, 英文名, 中文名, 譫妄 %, 掉落的怪物類型)
POTENT = [
    ("melancholy", "Potent Liquid Melancholy", "增幅液態憂鬱", 50, "人形"),
    ("ferocity", "Potent Liquid Ferocity", "增幅液態蔑視", 50, "野獸"),
    ("contempt", "Potent Liquid Contempt", "增幅液態怨恨", 50, "創造物"),
]
# 滴注目標：(代號, 按鈕文字, 一定要有的情感圖示)
INSTIL_GOALS = [("splinter", "幻像斷片", "despair"), ("rare", "稀有怪物", "paranoia"), ("tablet", "碑牌", "disgust"),
                ("ws", "換界石", "envy"), ("max", "譫妄 % 最高", "")]

# 輿圖天賦：(名稱, 效果（官方譯文）, 前置條件, Metabot 建議點到這裡時的累計點數, 對哪些目標是關鍵)
NODES = [
    ("鏡子……鏡子！", "增加50%在譫妄迷霧中顯現的破裂之鏡數量", "", 2, "sel"),
    ("無處可藏……", "譫妄迷霧總是擴散至幻像異界周圍的所有地圖", "", 6, "s"),
    ("我知道你童年的恐懼……", "增加25%怪物掉落的液態情感數量；找到的液態情感有20%機率為遠古液態情感", "", 6, "e"),
    ("你不能就這樣醒來。", "減少30%譫妄迷霧消散速度；幻像異界波次之間生成碎片，可選一次", "", 8, "sel"),
    ("從我的頭裡滾出去！", "譫妄迷霧中的魔法怪物有25%機率擁有一條額外譫妄詞綴", "", 12, "e"),
    ("這些惡魔是你的了...", "稀有怪物在迷霧中時，總是會顯現譫妄惡魔", "", 12, ""),
    ("來吧！面對我！", "增加25%譫妄迷霧中生成額外傳奇頭目碎片的機率；擊殺傳奇怪物會暫停譫妄的倒數計時器10秒", "", 16, "l"),
    ("你再也嚇不到我了！", "迷霧中擊殺的傳奇怪物：人形5%掉增幅液態憂鬱、野獸5%掉增幅液態蔑視、創造物5%掉增幅液態怨恨", "啟動一面宏偉之鏡", 16, "el"),
    ("你確定要那樣做嗎？", "擁有宏偉之鏡的地圖同時會擁有譫妄鏡面；幻像異界波次之間的碎片有20%機率允許多次選擇", "啟動一面宏偉之鏡", 22, "s"),
    ("我現在看清你的本性了！", "譫妄迷霧可以顯化無常碎片：為地圖頭目新增一名額外頭目，或保證出現宏偉之鏡", "啟動一面宏偉之鏡", 22, "sl"),
    ("這就是你的能耐嗎？！", "增加50%譫妄迷霧中生成額外增幅碎片的機率", "啟動一面宏偉之鏡", 22, "l"),
    ("這是關於我……還是你？", "地圖區域等級75級以上中的譫妄怪物可以掉落幻像斷片；找到的妄想症珠寶有10%機率配置3個核心天賦", "完成一場幻像異界", 26, "s"),
    ("你以為你自由了嗎？", "譫妄迷霧達到100%譫妄程度時有25%機率轉化一個額外幻像異界", "完成一場幻像異界", 26, "s"),
    ("夢魘重現", "二選一：譫妄迷霧中的地圖擁有+30%額外譫妄程度，或譫妄迷霧額外擴散至+4個地圖", "擊敗譫妄巔峰頭目", 30, "s"),
    ("我不再孤身一人！", "在譫妄迷霧中的阿茲莫里魂靈每10秒顯現一面破裂之鏡", "", 30, ""),
]
NODE_GOALS = [("s", "斷片與幻像異界", "splinter"), ("e", "液態情感", "despair"), ("l", "頭目與增幅情感", "boss")]

# 搜尋字串：(名稱, 搜尋字（{n} 換成門檻）, 預設門檻或 None, 數字最多幾位, 是否為要避開的, 數值範圍, 詞綴原文範例)
WS_MODS = [
    ("階級", "階級 {n}", 15, 2, False, "幻像斷片要區域等級 75+", "換界石（階級 15）"),
    ("物品稀有度", "物品稀有度.*{n}", 40, 3, False, "", "物品稀有度: +45%"),
    ("怪物效用", "怪物效.*{n}", 30, 3, False, "", "怪物效用: +32%"),
    ("稀有怪物", "稀有怪物.*{n}", 40, 3, False, "", "稀有怪物: +40%"),
    ("怪群大小", "群大小.*{n}", 20, 3, False, "", "怪群大小: +25%"),
    ("已滴注情感", "玩家的譫妄", None, 0, False, "找已經灌過的", "區域中玩家的譫妄為20%"),
    ("額外混沌傷害", "外混", None, 0, True, "", "怪物獲得40%傷害的額外混沌傷害"),
    ("怪物暴擊率", "擊率", None, 0, True, "", "怪物增加300%暴擊率"),
    ("最大抗性降低", "大抗", None, 0, True, "", "玩家-10%最大抗性"),
    ("元素穿透", "穿透", None, 0, True, "", "怪物傷害穿透25%元素抗性"),
    ("恢復變少", "護盾恢復率", None, 0, True, "", "玩家減少50%生命與能量護盾恢復率"),
]
TAB_MODS = [
    ("幻像斷片數量", "{n}%.*幻像斷", 20, 2, False, "後綴 15–30%", "增加20%地圖內掉落的幻像斷片數量"),
    ("破碎之鏡", "{n}%.*破碎之", 20, 2, False, "後綴 15–30%", "增加20%地圖內的譫妄生成破碎之鏡"),
    ("裂鏡碎片", "{n}%裂鏡", 18, 2, False, "後綴 12–26%", "地圖中的譫妄迷霧增加20%裂鏡碎片的生成量"),
    ("譫妄怪物群", "{n}%.*妄怪物", 20, 2, False, "後綴 15–30%", "增加20%地圖內的譫妄怪物怪物群大小"),
    ("傳奇頭目機率", "{n}%更多機", 20, 2, False, "後綴 15–30%", "地圖內的譫妄有20%更多機率生成傳奇頭目"),
    ("玩家譫妄程度", "{n}%玩家", 20, 2, False, "後綴 15–30%，怪更強", "地圖中的譫妄會增加20%玩家的譫妄程度"),
    ("迷霧消散變慢", "{n}%.*消散速", 25, 2, False, "後綴 20–30%", "減少25%地圖內的譫妄迷霧消散速度"),
    ("消散前多撐幾秒", "持續{n}秒", 9, 2, False, "後綴 6–12 秒", "地圖內含有的譫妄迷霧會在消散前額外持續9秒"),
    ("殺稀有怪暫停", "暫停{n}秒", 4, 1, False, "後綴 3–5 秒", "地圖內的譫妄迷霧在擊殺稀有怪物時會暫停4秒"),
    ("稀有怪物數量", "{n}%地圖含有的稀", 30, 2, False, "前綴 25–35%", "增加30%地圖含有的稀有怪物數量"),
    ("怪物稀有度", "{n}%怪物稀", 18, 2, False, "前綴 15–20%", "地圖增加18%怪物稀有度"),
    ("魔法怪物", "{n}%地圖含有的魔", 35, 2, False, "前綴 30–40%", "增加35%地圖含有的魔法怪物"),
    ("怪物群大小", "{n}%地圖內的怪物群", 6, 1, False, "前綴 5–7%", "增加6%地圖內的怪物群大小"),
    ("物品稀有度", "{n}%地圖內找到的物", 10, 2, False, "前綴 8–12%", "增加10%地圖內找到的物品稀有度"),
    ("怪物效用", "{n}%怪物的效", 12, 2, False, "前綴 10–15%", "增加12%怪物的效用"),
    ("傳奇怪物額外詞綴", "傳奇怪物會", None, 0, False, "後綴", "傳奇怪物會擁有1個額外的詞綴"),
    ("額外變動詞綴", "變動詞", None, 0, False, "後綴", "地圖有1個額外變動詞綴"),
]
# 碑牌其餘詞綴原文（不提供勾選，只拿來驗證搜尋字串不會誤中）
TAB_OTHER = ["增加30%地圖內所獲取的金幣數量", "增加15%地圖內所獲取的經驗量", "地圖內含有額外的2個稀有箱子", "增加35%地圖內找到的換界石數量",
             "增加80%地圖內含有神殿的機率", "地圖內含有額外的1個神殿", "增加80%地圖內有含有保險箱的機率", "地圖內含有額外的1個保險箱",
             "增加80%地圖內含有精髓的機率", "地圖內含有額外的1個精髓", "增加80%地圖內有含有阿茲莫里魂靈的機率", "地圖內含有1個額外阿茲莫里魂靈",
             "增加80%地圖內含有盜賊流亡者的機率", "地圖內含有1名額外盜賊流亡者", "地圖內含有額外的1個召喚法陣", "增加80%地圖內有含有召喚法陣的機率",
             "在地圖內加入一個譫妄之鏡", "剩餘10次使用次數"]
# 開圖目標：(名稱, 換界石預設勾選, 碑牌預設勾選)
BASE_AVOID = ["額外混沌傷害", "怪物暴擊率", "最大抗性降低"]
SCENES = [
    ("刷斷片", ["階級"] + BASE_AVOID, ["幻像斷片數量", "破碎之鏡", "譫妄怪物群"]),
    ("刷情感", ["稀有怪物"] + BASE_AVOID, ["破碎之鏡", "譫妄怪物群", "稀有怪物數量"]),
    ("打頭目", ["階級"] + BASE_AVOID, ["傳奇頭目機率", "裂鏡碎片", "傳奇怪物額外詞綴"]),
    ("撐時間", ["階級"] + BASE_AVOID, ["迷霧消散變慢", "消散前多撐幾秒", "殺稀有怪暫停"]),
]

# 裂鏡碎片：(圖示, 顏色, 種類, 會發生什麼, 建議, 是否未確認)
SHARDS = [
    ("s-purple", "紫", "增幅碎片", "稀有譫妄怪加詞綴，或召喚更難更肥的怪", "踩", False),
    ("s-teal", "青", "增幅碎片", "同上；Guides Factory 說青色會暫停迷霧", "踩", True),
    ("s-orange", "橘", "欺瞞碎片", "召喚譫妄頭目科賽斯或歐姆弗畢亞", "打得贏才踩", False),
    ("s-red", "紅", "欺瞞碎片", "通往穢惡泥沼，掉 2 條滴注天賦的項鍊基底", "踩", False),
    ("s-blue", "藍", "無常碎片", "要點天賦才出現：鏡像地圖頭目，或保證宏偉之鏡", "踩", True),
]
# 幻像異界波次之間的選項：(名稱, 效果)
WAVE_PICKS = [("純粹情感", "加怪，掉液態情感；Gamerch 建議優先"), ("頂尖掠食者", "之後每一波多一隻頭目"), ("升級威脅", "多一條區域詞綴")]


def _p(r):
    return {"d": r["div"], "c": r.get("chg7")} if r and r.get("div") else None


def tool_data(ctx):
    by = {r["en"]: r for r in ctx.get("rows") or []}
    emo = [{"k": k, "tw": tw, "pct": pct, "b": bonus, "g": g, "p": _p(by.get(en)), "a": _p(by.get("Ancient " + en))}
           for k, en, tw, pct, bonus, g in EMOTIONS]
    pot = [{"k": k, "tw": tw, "pct": pct, "from": src, "p": _p(by.get(en)), "a": _p(by.get("Ancient " + en))}
           for k, en, tw, pct, src in POTENT]
    mods = lambda rows: [list(m[:6]) for m in rows]
    return {
        "xd": ctx.get("ex_per_div") or 0, "emo": emo, "pot": pot,
        "sim": _p(by.get("Simulacrum")), "spl": _p(by.get("Simulacrum Splinter")),
        "goals": [{"k": k, "t": t, "need": n} for k, t, n in INSTIL_GOALS],
        "nodes": [{"n": n, "e": e, "req": r, "at": at, "g": g} for n, e, r, at, g in NODES],
        "ngoals": [{"k": k, "t": t, "i": i} for k, t, i in NODE_GOALS],
        "mods": {"ws": mods(WS_MODS), "tab": mods(TAB_MODS)},
        "scen": [{"name": n, "ws": w, "tab": t} for n, w, t in SCENES],
        "shards": [{"i": i, "c": c, "k": k, "d": d, "do": do, "u": u} for i, c, k, d, do, u in SHARDS],
        "waves": [{"n": n, "d": d} for n, d in WAVE_PICKS],
    }


# 專有名詞的一句說明（來源同頁尾：PoE2DB、Maxroll、Gamerch、poe2wiki）
TIPS = {
    "譫妄之鏡": "地圖裡的鏡子，穿過去就開始譫妄迷霧",
    "裂鏡碎片": "迷霧裡地上的碎片，踩了會召怪或頭目",
    "液態情感": "譫妄怪物掉的通貨，可以滴注在換界石上",
    "幻像斷片": "譫妄怪物掉的通貨，300 個合成 1 張幻像異界",
    "幻像異界": "7 波怪的挑戰，要放在譫妄程度 100% 以上的地圖才能打",
    "滴注": "把液態情感用在換界石上，整張圖帶譫妄程度和額外加成",
    "譫妄碑牌": "會在地圖內加入一面譫妄之鏡的碑牌，有使用次數",
    "譫妄程度": "迷霧的強度 %，越高怪越強",
    "宏偉之鏡": "輿圖上的特殊地圖，殺掉兩隻頭目後選一張圖當迷霧中心",
}
t = lambda name: term(name, TIPS[name])


def _see(text):
    return f"<p class='see'><b>你會看到</b><span>{text}</span></p>"


# 分頁照實際遊玩順序：進圖怎麼打 → 掉落怎麼處理 → 開圖前帶什麼 → 進階 → 天賦
def tool_html():
    return ("""<link rel='stylesheet' href='atlas-delirium.css'>
<div class='dl-steps' role='tablist'><button data-s='fog'>碰到鏡子</button><button data-s='loot'>撿到情感</button><button data-s='open'>開圖前</button>
<button data-s='sim'>輿圖起霧</button><button data-s='tree'>點天賦</button></div>
<section class='dl-pane' data-p='fog'>"""
            + _see(f"地圖裡立著一面鏡子（{t('譫妄之鏡')}）。穿過去迷霧開始擴散、倒數開始，地上會出現{t('裂鏡碎片')}。")
            + """<div id='dlRules' class='dl-rules'></div><div id='dlShardGoal' class='ex-seg'></div><div id='dlShards' class='dl-shards'></div>
<div class='card dl-time'><h3>這張圖多賺幾秒</h3><div id='dlTime'></div><div id='dlTimeOut' class='dl-big' aria-live='polite'></div></div></section>
<section class='dl-pane' data-p='loot'>"""
            + _see(f"打完迷霧，背包裡多了{t('液態情感')}或{t('幻像斷片')}，要決定賣掉還是合成。")
            + """<div class='card'><h3 id='dlSplH'></h3><div class='dl-row'><span class='muted'>手上斷片</span><div class='cx-num' id='dlSplN'></div></div>
<div id='dlSplOut' aria-live='polite'></div></div><div id='dlSell'></div></section>
<section class='dl-pane' data-p='open'>"""
            + _see(f"回到藏身處，要開下一張圖：挑換界石和{t('譫妄碑牌')}，再決定要不要{t('滴注')}。")
            + """<div id='dlScen' class='ex-seg big'></div><div class='two' id='dlMods'></div>
<div class='card dl-ins'><h3 id='dlInsH'></h3><div id='dlInsGoal' class='ex-seg'></div>
<div class='dl-row'><span class='muted'>每張圖預算</span><div class='cx-num' id='dlBudget'></div><span class='muted' id='dlBudgetU'>崇高石</span></div>
<div id='dlSlots' class='dl-slots'></div><div id='dlInsOut' aria-live='polite'></div><div id='dlPick' class='dl-pick'></div></div></section>
<section class='dl-pane' data-p='sim'>"""
            + _see(f"輿圖上有一片迷霧蓋住好幾張圖（打過{t('宏偉之鏡')}之後），或手上有一張{t('幻像異界')}。")
            + """<div class='card'><h3 id='dlFogH'></h3>
<div class='dl-row'><input id='dlFog' type='range' min='0' max='200' step='5' aria-label='迷霧的譫妄程度'><b id='dlFogV'></b></div><div id='dlFogOut' aria-live='polite'></div></div>
<div class='card'><h3 id='dlSimH'></h3><div id='dlSimOut'></div></div></section>
<section class='dl-pane' data-p='tree'>"""
            + _see("打開輿圖天賦，譫妄那一棵有點數可以點。照順序勾，關鍵的先拿。")
            + """<div id='dlNodeGoal' class='ex-seg'></div><div id='dlPts' class='dl-pts'></div><ol id='dlNodes' class='dl-nodes'></ol></section>
<div id='cxToast' role='status'></div>""")


ICON_OF = {en: "delirium/" + k for k, en, *_ in EMOTIONS + POTENT}
ICON_OF.update({"Simulacrum": "delirium/simulacrum", "Simulacrum Splinter": "delirium/splinter"})


def _money(div, xd):
    if div >= 1 or not xd:
        return f"{div:,.1f} 神聖石"
    ex = div * xd
    return f"{ex:,.1f} 崇高石" if ex >= 0.1 else f"{ex:.2f} 崇高石"


def quick_cells(ctx):
    """30 秒看懂的四格；最後一格帶今天最貴的譫妄掉落。"""
    rows = [r for r in ctx.get("rows") or [] if r.get("type") == "Delirium" and r.get("div")]
    if rows:
        top = max(rows, key=lambda r: r["div"])
        en = top.get("en", "")
        icon = ICON_OF.get(en) or ICON_OF.get(en.replace("Ancient ", "", 1)) or "delirium/isolation"
        last = (icon, "值錢的是哪個", f"今天最貴：{E(top.get('tw') or en)}，{_money(top['div'], ctx.get('ex_per_div') or 0)}。")
    else:
        last = ("delirium/isolation", "值錢的是哪個", "今天沒有價格資料，之後到「撿到情感」分頁看。")
    return [
        ("delirium/mirror", "地圖裡看到什麼", "地圖裡立著一面鏡子，叫譫妄之鏡。"),
        ("delirium/boss", "你要做什麼", "穿過鏡子，跟著迷霧一路殺怪，別離開迷霧。"),
        ("delirium/despair", "會拿到什麼", f"{t('液態情感')}和{t('幻像斷片')}，都能直接賣。"),
        last,
    ]


def delirium_body(ctx):
    data = json.dumps(tool_data(ctx), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>來源與哪些不確定</summary><ul class='tips'>"
             "<li>情感的譫妄 % 與加成、碑牌詞綴、天賦效果：PoE2DB（遊戲檔案）。</li>"
             "<li>天賦順序與總點數 31：Metabot（1.0.0b）。巔峰頭目每次給 3 點（Gamerch、Guides Factory），Maxroll 寫 2 點。</li>"
             "<li><b>未確認</b>：一顆換界石能滴注幾個情感、譫妄 % 是否相加。這頁照 0.x 的 3 個、相加來算。</li>"
             "<li><b>未確認</b>：3 個同種情感合成下一階（poe2wiki、Maxroll 重鑄台）沒標明 1.0 是否仍適用；遠古情感能否合成查不到。</li>"
             "<li><b>未確認</b>：紫／青碎片的差別（Guides Factory 與 Maxroll 說法不同）、藍色碎片的種類、迷霧基礎秒數。</li>"
             "<li>離開迷霧超過 4 秒結束：Maxroll。超過 100% 後怪物群不再增加：Gamerch。</li>"
             "<li>幻像異界掉落（妄想症、嗓音、渡鴉之映 0–2 個）：Guides Factory 引用 0.5.x 影片，1.0 未確認。沒有公開掉率，所以不估每小時收益。</li>"
             "<li>交易所金幣手續費沒算進去（PoE2DB：幻像斷片 3、幻像異界 1000 金幣）。</li>"
             "<li>搜尋字串只對照詞綴原文測過，還沒在遊戲裡貼過；換界石屬性那幾行的原文沒有資料可對。</li>"
             "<li>官方 1.0 patch notes 頁面抓不到內文，改用 PoE2DB 上的轉載。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li></ul>"
             + _src(("PoE2DB 譫妄", DB), ("PoE2DB 譫妄碑牌", DB_TAB), ("PoE2DB 幻像斷片", DB_SPL), ("PoE2DB 幻像異界", DB_SIM), ("Maxroll", MAXROLL),
                    ("Metabot", METABOT), ("Gamerch", GAMERCH), ("Guides Factory", GF), ("poe2wiki 3 合 1", WIKI31), ("官方 1.0 patch notes", PATCH))
             + f"<p class='note src'>檢查到版本 {E(CHECKED)}。</p></details>")
    return (_crumb("譫妄") + "<h1 class='ex-h'>譫妄</h1>" + quick30("delirium", quick_cells(ctx)) + tool_html() + notes
            + f"<script>const DL={data};</script><script src='atlas-delirium.js'></script>")


GUIDE = ("Delirium", "atlas-delirium.html", "譫妄", delirium_body, "碰到鏡子怎麼打、情感斷片賣或合成、開圖前帶什麼、幻像異界、天賦")
