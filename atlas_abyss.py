"""深淵玩法頁（atlas-abyss.html）。畫面互動在 web/atlas-abyss.js，樣式在 web/atlas-abyss.css。

資料來源：PoE2DB 正體中文站（遊戲檔案的官方譯文）、poe2wiki.net、poe2brain（GGG KeywordPopups 與官方 patch notes）。
沒有公開掉率，所以不估每小時收益；查不到的在頁面底部列為未確認。改版時要人工更新 CHECKED。
"""
import html
import json

from atlas_pages import E, MODS, _crumb, _src, quick30, term

CHECKED = "1.0.0c（2026-12-25）"
I = "icons/abyss/"

# ── ① 輿圖天賦：(中文, 英文, 圖示, [效果原文], 前置, [適合的目標], [多選一]) ──
# 前置 N/S＝需要封閉北側／南側深淵裂傷；目標 bone 骨頭、omen 預兆、depth 無盡深淵、boss 頭目、mob 怪量
TREE = [
    ("力量平衡", "Balance of Power", "t-AbyssNotable1", ["選擇你在非深淵裂谷中所遭遇的深淵勢力"], "", ["bone", "omen"],
     ["阿姆那姆", "柯戈", "烏拉曼", "任意勢力"]),
    ("詭譎嫌忌", "Strange Aversions", "t-AbyssMonstersSpawn",
     ["烏拉曼：通貨寶箱", "柯戈：武器寶箱", "阿姆那姆：護甲寶箱", "任意勢力：基礎和飾品寶箱"], "", ["bone"], []),
    ("腐敗枯骨", "Rotting Bones", "t-AbyssNotable6", ["增加 25% 找到遠古褻瀆通貨的機率"], "", ["bone"], []),
    ("慘白遺物", "Ghastly Relics", "t-AbyssNotable6", ["深淵坑洞中的大型深淵寶箱會改為一個深淵保險箱"], "", ["bone"], []),
    ("來自地底", "From Below", "t-AbyssNotable3", ["深淵含有額外 1 個坑洞"], "", ["bone", "mob", "omen"], []),
    ("黑暗深淵", "Dark Depths", "t-AbyssTo4",
     ["30% 機率額外 2 個坑洞", "20% 機率額外 3 個坑洞", "10% 機率額外 4 個坑洞"], "", ["bone", "mob", "omen"], []),
    ("坑洞之主", "Lord of the Pit", "t-AbyssMonstersSpawn", ["操縱區域中的深淵坑洞"], "", ["mob"],
     ["坑洞散落於區域各處", "每關閉一個坑洞，深淵怪物效用 +10%", "20% 機率額外一個深淵"]),
    ("蔓延裂縫", "Sprawling Rupture", "t-AbyssCrack", ["增加 25% 深淵生成的怪物數量"], "", ["mob", "omen"], []),
    ("邪穢影響", "Unholy Influence", "t-AbyssNotable3",
     ["增加 100% 深淵怪物擁有深淵詞綴的機率", "增加 100% 深淵怪物擁有巫妖詞綴的機率"], "N", ["omen"], []),
    ("暗血血統", "Dark Bloodlines", "t-AbyssNotable5",
     ["坑洞有 25% 機率使所有生成的怪物至少為魔法", "裂縫有 25% 機率使所有生成的怪物至少為魔法"], "N", ["omen", "mob"], []),
    ("卑劣珍寶", "Vile Treasures", "t-AbyssNotable4", ["增加 50% 找到深淵物品的機率"], "", ["omen", "depth"],
     ["深淵之眼", "徵兆", "族裔輔助"]),
    ("邪惡軍備", "Armaments of Evil", "t-AbyssNotable4",
     ["深淵怪物掉落的階級 5 稀有裝備新增一條褻瀆詞綴", "10% 機率添加 2 條", "必定擁有最大數量的插槽"], "N", [], []),
    ("接近地表", "Close to the Surface", "t-AbyssNotable4",
     ["換界石上的變動詞綴套用至無盡深淵", "每塊深淵碑牌：無盡深淵怪物深淵詞綴機率 +25%",
      "每塊深淵碑牌：無盡深淵怪物巫妖詞綴機率 +25%", "每塊深淵碑牌：無盡深淵怪物群大小 +4%"], "", ["depth", "omen"], []),
    ("深淵之怒", "Abyssal Ire", "t-AbyssNotable2",
     ["區域等級 78 以上的無盡深淵有 25% 機率含有一名頭目", "地圖頭目周遭有 25% 機率出現含有培育之后的烏拉曼坑洞"], "", ["boss"], []),
    ("不死之影", "Shadow of Undeath", "t-AbyssCrack",
     ["增加 50% 盜賊流亡者受到深淵影響的機率", "增加 50% 精髓被深淵影響的機率"], "N", [], []),
    ("根源祝福", "Blessing of the Source", "t-AbyssNotable1", ["找到的水井之心珠寶有 5% 機率多一條褻瀆詞綴"], "N", [], []),
    ("攪動蟲群", "Stir the Swarm", "t-AbyssNotable5", ["完成地圖內的深淵時有 5% 機率使周遭的地圖被深淵佔領"], "S", ["mob"], []),
    ("無盡戰爭", "Endless War", "t-AbyssMonstersSpawn", ["完成被深淵佔據的地圖時有 50% 機率使鄰近的一張地圖也被佔據"], "S", ["mob"], []),
]
SMALL = {"name": "無盡深淵機率", "ico": "t-AtlassAbyssalNode", "n": 17, "each": 10, "goals": ["depth", "boss"]}
GOALS = [("bone", "骨頭", "jaw-a"), ("omen", "預兆", "o-light"), ("depth", "無盡深淵", "eye-tecrod"),
         ("boss", "頭目", "invite"), ("mob", "怪量", "m-pit")]
