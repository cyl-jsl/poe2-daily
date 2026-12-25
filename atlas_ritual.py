"""祭祀（Ritual）玩法頁，分頁照遊玩順序：看到祭壇 → 打完開商店 → 開圖前 → 點天賦。

畫面在 web/atlas-ritual.js、樣式在 web/atlas-ritual.css、圖示在 web/icons/ritual/。
詞綴與天賦的文字是 PoE2DB 正體中文站的官方譯文；改版時要重新對照，並更新 CHECKED。
沒有公開的貢禮價格與掉率，所以不估每小時收益；商店那步讓玩家輸入畫面上的貢禮價格來比。
"""
import html
import json

from atlas_pages import E, _crumb, _src, _tbl, quick30, term

CHECKED = "1.0.1（2026-12-25）"
DB = "https://poe2db.tw/tw/Ritual"
DB_TABLET = "https://poe2db.tw/tw/Ritual_Tablet"
DB_OMEN = "https://poe2db.tw/tw/Omen"
PATCH = "https://pathofexile2.com/community/post/683"
GAMERCH = "https://gamerch.com/poe2/897797?hl=zh-TW"
GAMERCH_ATLAS = "https://gamerch.com/poe2/892744?hl=zh-TW"
MAXROLL = "https://maxroll.gg/poe2/resources/ritual"
DEVILCAT = "https://devilcatpoe.com/leagues/modo-ritual-0-5-5"
DEVILCAT_RX = "https://devilcatpoe.com/leagues/tablet-regex-1-0"

# 名詞一句說明（來源：惡魔貓祭祀攻略、Maxroll、Gamerch、PoE2DB 預兆頁）；頁面上第一次出現時用
TIPS = {
    "貢禮": "在祭壇圈內殺怪拿到的點數，只能在這張圖的祭祀商店花",
    "恩惠": "祭祀商店裡用貢禮換的獎勵，主要是預兆和傳奇裝備",
    "預兆": "啟用後改變下一次工藝通貨效果的道具，做裝的人會買",
    "推遲": "付一小筆貢禮把買不起的恩惠留住，之後的祭祀會再出現、而且更便宜",
    "重骰": "花貢禮把整頁恩惠換一批",
    "上貢": "把剩下的貢禮全部存進商店下方的進度條，存滿給一張覲見國王",
    "覲見國王": "打祭祀頭目「迷霧之王」的門票，可以賣",
    "無名之儀": "打贏迷霧之王拿到國王首級後開的玩法：連打幾張一定有祭祀的地圖",
    "祭祀碑牌": "用在換界石上，保證這張圖有祭祀，並帶祭祀專屬加成",
}


def T(k):
    return term(k, TIPS[k])


