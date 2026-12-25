"""輿圖玩法：裂痕（atlas-breach.html）。畫面與互動在 web/atlas-breach.js、web/atlas-breach.css，圖示在 web/icons/breach/。

資料來源（每個數值都查得到）：
- 天賦樹節點、連線、座標：poe2db.tw/data/atlas-skill-tree/1.0/data_tw.json
- 碑牌詞綴、艾里絲技能、胎贈、催化劑、創生之樹節點：poe2db.tw/tw/Breach、/tw/Tablet、/tw/The_Genesis_Tree
- 1.0 改動：官方 patch notes（post/683、post/12865、post/24252）
- 流程：poe2wiki Breach（0.5 起的機制）、conquestcapped 1.0 指南
沒有公開掉率，所以不估每小時收益；催化劑期望值假設各種機率相同，頁面上有標明。
"""
import html
import json

from atlas_pages import BASE_AVOID, MODS, _crumb, _src, quick30, term

CHECKED = "1.0.1（2026-12-25）"

# 天賦樹：(id, 名稱, x, y, 連到哪些 id, 圖示, 效果, 多選一的選項, 前置條件)
START = 5477
TREE = [
    (36793, "精髓移轉", 0, 891, [], "n2", ["相鄰裂痕或位於有巢穴的區域中的精髓有20%機率會賦予一個裂痕精髓"], [], ""),
    (24877, "巢裔之血數量", 81, 459, [57514], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (28372, "胎贈數量", 109, 1065, [36793], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (53394, "風險時刻", 114, 693, [24877], "n1", ["地圖每有一條固定詞綴，胎贈掉落即有5%機率高一等級", "不穩定裂痕在穩定後會生成2名額外稀有怪物"], [], ""),
    (57514, "鎖鏈塑形", 181, 227, [], "n-chains", ["選擇裂痕怪物加成"],
     ["增加30%稀有裂痕怪物的效用", "減少20%裂痕怪物群大小 / 增加20%裂痕怪物效用", "增加15%裂痕怪物群大小"], ""),
    (28090, "胎贈數量", 266, 910, [53394], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (4871, "育種計畫", 318, 1129, [28090, 28372], "n-hands", ["增加100%找到所選胎贈的機率"], ["奢華之胎贈", "華麗之胎贈", "捆扎之胎贈", "圖章之胎贈"], ""),
    (52664, "巢裔之血數量", 343, 395, [63846], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (18365, "巢裔之血數量", 365, 1437, [4871], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (63809, "現實之殤", 396, 655, [52664], "n5", ["不穩定裂痕在計時器被填滿後會再過10秒才崩塌"], [], ""),
    (63846, "撕開裂口", 463, 121, [], "n4", ["揭露裂痕據點會為被揭露的地圖新增詞綴"],
     ["消耗一個額外裂痕石以為所有揭露的地圖添加詞綴", "為揭露的一張地圖添加一條詞綴"], "需要擊敗裂痕巔峰頭目"),
    (24392, "胎贈數量", 464, 879, [4871, 63809], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (7110, "反應性巢種", 625, 402, [], "n4", ["完成裂痕時有10%機率為周遭地圖添加一座巢穴"], [], "需要揭露裂痕據點"),
    (17695, "巢裔之血數量", 693, 644, [7110], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (29987, "胎贈數量", 698, 1261, [63540], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (2691, "胎贈數量", 733, 231, [24620], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (5477, "起點", 765, 1572, [1686, 18365, 25547, 29987], "breach", [], [], ""),
    (24620, "唯一使命", 803, 0, [], "n3", ["專精於艾里絲在裂痕巢穴中所創造的技能"], ["增加100%創造的技能傷害", "增加50%創造的技能數量"], "需要擊敗裂痕巔峰頭目"),
    (63540, "腫脹巢穴", 810, 975, [4050, 17695], "n8", ["裂痕巢穴擁有額外1波巢裔怪物"], [], "需要揭露裂痕據點"),
    (4050, "巢裔之血數量", 824, 726, [24869], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (24869, "激惹巢群", 894, 419, [2691], "n-wheel", ["艾里絲獲得能召喚額外裂痕怪物的技能", "增加25%艾里絲於裂痕巢穴所創造的技能數量"], [], "需要揭露裂痕據點"),
    (56019, "巢裔之血數量", 1034, 672, [16962], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (48183, "瘋狂入侵", 1082, 952, [13553, 56019], "n6", ["增加100%不穩定裂痕包含烈許的統領．弗倫的機率"], [], ""),
    (1686, "胎贈數量", 1113, 1239, [48183], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (25547, "巢裔之血數量", 1127, 1502, [21252], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (16962, "枷鎖研習", 1146, 425, [], "n-rare", ["增加50%烈許的統領．弗倫掉落族裔輔助的機率"], [], ""),
    (52868, "血肉之花", 1292, 124, [], "n2", ["擊殺弗倫將允許你將他的頭顱送回創生之樹以解鎖攫掌蘭花"], [], "需要擊敗弗倫"),
    (12042, "胎贈數量", 1314, 1118, [53248], "n-small", ["增加5%找到的胎贈數量"], [], ""),
    (13553, "巢裔之血數量", 1363, 486, [52868], "n-blood", ["增加5%找到的巢裔之血數量"], [], ""),
    (53248, "精緻設計", 1413, 880, [], "n6", ["創生之樹的項鍊母胎擁有5點額外天賦點"], [], ""),
    (21252, "多樣控制", 1428, 1327, [12042, 12119], "n-hands", ["創生之樹的每個母胎擁有2個額外天賦點"], [], ""),
    (29245, "增長財富", 1659, 654, [], "n7", ["創生之樹的通貨母胎擁有5點額外天賦點"], [], ""),
    (12119, "胎贈數量", 1670, 962, [29245], "n-small", ["增加5%找到的胎贈數量"], [], ""),
]
# 目標：(名稱, 圖示, 依序想拿的節點, {節點: 預設選項}, 碑牌預設勾選)
GOALS = [
    ("胎贈與巢裔之血", "fruit2", [4871, 53394, 21252, 29245, 57514, 63809, 36793, 48183, 53248],
     {4871: 0, 57514: 0}, ["巢裔之血數量", "胎贈數量", "胎贈高一等級"]),
    ("弗倫", "boss", [48183, 16962, 52868, 4871, 53394, 57514, 63809], {4871: 0, 57514: 0}, ["弗倫機率", "穩定後額外稀有怪"]),
    ("巢穴", "n8", [63540, 24869, 7110, 24620, 4871, 21252, 29245], {4871: 0, 24620: 1}, ["巢裔之血數量", "胎贈數量"]),
]
MAX_POINTS = 32

# 裂痕碑牌詞綴：(名稱, 搜尋字, 預設門檻或 None, 數字最多幾位, 是否避開, 數值範圍)；原文見 poe2db.tw/tw/Tablet
TABLET = [
    ("巢裔之血數量", "{n}%.*裔之", 40, 2, False, "30–60%"),
    ("胎贈數量", "{n}%.*贈數", 40, 2, False, "30–60%"),
    ("胎贈高一等級", "{n}%.*高一", 20, 2, False, "10–30%"),
    ("弗倫機率", "{n}%.*弗倫", 35, 2, False, "20–50%"),
    ("穩定後額外稀有怪", "穩定後生成", None, 0, False, "1–2 名"),
    ("稀有裂痕怪物效用", "{n}%.*稀有裂痕怪", 10, 2, False, "5–20%"),
    ("裂痕怪物群大小", "{n}%.*裂痕的怪物群", 10, 2, False, "5–15%"),
    ("怪物效用（前綴）", "{n}%怪物的效", 12, 2, False, "10–15%"),
    ("稀有怪物數量（前綴）", "{n}%地圖含有的稀", 30, 2, False, "25–35%"),
    ("物品稀有度（前綴）", "{n}%地圖內找到的物品稀", 10, 2, False, "8–12%"),
]
# 測試用：遊戲內的詞綴原文（poe2db 正體中文，去掉連結造成的空格），{} 是數值
TABLET_TEXT = {
    "巢裔之血數量": "增加{}%地圖內找到的巢裔之血數量", "胎贈數量": "增加{}%地圖內找到的胎贈數量",
    "胎贈高一等級": "地圖內有{}%機率掉落高一等級的胎贈", "弗倫機率": "增加{}%地圖內的不穩定裂痕含有烈許的統領．弗倫的機率",
    "穩定後額外稀有怪": "地圖內的不穩定裂痕會在穩定後生成{}名額外稀有怪物", "稀有裂痕怪物效用": "增加{}%地圖內稀有裂痕怪物的效用",
    "裂痕怪物群大小": "增加{}%地圖內裂痕的怪物群大小", "怪物效用（前綴）": "增加{}%怪物的效用",
    "稀有怪物數量（前綴）": "增加{}%地圖含有的稀有怪物數量", "物品稀有度（前綴）": "增加{}%地圖內找到的物品稀有度",
}
TABLET_OTHER = ["增加{}%地圖含有的魔法怪物", "增加{}%地圖內的怪物群大小", "地圖增加{}%怪物稀有度", "增加{}%地圖內所獲取的金幣數量",
                "增加{}%地圖內所獲取的經驗量", "增加{}%地圖頭目掉落的換界石數量", "增加{}%地圖內的深淵生成的怪物數量",
                "地圖內的不穩定裂痕會在計時器填滿後再過額外{}秒才崩塌", "在地圖內加入一個裂痕"]

# 圖內流程：(圖示, 標題, 補充, 標籤)；標籤 new=1.0 改動、q=未確認
FLOW = {
    "unstable": [
        ("hand", "先清掉周圍的怪，再踩紫色的手", "圈碰到牆的部分不生怪，挑開闊處的裂痕先開", ""),
        ("breach", "沿著圈邊繞，一路殺", "擊殺延長時間，稀有怪加更多；亮條先滿就提前崩塌，獎勵少很多", ""),
        ("n1", "淡條殺滿＝穩定，回中心", "中心一次 5 隻稀有怪，殺光才算完成", ""),
        ("boss", "弗倫出現就打完再走", "稀有怪殺光後有機率出現；打死裂痕才關", ""),
        ("fruit2", "撿腳下的胎贈、裂痕斷片", "巢裔之血自動進創生之樹", ""),
        ("n8", "同張圖有巢穴也一起打", "1.0.0c 起不穩定裂痕和巢穴可以同圖", "new"),
    ],
    "hive": [
        ("s-WallDestruction", "先走遍巢穴，把牆燒光", "每燒一道牆，中心那場的怪就更多；按下中心後就不能再燒", ""),
        ("n-wheel", "按中心叫出艾里絲", "之後一波一波守到她摧毀核心", ""),
        ("s-Heal", "紫色火焰照下面的順序點", "火焰在艾里絲旁邊生成，要自己走過去啟動", ""),
        ("s-Shield", "艾里絲血條歸零＝失敗", "失敗巢穴留著，沒有獎勵", ""),
        ("fruit2", "打完拿巢裔之血與胎贈", "", ""),
    ],
}
# 艾里絲的火焰：(名稱, 圖示, 類別, 一句話)；類別 safe 保命、dmg 清怪、loot 加獎勵、hard 只變難
SKILLS = [
    ("治癒艾里絲", "s-Heal", "safe", ""), ("為艾里絲施加護盾", "s-Shield", "safe", ""),
    ("冰凍並阻礙巢裔", "s-ChaosIcePulse", "safe", ""), ("幻夢者之焰火牆", "s-FlameWall", "safe", ""),
    ("轟擊巢裔", "s-MeteorRain", "dmg", ""), ("獲得強化之焰", "s-EnhancedAura", "dmg", ""),
    ("破壞周遭的巢裔之牆", "s-WallDestruction", "loot", "牆越少怪越多；第 4 波起消失"),
    ("犧牲一半生命換稀有度", "s-SacrificeAilithIncreaseRarity", "loot", "物品稀有度 +100%；艾里絲少一半血"),
    ("犧牲一半生命換傷害", "s-SacrificeAilithLifeDamageImmune", "dmg", "艾里絲少一半血"),
    ("升級怪物稀有度的領域", "s-DreamersSight", "loot", ""), ("為稀有怪加詞綴的領域", "s-RareMod", "loot", ""),
    ("每波多一群含稀有怪的怪", "s-Nemesis", "loot", ""), ("每波多 2 群魔法怪", "s-ExtraSpawner", "loot", ""),
    ("生成魔法怪物", "s-ExtraSpawner", "loot", ""), ("生成昔日之托沃與艾許", "s-Clone", "loot", "兩隻頭目"),
    ("增加怪物效用", "s-EnrageMonster", "hard", "烈許的熱忱"),
]
# 胎贈：(名稱, 圖示, 長成什麼, 放哪個母胎)
FRUITS = [("奢華之胎贈", "fruit2", "通貨", "通貨母胎"), ("圖章之胎贈", "fruit3", "戒指", "戒指母胎"), ("華麗之胎贈", "fruit5", "項鍊", "項鍊母胎"),
          ("捆扎之胎贈", "fruit1", "腰帶", "腰帶母胎"), ("啟示之胎贈", "fruit4", "裂痕石", "裂痕石母胎")]
# 通貨母胎的三個排除節點：(節點, [(催化劑英文名, 圖示)])，每個節點只能擇一排除
CAT_GROUPS = [
    ("無知於力量", [("Reaver Catalyst", "attack"), ("Sibilant Catalyst", "caster"), ("Skittering Catalyst", "speed"), ("Necrotic Catalyst", "necrotic")]),
    ("摒棄肉身", [("Flesh Catalyst", "life"), ("Neural Catalyst", "mana"), ("Adaptive Catalyst", "attribute"), ("Carapace Catalyst", "defences")]),
    ("拒絕歸一", [("Xoph's Catalyst", "fire"), ("Tul's Catalyst", "cold"), ("Esh's Catalyst", "lightning"),
              ("Uul-Netol's Catalyst", "physical"), ("Chayula's Catalyst", "chaos")]),
]
CAT_TW = {"Reaver Catalyst": "掠奪催化劑", "Sibilant Catalyst": "嘶鳴催化劑", "Skittering Catalyst": "飛掠催化劑", "Necrotic Catalyst": "死靈催化劑",
          "Flesh Catalyst": "血肉催化劑", "Neural Catalyst": "神經催化劑", "Adaptive Catalyst": "適性催化劑", "Carapace Catalyst": "甲殼催化劑",
          "Xoph's Catalyst": "索伏的催化劑", "Tul's Catalyst": "托沃的催化劑", "Esh's Catalyst": "艾許的催化劑",
          "Uul-Netol's Catalyst": "烏爾尼多的催化劑", "Chayula's Catalyst": "夏烏拉的催化劑"}
# 其他要查價的東西：代號 → 英文名
PRICED = {"splinter": "Breach Splinter", "stone": "Breachstone", "sac": "Breachlord Sac", "key": "Xesht's Reliquary Key",
          "essence": "Essence of the Breach", "rift": "Breachlord's Rift", "amalgam": "Breachlord's Amalgam",
          "aftermath": "Vruun's Aftermath", "inevit": "Vruun's Inevitability"}
SPLINTERS = 300          # 組合 300 個裂片來創造一個啟示胎贈（poe2db Breach_Splinter）
QUALITY_CAP = 50         # 1.0：物品品質硬上限 50%（先前 40%）
BASES = [("一般戒指、項鍊", 20, "ring"), ("裂痕戒指", 40, "ring"), ("精製裂痕戒指", 45, "ring")]   # 可達品質＝20＋基底的最大品質
ESSENCE_Q = 20           # 1.0：裂痕精髓改為 +20% 最大品質（破裂詞綴）

SOURCES = [("PoE2DB 裂痕", "https://poe2db.tw/tw/Breach"), ("PoE2DB 碑牌", "https://poe2db.tw/tw/Tablet"),
           ("PoE2DB 創生之樹", "https://poe2db.tw/tw/The_Genesis_Tree"), ("PoE2DB 輿圖天賦樹", "https://poe2db.tw/tw/atlas-skill-tree/"),
           ("官方 1.0.0", "https://pathofexile2.com/community/post/683"), ("官方 1.0.0c", "https://pathofexile2.com/community/post/12865"),
           ("官方 1.0.1", "https://pathofexile2.com/community/post/24252"), ("PoE2 Wiki", "https://www.poe2wiki.net/wiki/Breach"),
           ("ConquestCapped 1.0 農法", "https://conquestcapped.com/guides/path-of-exile-2/breach-farming/"),
           ("ConquestCapped 創生之樹", "https://conquestcapped.com/guides/path-of-exile-2/genesis-tree/")]

# 專有名詞的一句說明（來源：PoE2DB 物品與機制頁、官方 patch notes、PoE2 Wiki）；畫面上第一次出現時可以點開看
TERMS = {
    "巢裔之血": "在創生之樹讓胎贈長成物品要花的資源。打裂痕就會自動累積，不用撿，上限 100,000。",
    "啟示之胎贈": "集滿 300 個裂痕斷片換到的胎贈，在創生之樹長成裂痕石。",
    "胎贈": "裂痕掉的物品。拿到創生之樹上，會長成通貨、戒指、項鍊、腰帶或裂痕石。",
    "創生之樹": "看守者的修道院裡的製作系統：消耗胎贈和巢裔之血，做出通貨、戒指、項鍊、腰帶。",
    "母胎": "創生之樹上的五條產線（通貨、戒指、項鍊、腰帶、裂痕石），各有自己的天賦點。",
    "催化劑": "給戒指、項鍊加品質的通貨，每種強化一類詞綴。現在只能從創生之樹拿到。",
    "裂痕斷片": "裂痕掉的碎片，集滿 300 個會變成啟示之胎贈。",
    "裂痕石": "用來在輿圖上揭露裂痕據點的物品。",
    "裂痕據點": "用裂痕石在輿圖上揭露的一片地圖，裡面每張圖都有巢穴。",
    "裂痕領主囊腫": "打萬眾歸一．烈許的門票，拿去看守者的修道院找幻夢者。",
    "艾里絲": "巢穴裡陪你打的 NPC。她的血條歸零，這場巢穴就失敗。",
    "弗倫": "烈許的統領．弗倫：裂痕穩定、稀有怪殺光後有機率出現的頭目。",
    "巢裔": "從裂痕裡出來的怪物。",
    "穩定": "在裂痕崩塌前把淡色條殺滿，裂痕就穩定下來，中心會出稀有怪。",
    "碑牌": "開圖時放進去的物品，裂痕碑牌每張讓地圖多 1 個不穩定裂痕。",
}


def _see(text):
    return f"<p class='see'><b>你會看到</b><span>{text}</span></p>"


# 分頁照實際遊玩順序排：先圖內，再回家處理掉落，最後才是開圖準備與天賦
TABS = [("rift", "踩到裂痕", "hand"), ("hive", "進到巢穴", "n8"), ("gen", "回創生之樹", "tree"),
        ("qual", "做戒指打王", "ring"), ("open", "開圖之前", "tablet"), ("tree", "點天賦", "book")]

TOOL = ("<link rel='stylesheet' href='atlas-breach.css'><div class='br-steps' role='tablist'>"
        + "".join(f"<button data-s='{k}'><img class='br-i' src='icons/breach/{i}.webp' alt=''><span>{n}</span></button>" for k, n, i in TABS)
        + "</div><section class='br-pane' data-p='rift'>"
        + _see("地圖地上有一隻紫色的手。踩上去，一個圈會往外擴張，怪只從圈裡冒出來。")
        + "<ol id='brFlowU' class='br-flow'></ol></section><section class='br-pane' data-p='hive'>"
        + _see("地圖裡有一座巢穴：巢裔之牆擋路，走近就會燒掉；中心有個按鈕。")
        + "<ol id='brFlowH' class='br-flow'></ol><div id='brHive'></div></section><section class='br-pane' data-p='gen'>"
        + _see("打完圖回看守者的修道院，身上有胎贈、裂痕斷片，要放上創生之樹。")
        + "<div id='brGen'></div></section><section class='br-pane' data-p='qual'>"
        + _see("手上有催化劑想點在戒指、項鍊上；或撿到裂痕領主囊腫，不知道要賣還是打。")
        + "<div id='brQual'></div><div id='brBoss'></div></section><section class='br-pane' data-p='open'>"
        + _see("在輿圖上要開下一張圖，倉庫裡一堆換界石和裂痕碑牌不知道放哪張。")
        + "<div id='brRisk'></div><div class='two' id='brMods'></div><ul class='tips' id='brOpenTips'></ul></section>"
        "<section class='br-pane' data-p='tree'>"
        + _see("用了超凡知識之書拿到裂痕天賦點，打開輿圖天賦樹的裂痕分支。")
        + """<div class='br-row'><span class='muted'>目標</span><div id='brGoal' class='ex-seg'></div></div>
<div class='br-row'><span class='muted'>我有幾點</span><span class='cx-num' id='brBudget'></span><span id='brPts' class='br-pts'></span>
<button class='cx-link' id='brClear'>清空</button></div>
<div class='br-grid'><div class='br-tree' id='brTree'></div><div><div id='brSum' class='br-kv'></div><ul id='brPicks' class='br-picks'></ul></div></div>
</section><div id='cxToast' role='status'></div>""")


def _prices(ctx):
    """把需要的價格整理成 {英文名: {tw, div, txt, chg}}；沒有資料就是空的。"""
    from site_builder import price
    xd = ctx["ex_per_div"]
    txt = lambda v: html.unescape(price(v, xd).replace("<small>", "").replace("</small>", ""))
    want = {en for _g, items in CAT_GROUPS for en, _i in items} | set(PRICED.values())
    want |= {"Refined " + en for _g, items in CAT_GROUPS for en, _i in items}
    return {r["en"]: {"tw": r["tw"], "div": r["div"], "txt": txt(r["div"]), "chg": r.get("chg7")}
            for r in ctx["rows"] if r["en"] in want and r.get("div")}


def tool_data(ctx):
    px = _prices(ctx)
    return {
        "tree": [{"id": i, "n": n, "x": x, "y": y, "c": c, "i": ic, "s": s, "v": v, "req": req} for i, n, x, y, c, ic, s, v, req in TREE],
        "start": START, "max": MAX_POINTS,
        "goals": [{"n": n, "i": i, "o": o, "v": {str(k): x for k, x in v.items()}, "tb": tb} for n, i, o, v, tb in GOALS],
        "mods": {"ws": MODS["ws"], "tab": TABLET}, "ws": ["階級"] + BASE_AVOID,
        "flow": FLOW, "skills": SKILLS, "fruits": FRUITS,
        "cats": [{"node": node, "items": [{"en": en, "i": ic, "tw": CAT_TW[en], **px.get(en, {}), "ref": px.get("Refined " + en)} for en, ic in items]}
                 for node, items in CAT_GROUPS],
        "px": {k: px.get(en) for k, en in PRICED.items()},
        "terms": TERMS, "splinters": SPLINTERS, "cap": QUALITY_CAP, "bases": BASES, "essQ": ESSENCE_Q, "xd": ctx["ex_per_div"],
    }


def _quick(ctx):
    """30 秒看懂的四格；最後一格帶今天最貴的裂痕掉落。"""
    t = lambda k: term(k, TERMS[k])
    px = sorted(_prices(ctx).values(), key=lambda p: -p["div"])
    top = (f"今天最貴：{html.escape(px[0]['tw'])}（{html.escape(px[0]['txt'])}）。" if px
           else f"{t('創生之樹')}長出的{t('催化劑')}，和頭目門票裂痕領主囊腫。")
    return quick30("breach", [
        ("breach/hand", "地圖裡看到什麼", "地上一隻紫色的手；有些圖裡是一座巢穴。"),
        ("breach/breach", "你要做什麼", "踩上去，在擴張的圈裡殺怪，把淡色條殺滿。"),
        ("breach/fruit2", "會拿到什麼", f"{t('巢裔之血')}、{t('胎贈')}、{t('裂痕斷片')}，帶回{'創生之樹' if not px else t('創生之樹')}換東西。"),
        ("breach/c-attack", "值錢的是哪個", top),
    ])


def breach_body(ctx):
    data = json.dumps(tool_data(ctx), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>來源、怎麼算的、哪些不確定</summary><ul class='tips br-src'>"
             "<li>天賦樹的節點、連線、位置：PoE2DB 的 1.0 輿圖天賦樹資料。預設配點順序是建議（參考 ConquestCapped 1.0 指南），不是官方資料。</li>"
             "<li>1.0 對裂痕機制本身幾乎沒改（大改在 0.5）。1.0 的改動：品質上限 50%、裂痕精髓改 +20% 最大品質、巔峰頭目給 3 點（原 6）、1.0.0c 起不穩定裂痕與巢穴可同圖。</li>"
             "<li>催化劑期望值：<b>假設每種催化劑出現機率相同</b>，實際權重沒有公開。沒有公開掉率，所以不估每小時收益。</li>"
             "<li>未確認：每張圖預設幾個裂痕、計時秒數、穩定要殺幾隻；每次生育要多少巢裔之血；每顆催化劑加多少品質；抑制之手在 1.0 是否還在；天賦點上限 32 是由節點數推算。</li>"
             "<li>「6 條詞綴的換界石可放 3 張碑牌」「巢裔之血碑牌優先」出自指南，不是官方文字。</li>"
             "<li>搜尋字串照 PoE2DB 的正體中文詞綴原文寫並測過，還沒在遊戲裡貼過。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li></ul>"
             + _src(*SOURCES) + f"<p class='note src'>檢查到版本 {CHECKED}。</p></details>")
    return (_crumb("裂痕") + "<h1 class='br-h'><img class='br-i lg' src='icons/breach/breach.webp' alt=''>裂痕</h1>" + _quick(ctx) + TOOL + notes
            + f"<script>const BR={data};</script><script src='atlas-breach.js'></script>")


GUIDE = ("Breach", "atlas-breach.html", "裂痕", breach_body, "踩到裂痕怎麼打、巢穴火焰怎麼點、胎贈放哪、排除哪種催化劑、開圖帶什麼、天賦怎麼配")