# 勢力：(名稱, 寶箱, 寶箱裡的骨頭種類 or None, 專屬預兆英文名, 巫妖詞綴)
FACTIONS = [("柯戈", "武器寶箱", "Jawbone", "Omen of the Blackblooded", "柯戈的臨終恐息"),
            ("阿姆那姆", "護甲寶箱", "Rib", "Omen of the Liege", "阿姆那姆的虛無"),
            ("烏拉曼", "通貨寶箱", None, "Omen of the Sovereign", "烏拉曼的軍團")]

# ── ② 深淵碑牌詞綴：格式同 atlas_pages.MODS（名稱, 搜尋字, 預設門檻, 位數, 避開, 範圍說明）──
TABLET = [
    ("深淵怪物數量", "{n}%地圖內的深", 25, 2, False, "20–30%"),
    ("額外稀有怪物", "生成{n}隻", 3, 1, False, "2–3 隻"),
    ("額外 1 道深淵", "額外1道", None, 0, False, ""),
    ("機率額外 4 道深淵", "{n}%機率包含", 30, 2, False, "20–40%"),
    ("褻瀆通貨掉落", "{n}%來自", 25, 2, False, "20–30%"),
    ("坑洞兩倍機率有獎勵", "兩倍機率", None, 0, False, ""),
    ("深淵詞綴機率", "{n}%擁有", 25, 2, False, "20–30%"),
    ("無盡深淵機率", "{n}%機率前往", 15, 2, False, "10–20%"),
    ("每關一坑怪物效用", "{n}%深淵怪物效", 10, 2, False, "8–12%，最多 100%"),
]
# 詞綴原文（PoE2DB 正體中文站，數字填入範圍內的值），給測試對照搜尋字串用
TABLET_TEXT = {
    "深淵怪物數量": "增加{n}%地圖內的深淵生成的怪物數量",
    "額外稀有怪物": "地圖內的深淵生成{n}隻額外稀有怪物",
    "額外 1 道深淵": "地圖內含有額外1道深淵",
    "機率額外 4 道深淵": "地圖有{n}%機率包含4道額外深淵",
    "褻瀆通貨掉落": "增加{n}%來自地圖內深淵的褻瀆通貨掉落機率",
    "坑洞兩倍機率有獎勵": "地圖內的深淵坑洞有兩倍機率含有獎勵",
    "深淵詞綴機率": "地圖內的深淵怪物增加{n}%擁有深淵詞綴的機率",
    "無盡深淵機率": "地圖內的深淵增加有{n}%機率前往無盡深淵",
    "每關一坑怪物效用": "每有一個已關閉的坑洞，增加{n}%深淵怪物效用，最多100%",
}
TABLET_ON = ["深淵怪物數量", "額外 1 道深淵", "褻瀆通貨掉落"]
WS_ON = ["階級", "額外混沌傷害", "怪物暴擊率", "最大抗性降低"]