# ── ① 輿圖天賦（PoE2DB 的 Atlas passive skill 清單，共 20 種）──
# key: (名稱, 圖示, 效果, 解鎖條件：""｜"boss"=需要擊敗祭祀巔峰頭目｜"rite"=需要開始無名之儀)
NODES = {
    "defer": ("耐心奉獻", "n-woe", "推遲恩惠的貢禮 −50%，推遲的恩惠快 50% 再出現", ""),
    "reroll": ("誘人提案", "n-reroll", "恩惠可多重骰 1 次", ""),
    "reborn": ("生於影中", "n-reborn", "復活的怪物成為魔法、稀有的機率各 +40%", ""),
    "small": ("增加貢禮", "n-small", "小點，每點貢禮 +5%（共 18 點）", ""),
    "unseen": ("喚出隱匿之物", "n-defer", "祭壇 15% 機率蓋在召喚法陣上，啟動時多召喚一隻頭目", ""),
    "between": ("介於兩界", "n-between", "祭壇會生成一個荒林妖精", ""),
    "enmity": ("遠古宿怨", "n-defer", "獻祭被魂靈掌控或附身的怪物，貢禮 +25%；阿茲莫里魂靈傾向在祭壇中實體化", ""),
    "mist": ("來自迷霧", "n-mist", "祭祀多 1 群荒林怪物", ""),
    "woe": ("旅者之禮", "n-woe", "選一種祭祀類型，遇到機率 +100%（下面選）", ""),
    "free": ("慷慨奉獻", "n-reroll", "重骰有 20% 機率免費", "boss"),
    "queen": ("神祕儀式", "n-queen", "8% 機率變王后的祭祀：恩惠更多，第一組多 10 個預兆", "boss"),
    "invig": ("重振活力的獻祭", "n-invig", "三選一，調整難度和獎勵（下面選）", "boss"),
    "dark": ("散播黑暗", "n-defer", "傳奇物品 50% 機率是該祭祀類型對應的部位", "boss"),
    "tithe": ("皇家什一稅", "n-queen", "上貢時覲見國王的進度 +15%", "rite"),
    "vows": ("祈禱和誓約", "n-invig", "花掉的貢禮有 10% 同時算進覲見國王的進度", "rite"),
    "chant": ("詠唱不絕", "n-chant", "無名之儀多 1 張地圖", "rite"),
    "gather": ("幽影集結", "n-notable", "無名之儀的地圖選項 20% 機率多一條詞綴", "rite"),
    "hour": ("無名時刻", "n-defer", "無名之儀有極低機率提供特定的高價傳奇", "rite"),
    "royal": ("皇家氣度", "n-invig", "已上貢的貢禮也能拿來推遲恩惠，但消耗多 500%", "rite"),
}
LOCK = {"boss": "需擊敗巔峰頭目", "rite": "需開始無名之儀"}
# 目標：(名稱, 一句話, 點的順序)
GOALS = [
    ("預兆", "一般祭祀，最穩", ["defer", "reroll", "reborn", "small", "unseen", "enmity", "between", "free", "queen", "invig"]),
    ("高價傳奇", "賭腰帶等傳奇", ["defer", "reroll", "small", "woe", "dark", "reborn", "free", "invig", "hour"]),
    ("無名之儀", "連續地圖與頭目", ["defer", "reroll", "tithe", "vows", "chant", "gather", "hour", "small", "free", "royal"]),
]
# 重振活力的獻祭三個選項：(什麼時候選, 效果)
INVIG = [
    ("打不穩", "復活怪物的貢禮懲罰 −5%"),
    ("打得穩", "祭壇技能傷害 +50%，恩惠數量 +10%"),
    ("輸出過剩", "復活怪物的貢禮懲罰 −50%；怪物每復活一次堅韌 +20%、傷害 +10%"),
]
# 旅者之禮／散播黑暗：(選項, 對應的傳奇部位)
WOE = [("玷污的", "腰帶、護符、藥劑"), ("衰竭的", "手套、戒指"), ("壓抑的", "頭盔、項鍊"),
       ("感染的", "胸甲、鞋子"), ("擴染的", "武器、副手")]

# ── ② 搜尋字串：(名稱, 搜尋字, 預設門檻或 None, 數字最多幾位, 是否為要避開的, 數值範圍)──
# 碑牌詞綴原文（PoE2DB 祭祀碑牌頁）寫在 web/atlas-ritual.js 的測試旁邊；換界石的寫法沿用探險頁。
MODS = {
    "ws": [("階級", "階級 {n}", 15, 2, False, ""),
           ("怪群大小", "群大小.*{n}", 20, 3, False, ""),
           ("稀有怪物", "稀有怪物.*{n}", 40, 3, False, ""),
           ("怪物效用", "怪物效.*{n}", 30, 3, False, "怪變硬，打得穩再選"),
           ("額外混沌傷害", "外混", None, 0, True, "祭壇本身也打混沌"),
           ("怪物暴擊率", "擊率", None, 0, True, ""),
           ("最大抗性降低", "大抗", None, 0, True, ""),
           ("元素穿透", "穿透", None, 0, True, "")],
    "tab": [("額外重骰次數", "額外重骰{n}", 2, 1, False, "1–3 次"),
            ("獎勵為預兆的機率", "{n}%.*預兆", 50, 2, False, "35–70%"),
            ("獻祭怪物的貢禮", "{n}%區域中被", 20, 2, False, "18–30%"),
            ("重骰所需貢禮減少", "{n}%.*壇重骰", 20, 2, False, "20–30%"),
            ("推遲所需貢禮減少", "{n}%.*壇所需", 20, 2, False, "20–30%"),
            ("推遲的恩惠加快出現", "加快{n}", 30, 2, False, "25–40%"),
            ("不消耗貢禮的機率", "{n}%機率不消", 5, 1, False, "3–6%"),
            ("復活為稀有怪物", "{n}%為稀有", 30, 2, False, "25–40%"),
            ("復活為魔法怪物", "{n}%為魔法", 50, 2, False, "35–70%"),
            ("怪物群大小", "{n}%地圖內的怪物群", 6, 1, False, "5–7%"),
            ("稀有怪物數量", "{n}%地圖含有的稀", 30, 2, False, "25–35%"),
            ("額外變動詞綴", "變動詞", None, 0, False, ""),
            ("傳奇怪物額外詞綴", "傳奇怪物會", None, 0, False, ""),
            ("額外阿茲莫里魂靈", "額外阿茲", None, 0, False, "配遠古宿怨"),
            ("信仰的自由（傳奇碑牌）", "變為雙倍", None, 0, False, "重骰次數 ×2，恩惠貴 10–15%")],
}
WS_AVOID = ["額外混沌傷害", "怪物暴擊率", "最大抗性降低"]
# 開法：(名稱, 說明, 換界石預設, 碑牌預設)
SCENES = [
    ("低投資", "先試水溫", ["怪群大小"] + WS_AVOID, ["獎勵為預兆的機率", "獻祭怪物的貢禮", "推遲所需貢禮減少"]),
    ("重骰型", "多看幾頁恩惠", ["怪群大小"] + WS_AVOID, ["額外重骰次數", "重骰所需貢禮減少", "獎勵為預兆的機率"]),
    ("無名之儀", "高投資", ["階級"] + WS_AVOID, ["信仰的自由（傳奇碑牌）", "額外重骰次數", "獻祭怪物的貢禮"]),
]

# ── ③ 祭壇周圍有什麼：(代號, 名稱, 圖示, 分數)；分數高的先開，之後每座祭壇都會再復活一次 ──
NEAR = [("boss", "頭目／傳奇怪", "head", 4), ("spirit", "魂靈附身怪", "omen-of-the-hunt", 2), ("rare", "稀有怪", "altar", 1)]
# 祭壇種類（PoE2DB Rune Types，權重 0 的不列）
ALTARS = [("汙穢的", "鮮血浪潮掃過場地"), ("受感染", "鼠患湧入"), ("汙染", "混沌膿泡，碰到會爆"),
          ("凝滯之息", "混沌植物放出爆炸之莢"), ("削弱的", "降低你的元素抗性、提高怪物抗性"), ("王后的", "迷霧之后守護，要點神祕儀式")]