# ── ③ 怪物詞綴：(中文, 英文, 原本的詞綴, 種類 a 深淵/l 巫妖, 會怎樣, 怎麼處理, 掉落) ──
MMODS = [
    ("柯戈的臨終恐息", "Kurgal's Final Gasp", "暫時復活", "l", "死後復活並強化，身上有紫色特效", "要殺兩次；第二次同樣給經驗和掉落",
     ["Omen of the Blackblooded", "*"]),
    ("烏拉曼的軍團", "Ulaman's Legion", "雙生", "l", "多生 1–2 隻分身", "分身一起清", ["Omen of the Sovereign", "*", "額外通貨"]),
    ("阿姆那姆的虛無", "Amanamu's Void", "鄰近實體", "l", "原地放一大團黑霧；你和怪要同在霧內或同在霧外才打得到", "用下面的切換看在哪裡殺",
     ["Omen of the Liege", "*"]),
    ("靈魂吸收者", "Soul Siphoner", "吸取魔力", "a", "兩圈綠環：外圈物理持續傷害＋技能速度變慢，內圈物理持續傷害＋你的傷害變低", "站到環外打", []),
    ("易爆靈魂", "Volatile Souls", "易爆", "a", "紅綠球追著你爆炸", "一直移動，別停", []),
    ("不穩定亡靈", "Unstable Revenants", "被擊中召喚幻影", "a", "被打就生亡靈，慢慢追你，碰到後延遲爆炸", "被碰到就離開原地", []),
    ("影魅行者", "Shade Walker", "遁影", "a", "傳送到遠處的敵人身上，留煙霧和褻瀆地面", "離開綠色地面", []),
    ("岩卜符文", "Lithomantic Runes", "週期性元素爆炸", "a", "地上放數個符文，踩到才爆（1.0 啟動延遲變長）", "別踩符文", []),
    ("不朽意志", "Undying Will", "週期性無敵光環", "a", "綠色光環內的友軍無敵", "先殺帶光環的，或把其他怪引出光環", []),
    ("布巴尼克的線索", "Bubonic Trail", "元素足跡", "a", "走過的路留下褻瀆地面", "不要追在牠後面", []),
    ("水晶屏障", "Crystalline Barrier", "冰牢", "a", "用水晶圍住一小塊區域，靠近後延遲爆炸", "被圍住就翻滾出去", []),
    ("魂火噴泉", "Soulflame Geysers", "火牆", "a", "週期性放一排紅綠噴泉", "離開那條線", []),
    ("隕星末途", "Meteoric Demise", "轟炸", "a", "地面碎塊飛起再砸回原地", "看到地面隆起就離開", []),
    ("靈魂爆發", "Eruption of Souls", "閃電風暴", "a", "生一座火山，短時間持續噴投射物", "離火山遠一點", []),
    ("骷髏馬克的褻瀆", "Kulemak's Desecration", "元素之觸", "a", "週期性召出幻影，朝固定方向射綠色光束，物理持續傷害", "不要站在光束線上", []),
    ("噬魂者", "Soul Eater", "", "a", "周圍每死一隻怪：技能速度 +1%、承受傷害 -2%，最多 50 層", "先殺牠，再清小怪", []),
    ("竊命光環", "", "", "a", "效果未確認", "", []),
]
# 霧外掉的五種通用預兆（poe2wiki）
OMENS_ANY = ["Omen of Light", "Omen of Abyssal Echoes", "Omen of Sinistral Necromancy", "Omen of Dextral Necromancy",
             "Omen of Putrefaction"]

# ── ⑤ 掉落：(英文, 圖示, 從哪裡來, 怎麼處理) ──
BONES = [("Jawbone", "顎骨", "武器、箭袋", "jaw"), ("Rib", "肋骨", "護甲", "rib"), ("Collarbone", "鎖骨", "項鍊、戒指、腰帶", "col")]
TIERS = [("Gnawed", "破碎", "g", "物品等級 ≤ 64"), ("Preserved", "保存良好", "p", ""), ("Ancient", "古老", "a", "詞綴等級 ≥ 40")]
LOOT = [
    ("Preserved Cranium", "cranium", "深淵寶庫", "褻瀆珠寶"),
    ("Altered Collarbone", "col-x", "創世之樹（不是深淵掉的）", ""),
    ("Tecrod's Gaze", "eye-tecrod", "無盡深淵終點大寶庫", ""),
    ("Ulaman's Gaze", "eye-ulaman", "無盡深淵終點大寶庫", ""),
    ("Amanamu's Gaze", "eye-amanamu", "無盡深淵終點大寶庫", ""),
    ("Kurgal's Gaze", "eye-kurgal", "無盡深淵終點大寶庫", ""),
    ("Kulemak's Invitation", "invite", "深淵頭目", "賣，或到靈魂之井打骷髏馬克的容器"),
    ("Omen of Light", "o-light", "巫妖詞綴稀有怪（霧外）；無盡深淵的稀有怪", ""),
    ("Omen of Abyssal Echoes", "o-echo", "巫妖詞綴稀有怪（霧外）", ""),
    ("Omen of Sinistral Necromancy", "o-sin", "巫妖詞綴稀有怪（霧外）", ""),
    ("Omen of Dextral Necromancy", "o-dex", "巫妖詞綴稀有怪（霧外）", ""),
    ("Omen of Putrefaction", "o-putre", "巫妖詞綴稀有怪（霧外）", ""),
    ("Omen of the Blackblooded", "o-kurgal", "柯戈的臨終恐息", ""),
    ("Omen of the Liege", "o-amanamu", "阿姆那姆的虛無（霧內擊殺）", ""),
    ("Omen of the Sovereign", "o-ulaman", "烏拉曼的軍團", ""),
    ("Amanamu's Tithe", "", "無盡深淵終點大寶庫", ""),
    ("Tecrod's Revenge", "", "無盡深淵終點大寶庫、骷髏馬克的容器", ""),
    ("Kurgal's Leash", "", "無盡深淵終點大寶庫", ""),
    ("Kulemak's Dominion", "", "無盡深淵終點大寶庫", ""),
    ("Essence of the Abyss", "", "深淵附近的精髓怪", ""),
]
ICO = {"Omen of Light": "o-light", "Omen of Abyssal Echoes": "o-echo", "Omen of Sinistral Necromancy": "o-sin",
       "Omen of Dextral Necromancy": "o-dex", "Omen of Putrefaction": "o-putre", "Omen of the Blackblooded": "o-kurgal",
       "Omen of the Liege": "o-amanamu", "Omen of the Sovereign": "o-ulaman"}
OMEN_TW = {"Omen of Light": "光明之兆", "Omen of Abyssal Echoes": "深淵迴響之兆", "Omen of Sinistral Necromancy": "左旋死靈術之兆",
           "Omen of Dextral Necromancy": "右旋死靈術之兆", "Omen of Putrefaction": "腐敗之兆",
           "Omen of the Blackblooded": "黑血者之兆", "Omen of the Liege": "諸侯之兆", "Omen of the Sovereign": "領主之兆"}


def tablet_slots(mods):
    """換界石詞綴數 → 可放幾塊碑牌（poe2wiki Precursor tablet）。"""
    return 0 if mods < 1 else 1 if mods <= 2 else 2 if mods <= 5 else 3


def hit_chance(pool, want, echo=False):
    """靈魂之井一次給 3 個不重複選項；候選 pool 個、想要其中 want 個、假設等權重。echo＝用深淵迴響之兆重骰一次。"""
    if pool < 3 or want < 1:
        return 0.0
    want = min(want, pool)
    miss = 1.0
    for i in range(3):
        miss *= (pool - want - i) / (pool - i) if pool - want - i > 0 else 0
    p = 1 - miss
    return 1 - (1 - p) ** 2 if echo else p