# ── ④ 預兆：英文名 → (正體中文, 來源)；來源 r=PoE2DB 祭祀物品清單、g=攻略站列為祭祀獎勵 ──
OMENS = {
    "Omen of Whittling": ("削切之兆", "r"), "Omen of Sinistral Erasure": ("左旋抺除之兆", "r"),
    "Omen of Dextral Erasure": ("右旋抺除之兆", "r"), "Omen of Sinistral Annulment": ("左旋廢止之兆", "r"),
    "Omen of Dextral Annulment": ("右旋廢止之兆", "r"), "Omen of Greater Annulment": ("大幅廢止之兆", "r"),
    "Omen of Greater Exaltation": ("大幅提升之兆", "r"), "Omen of Sinistral Exaltation": ("左旋提升之兆", "r"),
    "Omen of Dextral Exaltation": ("右旋提升之兆", "r"), "Omen of Sinistral Alchemy": ("左旋煉金之兆", "r"),
    "Omen of Dextral Alchemy": ("右旋煉金之兆", "r"), "Omen of Sinistral Coronation": ("左旋加冕之兆", "r"),
    "Omen of Dextral Coronation": ("右旋加冕之兆", "r"), "Omen of Amelioration": ("改善之兆", "r"),
    "Omen of Resurgence": ("復興之兆", "r"), "Omen of Refreshment": ("刷新之兆", "r"),
    "Omen of Chance": ("機會之兆", "g"), "Omen of Sanctification": ("聖化之兆", "g"),
    "Omen of Secret Compartments": ("密室之兆", "g"), "Omen of the Hunt": ("狩獵之兆", "g"),
    "Omen of Reinforcements": ("增援之兆", "g"), "Omen of Answered Prayers": ("回應祈禱之兆", "g"),
    "Omen of Homogenising Exaltation": ("均勻喜悅之兆", "g"), "Omen of Corruption": ("腐化之兆", "g"),
    "Omen of Sinistral Crystallisation": ("左旋結晶之兆", "g"), "Omen of Dextral Crystallisation": ("右旋結晶之兆", "g"),
}
# 1.0.0 起無法取得（官方 patch notes）
REMOVED = ["Omen of Chaotic Rarity", "Omen of Chaotic Quantity", "Omen of Chaotic Monsters", "Omen of Chaotic Effectiveness"]
SRC_TAG = {"r": "PoE2DB", "g": "攻略站"}
KEYS = [("An Audience with the King", "覲見國王", "audience"), ("Head of the King", "國王首級", "head"),
        ("Call of the Shadows", "闇影呼喚", "call")]


def _slug(en):
    return en.lower().replace("'", "").replace(" ", "-")


THIN_VOL = 50  # 成交量低於這個就標「成交少」，價格只當參考


def _thin(r):
    return bool(r and r.get("div") and ((r.get("vol") or 0) < THIN_VOL or r.get("flag") in ("高估", "掛單少")))


def omen_rows(by):
    """今天有價格的排前面、由貴到便宜；沒價格的照原順序放後面。"""
    out = [{"en": en, "tw": tw, "g": g, "ico": _slug(en), "div": (by.get(en) or {}).get("div") or None,
            "thin": _thin(by.get(en))} for en, (tw, g) in OMENS.items()]
    return sorted(out, key=lambda o: -(o["div"] or 0))


def tool_data(ctx, omens):
    by = {r["en"]: r for r in ctx.get("rows") or []}
    return {
        "xd": ctx.get("ex_per_div") or 0,
        "nodes": {k: {"n": n, "i": i, "d": d, "l": LOCK.get(l, "")} for k, (n, i, d, l) in NODES.items()},
        "goals": [{"n": n, "d": d, "o": o} for n, d, o in GOALS], "invig": INVIG, "woe": WOE,
        "mods": MODS, "scen": [{"name": n, "note": d, "ws": w, "tab": t} for n, d, w, t in SCENES],
        "near": NEAR, "tips": TIPS,
        "omens": [{"n": o["tw"], "i": o["ico"], "v": o["div"], "g": o["g"], "t": int(o["thin"])} for o in omens],
        "keys": {ico: (by.get(en) or {}).get("div") or None for en, _tw, ico in KEYS},
    }


def _i(name, cls=""):
    return f"<img class='ex-i {cls}' src='icons/ritual/{name}.webp' alt='' loading='lazy'>"