def tool_data(ctx):
    from site_builder import price
    xd = ctx.get("ex_per_div") or 0
    by = {r["en"]: r for r in ctx.get("rows") or [] if r.get("div")}
    txt = lambda v: html.unescape(price(v, xd).replace("<small>", "").replace("</small>", ""))
    need = {f"{t} {b}" for t, _a, _c, _d in TIERS for b, _e, _f, _g in BONES} | {x[0] for x in LOOT} | set(OMEN_TW)
    prices = {en: {"tw": by[en]["tw"], "d": by[en]["div"], "t": txt(by[en]["div"]), "c": by[en].get("chg7"),
                   "f": by[en].get("flag") or ""} for en in sorted(need) if en in by}
    return {
        "xd": xd, "p": prices, "omenTw": OMEN_TW, "ico": ICO, "any": OMENS_ANY,
        "tree": [{"n": n, "en": en, "i": i, "t": t, "g": g, "goals": goals, "opt": opt} for n, en, i, t, g, goals, opt in TREE],
        "tip": TIPS, "small": SMALL, "goals": [{"k": k, "n": n, "i": i} for k, n, i in GOALS],
        "fac": [{"n": n, "chest": c, "bone": b, "omen": o, "mod": m} for n, c, b, o, m in FACTIONS],
        "mods": {"tab": TABLET, "ws": MODS["ws"]}, "on": {"tab": TABLET_ON, "ws": WS_ON},
        "mm": [{"n": n, "en": en, "from": f, "k": k, "d": d, "do": do, "loot": loot} for n, en, f, k, d, do, loot in MMODS],
        "bones": [{"en": b, "n": n, "use": u, "i": i} for b, n, u, i in BONES],
        "tiers": [{"en": t, "n": n, "i": i, "lim": lim} for t, n, i, lim in TIERS],
        "loot": [{"en": en, "i": i, "src": s, "do": d} for en, i, s, d in LOOT],
    }


def _i(name, cls="ex-i"):
    return f"<img class='{cls}' src='{I}{name}.webp' alt='' loading='lazy'>"


# 名詞說明：poe2wiki（Abyss、Desecrated modifier、The Well of Souls、Omen、Precursor tablet）與 PoE2DB 的天賦原文
TIPS = {
    "裂縫": "地上的裂口，旁邊會有一群怪；殺掉附近的怪，裂縫就合起來並冒出深淵怪。",
    "坑洞": "相連的裂縫全關後打開的大洞，湧出更多更強的深淵怪；殺光才會關閉。",
    "深淵寶庫": "坑洞關閉後出現的寶箱，開出骨頭。",
    "骨頭": "通貨。用在裝備上會加一條還沒揭露的褻瀆詞綴。",
    "古老": "骨頭三個等級裡最高的一級。",
    "褻瀆": "用骨頭替裝備加一條隱藏詞綴，再到靈魂之井三選一揭露。",
    "褻瀆詞綴": "骨頭加在裝備上的詞綴；到靈魂之井揭露時三選一。",
    "靈魂之井": "第二章的區域，輿圖上也有。在這裡揭露褻瀆詞綴，三選一。",
    "預兆": "通貨。右鍵啟動後放背包，條件符合時自動消耗，保證某個做裝結果。",
    "無盡深淵": "區域內最後一個深淵有機率開出的入口，進去打到終點的大寶庫。",
    "巫妖詞綴": "名字帶柯戈、阿姆那姆、烏拉曼的稀有怪詞綴，殺掉有機率多掉預兆。",
    "深淵詞綴": "深淵怪吸收附近被殺怪物的詞綴後，轉成的深淵版本。",
    "碑牌": "開圖時和換界石一起放進地圖裝置，替這張圖加玩法；有使用次數。",
    "換界石": "開地圖用的鑰匙。詞綴越多，能一起放的碑牌越多。",
    "力量平衡": "深淵的輿圖天賦，讓你指定一般地圖裡遇到哪個深淵勢力。",
    "勢力": "深淵怪分柯戈、阿姆那姆、烏拉曼三派。",
    "輿圖天賦": "輿圖上的天賦樹。深淵的點數要打靈魂之井附近的地圖才拿得到。",
}


def _t(name, text=None):
    return term(text or name, TIPS[name])


def _see(text):
    return f"<p class='see'><b>你會看到</b><span>{text}</span></p>"


TOOL = f"""<div class='ab-steps' role='tablist'>
<button data-s='3'>{_i('m-crack')}地上裂開</button><button data-s='4'>{_i('m-well')}掉進深處</button>
<button data-s='5'>{_i('jaw-a')}撿到骨頭</button><button data-s='2'>{_i('tablet')}開圖前</button>
<button data-s='1'>{_i('t-AbyssNotable1')}點天賦</button></div>

<section class='ab-pane' data-p='3'>
{_see(f"打圖時地上出現幾道裂縫，旁邊站著一群怪。小地圖上是 {_i('m-crack')} 這個圖示。")}
<ol class='ab-flow ab-seq'>
<li>{_i('m-crack','ex-i lg')}<b>{_t('裂縫')}</b><small>殺光裂縫上被弱化的怪，裂縫才會合起來。稀有、魔法怪別跳過：牠們的稀有度和詞綴會被深淵怪偷走。</small></li>
<li>{_i('m-pit','ex-i lg')}<b>{_t('坑洞')}</b><small>通往坑洞的裂縫全關才會啟動，湧出一大波深淵怪，殺光才關閉。</small></li>
<li>{_i('m-chest','ex-i lg')}<b>{_t('深淵寶庫')}</b><small>每個關閉的坑洞有機率出現，開{_t('骨頭')}。</small></li>
<li>{_i('m-abyss','ex-i lg')}<b>最後一個深淵</b><small>只有區域內最後一個深淵有機率改開{_t('無盡深淵')}的入口。</small></li></ol>
<p class='note'>地圖頭目、盜賊流亡者、精髓怪要在深淵旁自然生成才有深淵加成，拉過去沒用。</p>
<h3 class='ab-h3'>稀有怪頭上的詞綴</h3><p class='note'>點你在怪物名字下面看到的那一條。</p>
<div id='abMm' class='cx-chips'></div><div id='abMmOut' aria-live='polite'></div></section>

<section class='ab-pane' data-p='4'>
{_see("關掉地圖裡最後一個深淵後，原地多了一個通往無盡深淵的入口（不一定會有）。")}
<div id='abDepth'></div></section>

<section class='ab-pane' data-p='5'>
{_see(f"背包裡多了{_t('骨頭')}或{_t('預兆')}，想知道哪個值錢、要留還是賣。")}
<div id='abBones'></div><div id='abLoot'></div>
<h3 class='ab-h3'>{_i('m-well')}{_t('靈魂之井')}：幾根骨頭才中</h3><div id='abHit' class='ab-box'></div></section>

<section class='ab-pane' data-p='2'>
{_see(f"要把{_t('換界石')}放進地圖裝置、旁邊還有空的{_t('碑牌')}格子的時候。")}
<div class='ab-row'><span>{_i('tablet')}換界石有幾條詞綴</span><div class='cx-num' id='abWsN'></div><b id='abSlots' class='ab-verdict'></b></div>
<div class='two' id='abMods'></div>
<div class='ab-flow'><div>{_i('tablet-u','ex-i lg')}<b>始料未及的後果</b><small>傳奇碑牌：額外 14–18 道深淵、區域被深淵佔據，只能用 1 次</small></div></div></section>

<section class='ab-pane' data-p='1'>
{_see(f"打開{_t('輿圖天賦')}、深淵那一區有點數可以點的時候。")}
<div class='ab-row'><span class='muted'>想刷</span><div id='abGoal' class='ex-seg'></div><b id='abPts' class='ab-pts'></b></div>
<div id='abFac'></div><div id='abTree' class='ab-tree'></div>
<p class='note'>北側、南側的天賦要先封閉輿圖上對應的深淵裂傷。全部 35 點：17 個小點＋18 個大點。</p></section>
<div id='cxToast' role='status'></div>"""


def quick_cells(ctx):
    """30 秒看懂的四格；最後一格帶今天最貴的深淵掉落（創世之樹的變異鎖骨不是深淵掉的，不算）。"""
    p = tool_data(ctx)["p"]
    ico = {f"{t} {b}": f"{g}-{c}" for t, _a, c, _d in TIERS for b, _e, _f, g in BONES}
    ico.update({x[0]: x[1] for x in LOOT if x[1]})
    ico.update(ICO)
    top = max((en for en in p if en != "Altered Collarbone"), key=lambda en: p[en]["d"], default=None)
    if top:
        last = (f"abyss/{ico.get(top, 'jaw-a')}", "值錢的是哪個", f"今天最貴：{E(p[top]['tw'])}，{E(p[top]['t'])}。")
    else:
        last = ("abyss/jaw-a", "值錢的是哪個", "今天沒有價格資料，到「撿到骨頭」看排序。")
    return [
        ("abyss/m-crack", "地圖裡看到什麼", f"地上有幾道{_t('裂縫')}，旁邊站著一群怪。"),
        ("abyss/m-pit", "你要做什麼", f"殺光裂縫旁的怪，再清掉{_t('坑洞')}湧出的那一波。"),
        ("abyss/m-chest", "會拿到什麼", f"{_t('深淵寶庫')}開出{_t('骨頭')}，稀有怪有機率掉{_t('預兆')}。"),
        last,
    ]