# 分頁照遊玩順序：進圖怎麼打 → 獎勵怎麼選 → 開圖前帶什麼 → 天賦（最後）
TOOL = """<div class='rt-steps' role='tablist'><button data-s='altar'>看到祭壇</button><button data-s='shop'>打完開商店</button><button data-s='map'>開圖前</button><button data-s='tree'>點天賦</button></div>
<section class='rt-pane' data-p='altar'><p class='see'><b>你會看到</b><span>地圖上有祭壇，畫面正下方寫這張圖還剩幾座。</span></p>
<ul class='rt-rules'>__RULES__</ul><div id='rtAltars'></div><div id='rtOrder' aria-live='polite'></div>__ALTARS__</section>
<section class='rt-pane' data-p='shop'><p class='see'><b>你會看到</b><span>最後一座打完，再點一次祭壇，跳出一頁可以換的獎勵。</span></p>
<div class='card rt-wallet' id='rtWallet'></div>
<p class='note'>點這一頁__FAV__裡看到的，再填它要多少貢禮。</p><div id='rtOmens' class='cx-chips'></div>
<div id='rtCart'></div><div id='rtPlan' aria-live='polite'></div>__PRICES__</section>
<section class='rt-pane' data-p='map'><p class='see'><b>你會看到</b><span>還沒進圖，在倉庫挑換界石和__TAB__的時候。</span></p>
<div id='rtScen' class='ex-seg big'></div><div class='two rt-two' id='rtMods'></div></section>
<section class='rt-pane' data-p='tree'><p class='see'><b>你會看到</b><span>輿圖天賦裡有祭祀的點數可以點。還沒有：照輿圖右側的任務去凱爾塔斯。</span></p>
<div id='rtGoal' class='ex-seg big'></div><div id='rtNodes'></div>
<div class='two rt-two'><div class='card' id='rtInvig'></div><div class='card' id='rtWoe'></div></div></section>
<div id='cxToast' role='status'></div>"""


def quick(omens, xd):
    """30 秒看懂；最後一格帶今天最貴、成交量夠的預兆。"""
    from site_builder import price
    top = next((o for o in omens if o["div"] and not o["thin"]), None)
    last = (f"預兆。今天最貴：<strong>{E(top['tw'])}</strong> {price(top['div'], xd)}" if top
            else "預兆，像削切、廢止、抺除之兆")
    return quick30("ritual", [
        ("ritual/altar", "地圖裡看到什麼", "3–4 座祭壇，畫面正下方寫還剩幾座"),
        ("ritual/head", "你要做什麼", "清掉祭壇旁的怪，點祭壇，怪復活後在圈內再殺一次"),
        ("ritual/altar-done", "會拿到什麼", f"{T('貢禮')}。全部打完後點祭壇，用它換{T('預兆')}和傳奇"),
        ("ritual/" + (top["ico"] if top else "omen-of-whittling"), "值錢的是哪個", last),
    ])