def abyss_body(ctx):
    data = json.dumps(tool_data(ctx), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>來源與哪些不確定</summary><ul class='tips'>"
             "<li>天賦、碑牌詞綴、骨頭與預兆的文字：PoE2DB 正體中文站（遊戲檔案）。天賦樹的連線順序查不到，所以只列節點，不算路徑。</li>"
             "<li>「想刷什麼點什麼」是照天賦原文分類，不是實測收益。沒有公開掉率，不估每小時收益。</li>"
             "<li>勢力與巫妖詞綴的對應（柯戈→臨終恐息等）是照名稱推的，未確認。寶箱裡骨頭的種類來自 poe2wiki（武器箱出顎骨、護甲箱出肋骨）。</li>"
             "<li>怪物詞綴的效果與處理方式來自 poe2wiki 的英文描述；中英對照是照字義比對的。「竊命光環」查不到效果；「噬魂者」用的是 GGG 關鍵字說明。</li>"
             "<li>坑洞之主的怪物效用上限：PoE2DB 寫 1000%，poe2wiki 寫 100%，未確認。</li>"
             "<li>深淵頭目出現的區域等級：天賦原文寫 78 以上，poe2wiki 另一處寫 79 以上，未確認。</li>"
             "<li>無盡深淵出現的基礎機率、寶庫出現機率、頭目與骷髏馬克的容器的掉落率都沒有公開。</li>"
             "<li>保存良好的脊椎（褻瀆換界石）自 0.4.0 起不再掉落，所以沒有列。始料未及的後果的掉落來源查不到。</li>"
             "<li>靈魂之井計算假設每個候選詞綴機率相同；PoE2DB 註明遊戲檔案查不到比重，實際會有偏差。</li>"
             "<li>名詞說明（虛線底的字）：poe2wiki 的 Abyss、Desecrated modifier、The Well of Souls、Omen、Precursor tablet 條目。</li>"
             "<li>可放幾塊碑牌：poe2wiki（1–2 條 1 塊、3–5 條 2 塊、6 條以上 3 塊）。</li>"
             "<li>搜尋字串照 PoE2DB 的詞綴原文寫並測過，但還沒在遊戲裡貼過。換界石那一組沿用探險頁。</li>"
             "<li>maxroll、mobalytics、odealo 的攻略擋自動讀取，沒有對照到；Gamerch、devilcatpoe 沒有查。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li></ul>"
             + _src(("PoE2DB 深淵", "https://poe2db.tw/tw/Abyss"), ("PoE2DB 深淵碑牌", "https://poe2db.tw/tw/Abyss_Tablet"),
                    ("PoE2DB 無盡深淵", "https://poe2db.tw/tw/Abyssal_Depths"), ("poe2wiki Abyss", "https://www.poe2wiki.net/wiki/Abyss"),
                    ("poe2wiki Preserved bone", "https://www.poe2wiki.net/wiki/Preserved_bone"),
                    ("poe2wiki Precursor tablet", "https://www.poe2wiki.net/wiki/Precursor_tablet"),
                    ("poe2wiki Desecrated modifier", "https://www.poe2wiki.net/wiki/Desecrated_modifier"),
                    ("poe2wiki The Well of Souls", "https://www.poe2wiki.net/wiki/The_Well_of_Souls"),
                    ("poe2wiki Omen", "https://www.poe2wiki.net/wiki/Omen"),
                    ("官方 1.0.0 更新", "https://pathofexile2.com/community/post/683"),
                    ("官方 1.0.0c 更新", "https://pathofexile2.com/community/post/12865"))
             + f"<p class='note src'>檢查到版本 {CHECKED}。</p></details>")
    return (_crumb("深淵") + "<link rel='stylesheet' href='atlas-abyss.css'><h1 class='ex-h'>深淵</h1>"
            + quick30("abyss", quick_cells(ctx)) + TOOL + notes
            + f"<script>const AB={data};</script><script src='atlas-abyss.js'></script>")


GUIDE = ("Abyss", "atlas-abyss.html", "深淵", abyss_body, "地上裂開怎麼打、怪物詞綴、無盡深淵、骨頭今天哪根值錢、碑牌搜尋字串、天賦")