def ritual_body(ctx):
    from site_builder import badge, chg, price
    xd, by = ctx.get("ex_per_div") or 0, {r["en"]: r for r in ctx.get("rows") or []}
    omens = omen_rows(by)
    rules = "".join(f"<li>{_i(ico)}<span>{t}</span></li>" for ico, t in [
        ("altar", "先清掉祭壇旁的怪再點祭壇；一張圖 3–4 座，<b>全部打完</b>才能開商店。"),
        ("head", "圈內殺過的怪，之後<b>每一座</b>都會再復活一次：頭目、稀有怪越早拉進圈內殺越好。"),
        ("audience", f"{T('貢禮')}<b>帶不到下一張圖</b>，離開前花完或{T('上貢')}。"),
    ])
    altars = ("<details class='ex-more'><summary>祭壇種類</summary>"
              + _tbl(["種類", "場地效果"], [[f"<b>{E(n)}</b>", E(d)] for n, d in ALTARS], "atl") + "</details>")
    priced = [o for o in omens if o["div"]]
    prices = ""
    if priced:
        prices += _tbl(["預兆", "今天", "7 日", "來源"],
                       [[_i(o["ico"]) + f"<b>{E(o['tw'])}</b><div class='atl-b'>{badge(by[o['en']], xd)}</div>",
                         price(o["div"], xd) + (" <span class='cat'>成交少</span>" if o["thin"] else ""), chg(by[o["en"]].get("chg7")), SRC_TAG[o["g"]]] for o in priced], "atl")
    keys = [[_i(ico) + f"<b>{E(tw)}</b>", price(by[en]["div"], xd), chg(by[en].get("chg7"))]
            for en, tw, ico in KEYS if en in by and by[en].get("div")]
    if keys:
        prices += _tbl(["門票", "今天", "7 日"], keys, "atl")
    gone = [by[en] for en in REMOVED if en in by]
    if gone:
        prices += ("<p class='note'>1.0.0 起已無法取得，市場上是舊貨：" + "、".join(E(r["tw"]) for r in gone) + "。</p>")
    prices = f"<details class='ex-more'><summary>今天的預兆與門票價格</summary>{prices}</details>" if prices else ""
    notes = ("<details class='ex-more'><summary>來源、怎麼算的、哪些不確定</summary><ul class='tips'>"
             "<li>「30 秒看懂」和名詞說明：惡魔貓祭祀攻略（0.5.5）、Maxroll 與 Gamerch（1.0）、PoE2DB 預兆頁。</li><li>天賦、碑牌詞綴、預兆的文字與數值：PoE2DB 正體中文站。天賦順序：Gamerch 與 Maxroll 的 1.0 建議；天賦樹的連線與總點數沒查到，順序只代表優先度。</li>"
             "<li>重骰基本 1 次、每次 1,000 貢禮：惡魔貓（0.5.5）與 Gamerch（1.0）。重骰後要留多少：Maxroll 建議 1,000–1,500，惡魔貓建議 2,000，預設取 1,500，可以自己改。</li>"
             "<li>商店建議：扣掉「重骰費＋保留」後，在剩下的貢禮內挑總價最高的組合；買不起但夠貴的建議推遲。只比今天的市價，不含你自己要用的價值。標「成交少」的（成交量低於 50）價格不可靠，買或推遲前先到市集確認。</li>"
             "<li><b>未確認</b>：每個恩惠的貢禮價格、推遲要付幾成、覲見國王要上貢多少、各預兆的出現機率，都沒有公開數值，所以不估每小時收益。</li>"
             "<li><b>未確認</b>：「信仰的自由」的雙倍是否包含天賦和碑牌加的次數；旅者之禮的類型名稱和祭壇種類表的名稱怎麼對應。</li>"
             "<li><b>未確認</b>：標「攻略站」的預兆是攻略站列為祭祀獎勵、PoE2DB 的祭祀清單沒列的；機會、聖化等 1.0 是否仍只從祭祀出沒有官方說明。</li>"
             "<li>祭壇順序的分數是相對優先度（頭目／傳奇怪 4、魂靈附身 2、稀有 1），不是實測貢禮；魂靈附身的 +25% 要點遠古宿怨。</li>"
             "<li>搜尋字串照 PoE2DB 的詞綴原文寫並跑過比對測試，還沒在遊戲裡貼過。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li></ul>"
             + _src(("PoE2DB 祭祀", DB), ("PoE2DB 祭祀碑牌", DB_TABLET), ("PoE2DB 預兆", DB_OMEN), ("官方 1.0.0 更新", PATCH),
                    ("Gamerch 祭祀", GAMERCH), ("Gamerch 輿圖天賦", GAMERCH_ATLAS), ("Maxroll", MAXROLL),
                    ("惡魔貓 0.5.5", DEVILCAT), ("惡魔貓 1.0 正則", DEVILCAT_RX))
             + f"<p class='note src'>檢查到版本 {CHECKED}。</p></details>")
    data = json.dumps(tool_data(ctx, omens), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    tool = (TOOL.replace("__RULES__", rules).replace("__ALTARS__", altars).replace("__PRICES__", prices)
            .replace("__FAV__", T("恩惠")).replace("__TAB__", T("祭祀碑牌")))
    return ("<link rel='stylesheet' href='atlas-ritual.css'>" + _crumb("祭祀")
            + f"<h1 class='ex-h'>{_i('ritual', 'lg')}祭祀</h1>" + quick(omens, xd) + tool + notes
            + f"<script>const RT={data};</script><script src='atlas-ritual.js'></script>")


GUIDE = ("Ritual", "atlas-ritual.html", "祭祀", ritual_body, "先開哪座祭壇、商店貢禮怎麼花、開圖前帶什麼、天賦怎麼點")
