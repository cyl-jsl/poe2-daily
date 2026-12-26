"""阿茲里的神廟（瓦爾遺跡／瓦爾命途）玩法頁（atlas-vaal.html）。互動在 web/atlas-vaal.js，樣式在 web/atlas-vaal.css。

資料來源：PoE2DB 正體中文站（遊戲檔案的官方譯文與數值）、poe2wiki.net（機制說明）、poe2brain（官方 patch notes）。
兩邊數值不一樣時用 PoE2DB（遊戲檔案），並在頁面底部列出。沒有公開掉率，不估每小時收益。改版時要人工更新 CHECKED。
"""
import html
import json

from atlas_pages import MODS, _crumb, _src, quick30, term

CHECKED = "1.0.1 Hotfix 5（2026-12-25）"
I = "icons/vaal/"

# ── ① 神廟碑牌詞綴：格式同 atlas_pages.MODS（名稱, 搜尋字, 預設門檻, 位數, 避開, 範圍說明）──
TABLET = [
    ("額外水晶機率", "{n}%機率從", 8, 2, False, "5–10%"),
    ("烽塔旁多 1 群怪", "額外1群", None, 0, False, ""),
    ("機率多 1 群怪", "{n}%機率擁有一群", 45, 2, False, "30–60%"),
    ("烽塔傳奇怪物", "{n}%機率為地", 18, 2, False, "10–25%"),
    ("召喚額外怪物", "{n}%.*召喚額", 40, 2, False, "25–50%"),
    ("烽塔旁怪物群大小", "{n}%.*周遭的怪", 20, 2, False, "10–30%"),
    ("寶箱為稀有", "{n}%.*寶箱為", 45, 2, False, "30–60%"),
]
# 詞綴原文（PoE2DB 正體中文站 Temple_Tablet），給測試對照用
TABLET_TEXT = {
    "額外水晶機率": "有{n}%機率從地圖內的瓦爾烽塔獲得額外一個額外水晶",
    "烽塔旁多 1 群怪": "地圖內的瓦爾烽塔周遭擁有額外1群怪物",
    "機率多 1 群怪": "有{n}%機率擁有一群額外怪物在地圖內的瓦爾烽塔周遭",
    "烽塔傳奇怪物": "有{n}%機率為地圖新增一名瓦爾烽塔傳奇怪物",
    "召喚額外怪物": "增加{n}%地圖內的瓦爾烽塔召喚額外怪物的機率",
    "烽塔旁怪物群大小": "增加{n}%地圖內瓦爾烽塔周遭的怪物群大小",
    "寶箱為稀有": "增加{n}%地圖內瓦爾烽塔的寶箱為稀有的機率",
}
# 碑牌上可能同時出現的通用詞綴（同一頁），測試用來確認不會誤中
TABLET_OTHER = ["增加12%怪物的效用", "增加10%地圖內找到的物品稀有度", "增加6%地圖內的怪物群大小", "增加35%地圖含有的魔法怪物",
                "增加30%地圖含有的稀有怪物數量", "地圖增加18%怪物稀有度", "增加30%地圖內所獲取的金幣數量", "增加15%地圖內所獲取的經驗量",
                "地圖內含有額外的3個稀有箱子", "增加35%地圖內找到的換界石數量", "增加85%地圖內含有神殿的機率", "地圖內含有額外的1個神殿",
                "增加85%地圖內有含有保險箱的機率", "地圖內含有額外的1個保險箱", "增加85%地圖內含有精髓的機率", "地圖內含有額外的1個精髓",
                "增加85%地圖內有含有阿茲莫里魂靈的機率", "地圖內含有1個額外阿茲莫里魂靈", "增加85%地圖內含有盜賊流亡者的機率",
                "地圖內含有1名額外盜賊流亡者", "地圖內含有額外的1個召喚法陣", "增加85%地圖內有含有召喚法陣的機率", "地圖有1個額外變動詞綴",
                "傳奇怪物會擁有1個額外的詞綴", "在地圖內加入瓦爾烽塔", "剩餘10次使用次數"]
TABLET_ON = ["額外水晶機率", "烽塔旁多 1 群怪", "烽塔傳奇怪物"]
WS_ON = ["階級", "額外混沌傷害", "怪物暴擊率", "最大抗性降低"]

# 水晶來源區域等級 → 神廟等級（PoE2DB「Temple Level」表，65 以下相同）
LEVELS = {65: 65, 66: 65, 67: 66, 68: 67, 69: 68, 70: 68, 71: 69, 72: 70, 73: 71, 74: 71, 75: 72, 76: 73, 77: 74, 78: 74,
          79: 75, 80: 76, 81: 77, 82: 77, 83: 78, 84: 79, 85: 80, 86: 80, 87: 80, 88: 80, 89: 80, 90: 81}

# ── ② 輿圖天賦：(中文, 英文, 圖示, [效果原文], 前置 A=先擊敗建築師 Z=先擊敗阿茲里, [目標], [多選一]) ──
TREE = [
    ("訓練和準備", "Training and Preparation", "t-AlvaNotable3", ["阿茲里的神廟擁有 +1 區域等級"], "", ["atziri", "room"], []),
    ("超凡進展", "Transcendent Progress", "t-AlvaNotable3", ["神廟房間現在可以升至階級 4"], "", ["room"], []),
    ("電力中繼器", "Power Relays", "t-AlvaNotable2", ["增加 10% 神廟房間詞綴效果"], "", ["room"], []),
    ("賽匹卡托的機謀", "Xipocado's Machinations", "t-AlvaNotable4", ["神廟中每有一間不同的房間，增加 1% 神廟房間詞綴的效果"], "", ["room"], []),
    ("高效動脈", "Efficient Arteries", "t-AlvaNode", ["4 面都有相鄰房間的房間，增加 15% 該房間的神廟詞綴效果"], "", ["room"], []),
    ("竊取的權威", "Stolen Authority", "t-AlvaNode", ["增加 35% 找到的聖徽"], "", ["room", "vault"], []),
    ("失落的建築師", "The Lost Architect", "t-DisablingMasterAlva", ["神廟中的傳奇怪物可以掉落善堤比聖徽", "速刷女王不要點：建築師掉的鎖房、重骰聖徽會從各 50% 變成各 33%（Taco 影片）"], "Z", [], []),
    ("擴充設計", "Expanded Designs", "t-AlvaNotable3", ["擊敗建築師可放置一個額外的限制房間"], "", ["vault", "atziri"], []),
    ("受保護的寶藏", "Protected Treasures", "t-AlvaNotable2", ["限制房間有 50% 機率含有一個額外寶箱或掉落額外物品"], "", ["vault"], []),
    ("皇家特權", "Royal Prerogative", "t-AlvaNotable1", ["限制房間有 15% 機率避免不穩定"], "A", ["vault"], []),
    ("先行者的秘密", "Secrets of the Ancients", "t-AlvaNotable4",
     ["新增改造研究所限制房間，為神廟添加生物群系加成", "每間改造研究所可多放一間限制房間（1.0.1 Hotfix 5 暫時停用這一條）"], "A", ["vault"], []),
    ("帝國財富", "Riches of the Empire", "t-AlvaNotable4", ["神廟中找到的神廟通貨有 15% 機率被複製"], "Z", ["vault", "atziri", "room"], []),
    ("阿茲里的資產", "Atziri's Assets", "t-AlvaNotable3", ["阿茲里的寶庫會含有一個額外獎勵"], "Z", ["atziri"],
     ["瓦爾傳奇物品", "聖徽", "神廟通貨", "20% 機率額外阿茲里傳奇"]),
    ("血儀法衣", "Bloodrite Vestments", "t-AlvaNotable2", ["阿茲里的寶庫會掉落一件獻祭法衣"], "Z", ["atziri"], []),
    ("軍事增援", "Military Reinforcements", "t-AlvaNotable1", ["增加 50% 瓦爾烽塔召喚額外怪物的機率"], "", ["beacon"], []),
    ("巡邏軍團", "Patrolling Legions", "t-AnarchyNotable1", ["每一個瓦爾烽塔都有 20% 機率為區域添加一名瓦爾傳奇怪物"], "", ["beacon"], []),
    ("忠誠大門守衛", "Loyal Gatekeepers", "t-AlvaNode2", ["瓦爾烽塔傳奇怪物有 50% 機率擁有一條精髓詞綴"], "", ["beacon"], []),
    ("獻給女王的祭品", "Offerings to the Queen", "t-AlvaNode", ["啟動瓦爾烽塔時會汙染一名區域內的稀有或傳奇怪物"], "", ["beacon"], []),
]
SMALL = {"name": "減少不穩定狀態", "ico": "t-AlvaNode2", "n": 18, "each": 1, "goals": ["room", "vault", "atziri"]}
GOALS = [("room", "房間加成", "r-generator"), ("vault", "限制房間", "r-rw-currency"), ("atziri", "阿茲里", "r-atziri"), ("beacon", "烽塔", "quest")]

# ── ③ 房間 ──
# k 代號、n 類別名、en、i 圖示、past 只在過去的神廟、base 起始階級、names 各階名稱、
# mod (效果名稱, [各階數值])、more {階級: 多出來的效果}、up 升階條件（每組擇一；[說明, 加幾階, 房間代號]）、
# gives 會讓誰升階、dev [(最低階, 最高階, 裝置, 用了會怎樣, 可拿走的通貨英文名, 用後房間不穩定)]、med {階級: 可能掉的聖徽}、notes
LOW, HIGH = ["克特帕托聖徽", "烏爾摩堤聖徽"], ["瓦爾羅特聖徽", "荷霖蔡聖徽", "烏爾摩堤聖徽", "艾斯祖太聖徽", "善堤比聖徽"]
BENCH = (1, 4, "工藝台（不一定有）", "富豪、點金或崇高工藝台，三選一隨機", "", False)
ROOMS = [
    {"k": "garrison", "n": "衛兵", "en": "Garrison", "names": ["衛兵所", "軍隊憩所", "戰爭聖殿", "戰士集會"],
     "mod": ("怪物群數量", [8, 12, 16, 20]), "more": {2: "普通怪物效用 +10%", 3: "普通怪物效用 +15%", 4: "普通怪物效用 +18%"},
     "up": [[["指揮官", 1, "commander"]], [["軍械庫", 1, "armoury"]]], "gives": ["commander"], "dev": [BENCH],
     "notes": ["旁邊放合膚實驗室 → 變成 2 階超凡營房", "旁邊放情報師 → 變成 2 階軍團營房"]},
    {"k": "commander", "n": "指揮官", "en": "Commander", "names": ["指揮官之室", "中樞指揮所", "軍團本部", "指揮官站點"],
     "mod": ("稀有怪物效用", [10, 25, 35, 40]),
     "up": [[["相鄰 2 間衛兵／超凡營房", 1, "garrison"], ["相鄰 3 間以上", 2, "garrison"]]], "gives": ["garrison"], "dev": [BENCH],
     "med": {1: LOW, 2: LOW, 3: ["烏爾摩堤聖徽", "善堤比聖徽"], 4: ["烏爾摩堤聖徽", "善堤比聖徽"]},
     "notes": ["只有 1 間衛兵不會升階", "軍團營房不能接指揮官"]},
    {"k": "armoury", "n": "軍械庫", "en": "Armoury", "names": ["倉庫", "軍械室", "畫廊", "皇家後備"],
     "mod": ("人形怪物效用", [10, 25, 35, 40]), "more": {1: "包含裝備", 2: "包含裝備", 3: "包含稀有裝備", 4: "包含稀有裝備"},
     "up": [[["鑄造師", 1, "smithy"]], [["鍊金實驗室", 1, "alchemy"]]], "gives": ["garrison", "legion"]},
    {"k": "smithy", "n": "鑄造師", "en": "Smithy", "names": ["青銅工坊", "鋼鍛之室", "黃金熔爐", "完美熔爐"],
     "mod": ("箱子物品稀有度（更多）", [15, 30, 45, 50]), "more": {4: "傳奇頭目掉落額外的灌注器"},
     "up": [[["魔像工坊", 1, "golem"]], [["發電機供電", 1, "generator"]]], "gives": ["armoury"],
     "dev": [(1, 1, "鍛造工作台", "大幅提升一件武器或護甲的品質", "", False),
             (2, 2, "鍛造機關", "為武器或護甲增加一個增幅插槽", "Artificer's Orb", False),
             (3, 4, "傑作熔爐", "品質超過上限最多 10%，有機率汙染", "INFUSER", False)],
     "med": {1: LOW, 2: LOW, 3: HIGH, 4: HIGH}},
    {"k": "generator", "n": "發電機", "en": "Generator", "names": ["發電機房", "恩賜神殿", "日耀匯流之間", "無限地平線"],
     "mod": ("創造物怪物效用", [10, 25, 35, 40]),
     "more": {1: "供電距離 3 格", 2: "供電距離 4 格", 3: "供電距離 5 格；區域多 1 隻皇家巨像", 4: "供電距離 5 格；區域多 1 隻皇家巨像"},
     "up": [[["奇術師", 1, "thaumaturge"]], [["獻祭之室", 1, "sacrificial"]]], "gives": ["smithy", "golem", "synthflesh"], "dev": [BENCH],
     "notes": ["只能放在出口朝向它的路徑旁", "電力要靠路徑傳，穿不過其他房間和沒有出口的牆", "供電不必相鄰，距離內連得到就算"]},
    {"k": "golem", "n": "魔像工坊", "en": "Golem Works", "names": ["工坊", "自運研究所", "石衛軍團", "精準科學"],
     "mod": ("發電機、合膚實驗室、血肉外科醫師、超凡營房、鍊金實驗室的詞綴效果", [8, 15, 22, 25]),
     "more": {3: "區域多 1 隻皇家哨兵", 4: "區域多 1 隻皇家哨兵"},
     "up": [[["1 台發電機供電", 1, "generator"], ["2 台發電機供電", 2, "generator"]]], "gives": ["smithy"],
     "med": {1: LOW, 2: LOW, 3: LOW + ["普希瓦爾聖徽"], 4: LOW + ["普希瓦爾聖徽"]}},
    {"k": "thaumaturge", "n": "奇術師", "en": "Thaumaturge", "names": ["奇術師實驗室", "奇術師切割所", "奇術師大教堂", "奇術師之巔"],
     "mod": ("腐化之室、藏寶庫、獻祭之室的詞綴效果", [8, 15, 22, 25]), "more": {3: "區域多 1 隻夸德里拉中士", 4: "區域多 1 隻夸德里拉中士"},
     "up": [[["2 階獻祭之室", 1, "sacrificial"], ["3 階以上獻祭之室", 2, "sacrificial"]]], "gives": ["generator", "corruption", "alchemy"],
     "dev": [(1, 1, "寶石切割工作台", "把一顆技能寶石設為 3 個輔助插槽", "Lesser Jeweller's Orb", False),
             (2, 2, "寶石切割機關", "大幅提升一顆技能寶石的品質", "Gemcutter's Prism", False),
             (3, 4, "寶石腐化器", "已汙染的技能寶石：50% 多一個汙染結果，50% 摧毀", "Crystallised Corruption", True)],
     "med": {1: LOW, 2: LOW, 3: HIGH[:4] + ["普希瓦爾聖徽"], 4: HIGH[:4] + ["普希瓦爾聖徽"]},
     "notes": ["1 階獻祭之室不會讓它升階"]},
    {"k": "vault", "n": "藏寶庫", "en": "Treasure Vault", "names": ["密封密庫"], "max": 1,
     "mod": ("怪物掉落的物品稀有度", [25]), "more": {1: "寶箱種類取決於周遭房間"}, "up": [], "gives": [],
     "dev": [(1, 1, "中央寶庫", "開啟後房間會不穩定", "", True)]},
    {"k": "alchemy", "n": "鍊金實驗室", "en": "Alchemy Lab", "past": 1, "names": ["靈魂密室", "核心機匠所", "宏大魂器庫", "精緻護符盒"],
     "mod": ("怪物掉落的物品稀有度", [10, 25, 35, 40]),
     "more": {1: "有靈魂核心寶箱", 2: "有靈魂核心寶箱", 3: "金幣掉落量 +50%；有靈魂核心寶箱", 4: "金幣掉落量 +60%；傳奇頭目掉落額外的靈魂核心"},
     "up": [[["1 間奇術師", 1, "thaumaturge"], ["2 間奇術師", 2, "thaumaturge"]]], "gives": ["armoury"],
     "dev": [(3, 4, "靈魂核心注入器", "改造一顆靈魂核心：翻倍、變成別顆、變成遠古靈魂核心，或摧毀", "Core Destabiliser", True)],
     "med": {1: LOW, 2: LOW, 3: HIGH, 4: HIGH}},
    {"k": "corruption", "n": "腐化之室", "en": "Corruption Chamber", "past": 1, "names": ["緋紅大廳", "腐敗孳生室", "腐敗之地", "腐化狂喜"],
     "mod": ("稀有怪物多一條詞綴的機率", [10, 25, 35, 40]), "more": {3: "區域多 1 隻無縛的猛獸", 4: "區域多 1 隻無縛的猛獸"},
     "up": [[["奇術師", 1, "thaumaturge"]], [["獻祭之室", 1, "sacrificial"]]], "gives": [],
     "dev": [(1, 2, "腐化祭壇", "改造一件物品並汙染", "Vaal Orb", False),
             (3, 4, "腐化灌注器", "已汙染的裝備或珠寶：50% 多一個附魔，50% 摧毀", "Architect's Orb", True)]},
    {"k": "surgeon", "n": "血肉外科醫師", "en": "Flesh Surgeon", "past": 1, "names": ["手術病房", "手術劇院", "手術交響殿", "精準榮耀"],
     "mod": ("傳奇怪物效用", [10, 20, 30, 35]),
     "up": [[["合膚實驗室", 1, "synthflesh"], ["有供電的合膚實驗室", 2, "synthflesh"]]], "gives": ["synthflesh"],
     "dev": [(3, 3, "超越裝置", "把一隻手或腳換成超凡肢幹；死亡會失去", "", False),
             (4, 4, "超越裝置", "同上，可以用兩次", "", False)],
     "med": {1: LOW, 2: LOW, 3: HIGH, 4: HIGH}},
    {"k": "sacrificial", "n": "獻祭之室", "en": "Sacrificial Chamber", "past": 1, "names": ["獻祭祭壇", "獻祭殿堂", "奉獻之峰", "血之星穹"],
     "mod": ("稀有箱子數量", [15, 30, 45, 50]),
     "more": {1: "包含一件傳奇物品", 2: "包含一件傳奇物品", 3: "包含一件傳奇物品；區域多 1 隻大祭司", 4: "包含一件傳奇物品；區域多 1 隻大祭司"},
     "up": [[["犧牲 1 間房間", 1, "sacrifice"], ["犧牲 2 間房間", 2, "sacrifice"]]], "gives": ["generator", "corruption", "thaumaturge"],
     "dev": [(3, 4, "形態學機關", "已汙染的瓦爾傳奇換 1–2 條詞綴；其他傳奇變成同類的隨機已汙染傳奇", "Vaal Cultivation Orb", True)],
     "med": {1: LOW, 2: LOW, 3: HIGH, 4: HIGH},
     "notes": ["整座神廟只能有 1 間", "放下後會多一張「獻祭室」卡，用它犧牲一間房間來升階", "2 階以後抽卡時高機率再出現「獻祭室」卡"]},
    {"k": "spymaster", "n": "情報師", "en": "Spymaster", "past": 1, "names": ["情報大師書房", "陰影之殿", "無所不在全視監", "諜報核心"],
     "mod": ("衛兵、指揮官、軍械庫、鑄造師、軍團營房的詞綴效果", [8, 15, 22, 25]), "more": {3: "區域多 1 隻解放之獸", 4: "區域多 1 隻解放之獸"},
     "up": [[["刺殺過 1 間情報師", 1, "spymaster"], ["刺殺過 2 間", 2, "spymaster"]]], "gives": [],
     "med": {1: ["瓦爾羅特聖徽"] + LOW, 2: ["瓦爾羅特聖徽"] + LOW, 3: ["瓦爾羅特聖徽", "烏爾摩堤聖徽", "普希瓦爾聖徽"],
             4: ["瓦爾羅特聖徽", "烏爾摩堤聖徽", "普希瓦爾聖徽"]},
     "notes": ["神廟裡有 2 間以上時，開神廟會刺殺其中一間（變空房），關閉神廟時另一間升 1 階", "不必相鄰；相鄰不會升階",
               "旁邊的衛兵會變成 2 階軍團營房", "已接指揮官的衛兵旁不能放"]},
    {"k": "synthflesh", "n": "合膚實驗室", "en": "Synthflesh Lab", "past": 1, "names": ["義肢研究室", "合膚聖所", "超越熔鑄爐", "職能至上"],
     "mod": ("怪物經驗", [10, 20, 30, 35]),
     "up": [[["血肉外科醫師", 1, "surgeon"]], [["發電機供電", 1, "generator"]]], "gives": ["surgeon"],
     "notes": ["旁邊的衛兵會變成 2 階超凡營房"]},
    {"k": "legion", "n": "軍團營房", "en": "Legion Barracks", "past": 1, "base": 2, "names": ["", "毒蛇營房", "菁英軍團", "無雙軍團兵"],
     "mod": ("稀有怪物數量", [0, 25, 35, 40]), "up": [[["軍械庫", 1, "armoury"]]], "gives": [],
     "med": {2: LOW, 3: HIGH, 4: HIGH}, "notes": ["衛兵旁放情報師變成的，沒有自己的房間卡", "不能接指揮官"]},
    {"k": "transcendent", "n": "超凡營房", "en": "Transcendent Barracks", "past": 1, "base": 2, "names": ["", "鋼筋血肉居所", "集群軍團", "完美密室"],
     "mod": ("魔法怪物數量", [0, 25, 35, 40]), "up": [], "gives": ["commander"],
     "notes": ["衛兵旁放合膚實驗室變成的，沒有自己的房間卡", "升階方式未確認：poe2wiki 說要用聖徽，PoE2DB 列的是發電機與合膚實驗室"]},
]
INFUSERS = ["Vaal Blacksmith's Infuser", "Vaal Arcanist's Infuser", "Vaal Armourer's Infuser", "Vaal Catalysing Infuser"]

# ── 聖徽：(中文, 英文, 圖示, 效果, 什麼時候用) ──
MEDALS = [
    ("克特帕托聖徽", "Quipolatl's Medallion", "m-levelup", "提升一間房間的階級（無法堆疊）", "用在有 3 階裝置的房間：腐化之室、奇術師、鍊金實驗室、獻祭之室"),
    ("瓦爾羅特聖徽", "Juatalotli's Medallion", "m-lock", "防止下一次房間不穩定", "鎖最難再湊到的高階房間；0.5.1 起只有建築師和阿茲里會掉"),
    ("烏爾摩堤聖徽", "Uromoti's Medallion", "m-bonus", "增加一張指定的房間卡", "缺哪間補哪間"),
    ("普希瓦爾聖徽", "Puhuarte's Medallion", "m-reroll", "重骰可供放置的房間卡（限制房間不行）", "六張都是路徑或用不上時"),
    ("艾斯祖太聖徽", "Estazunti's Medallion", "m-extra", "擊敗建築師後多放一間限制房間", "打建築師前先準備好"),
    ("荷霖蔡聖徽", "Hayoxi's Medallion", "m-reroll-reward", "重骰一間限制房間", "抽到不想要的限制房間時"),
    ("善堤比聖徽", "Zantipi's Medallion", "m-mod", "神廟多 1 條隨機換界石詞綴，最多 8 條；每開 10 次神廟少 1 條", "想要更多怪物詞綴加成時；詞綴每次開神廟重骰，不影響建築師和阿茲里"),
    ("柔派克聖徽", "Xopec's Medallion", "m-tokens", "水晶容量 +6（最多 60）", "0.5.0 起預設就是 60，用不到"),
    ("阿茲卡帕聖徽", "Azcapa's Medallion", "m-max", "聖徽容量增加（最多 6）", "0.5.0 起預設就是 6，用不到"),
]

# ── 限制房間（建築師的主控台）：(中文, 圖示, 內容, 可換算的通貨英文名, 備註) ──
RESTRICTED = [
    ("皇家通道室", "r-access", "解鎖阿茲里的密室", "", "神廟等級 75 以上才會出現；整座神廟只能 1 間"),
    ("萃取室", "r-rw-extract", "萃取工作台，可拿走", "Orb of Extraction", ""),
    ("碑牌研究密庫", "r-rw-tablet", "腐化先行者機台，可拿走", "Ancient Infuser", ""),
    ("遠古聖物密庫", "r-rw-unique", "卡片上寫明的那件傳奇", "", "看卡片上是哪一件再決定"),
    ("敬畏寶庫", "r-rw-gem", "一顆隨機族裔輔助寶石", "", ""),
    ("奇夏拉的密庫", "r-rw-currency", "裝通貨的稀有寶庫寶箱", "", ""),
    ("吉卡尼的密庫", "r-rw-rune", "一顆高階符文", "", ""),
    ("改造研究所", "r-biome", "區域同時視為某個生物群系", "", "要點「先行者的秘密」才會出現；一旦可進入就會不穩定"),
]

# ── 阿茲里的寶庫必出一件：(中文, 圖示, 社群估計機率 %)；poe2wiki，0.4.0、100 次樣本 ──
VAULT = [("阿茲里的金履", "u-step", 35), ("穿心", "u-drillneck", 32), ("阿茲里的威權", "u-splendour", 12), ("阿茲里的統御", "u-rule", 12),
         ("阿茲里的輕視", "u-contempt", 8), ("血肉坩堝", "u-crucible", 1)]

# ── 掉落：(英文, 圖示, 從哪裡來) ──
LOOT = [
    ("Architect's Orb", "c-architect", "腐化之室 3 階的腐化灌注器；阿茲里的皇家寶藏"),
    ("Crystallised Corruption", "c-crystallised", "奇術師 3 階的寶石腐化器；皇家寶藏"),
    ("Core Destabiliser", "c-core", "鍊金實驗室 3 階的靈魂核心注入器；皇家寶藏"),
    ("Vaal Cultivation Orb", "c-cultivation", "獻祭之室 3 階的形態學機關；皇家寶藏"),
    ("Orb of Extraction", "c-extraction", "萃取室；皇家寶藏"),
    ("Ancient Infuser", "c-ancient", "碑牌研究密庫；皇家寶藏"),
    ("Vaal Blacksmith's Infuser", "c-inf-weapon", "鑄造師 3 階的傑作熔爐（軍用武器）"),
    ("Vaal Arcanist's Infuser", "c-inf-caster", "鑄造師 3 階的傑作熔爐（法杖、長杖、權杖）"),
    ("Vaal Armourer's Infuser", "c-inf-armour", "鑄造師 3 階的傑作熔爐（護甲）"),
    ("Vaal Catalysing Infuser", "c-inf-jewel", "鑄造師 3 階的傑作熔爐（戒指、項鍊）"),
    ("Kamasa's Orb of Sacrifice", "c-sac-kamasa", "阿茲里的皇家寶藏"),
    ("Kopec's Orb of Sacrifice", "c-sac-kopec", "阿茲里的皇家寶藏"),
    ("Yaomac's Orb of Sacrifice", "c-sac-yaomac", "阿茲里的皇家寶藏"),
    ("Yugul's Orb of Sacrifice", "c-sac-yugul", "阿茲里的皇家寶藏"),
    ("Vaal Siphoner", "c-siphoner", "阿茲里的皇家寶藏"),
    ("Artificer's Orb", "c-artificer", "鑄造師 2 階的鍛造機關"),
    ("Vaal Orb", "c-vaal", "腐化之室 1–2 階的腐化祭壇"),
    ("Gemcutter's Prism", "c-gcp", "奇術師 2 階的寶石切割機關"),
    ("Lesser Jeweller's Orb", "c-jeweller", "奇術師 1 階的寶石切割工作台"),
    ("Atziri's Communion", "g-communion", "阿茲里的寶庫"),
    ("Zerphi's Infamy", "g-zerphi", "阿茲里的寶庫"),
    ("Meginord's Pride", "g-meginord", "阿茲里的寶庫"),
    ("Atziri's Impatience", "g-impatience", "阿茲里的寶庫"),
    ("Hayoxi's Fulmination", "g-hayoxi", "建築師賽匹卡托"),
    ("Guatelitzi's Ablation", "g-guatelitzi", "建築師賽匹卡托"),
    ("Guatelitzi's Thesis", "th-guatelitzi", "核心擾亂器改造靈魂核心有機率變成"),
    ("Jiquani's Thesis", "th-jiquani", "核心擾亂器改造靈魂核心有機率變成"),
    ("Quipolatl's Thesis", "th-quipolatl", "核心擾亂器改造靈魂核心有機率變成"),
    ("Citaqualotl's Thesis", "th-citaqualotl", "核心擾亂器改造靈魂核心有機率變成"),
]
ICO = {en: i for en, i, _s in LOOT}


def room_tier(base, weights, medal=False, t4=False, cap=4):
    """房間階級：起始階級＋相鄰條件加的階數，自然上限 3；克特帕托聖徽再 +1；點了超凡進展上限才是 4。"""
    top = min(cap, 4 if t4 else 3)
    return min(top, min(cap, 3, base + sum(weights)) + (1 if medal else 0))


def stack_total(value, n):
    """同類房間第 4 間起效果遞減：第 k 間 ×0.9^(k-3)（poe2wiki）。回傳 n 間同階房間的合計。"""
    return sum(value * (1 if k <= 3 else 0.9 ** (k - 3)) for k in range(1, n + 1))


def crystals(have, extra_pct=0, per=6):
    """手上的水晶 → (可開幾次, 離下一次還差幾顆, 平均還要啟動幾座烽塔)。extra_pct＝碑牌的額外水晶機率。"""
    have = max(0, min(60, have))
    need = per - have % per
    return have // per, need, need / (1 + extra_pct / 100)


def tool_data(ctx):
    from site_builder import price
    xd = ctx.get("ex_per_div") or 0
    by = {r["en"]: r for r in ctx.get("rows") or [] if r.get("div")}
    txt = lambda v: html.unescape(price(v, xd).replace("<small>", "").replace("</small>", ""))
    need = set(ICO) | {"Exalted Orb", "Regal Orb", "Orb of Alchemy"}
    prices = {en: {"tw": by[en]["tw"], "d": by[en]["div"], "t": txt(by[en]["div"]), "c": by[en].get("chg7"),
                   "f": by[en].get("flag") or ""} for en in sorted(need) if en in by}
    return {
        "xd": xd, "p": prices, "ico": ICO, "inf": INFUSERS, "lv": LEVELS,
        "mods": {"tab": TABLET, "ws": MODS["ws"]}, "on": {"tab": TABLET_ON, "ws": WS_ON},
        "tree": [{"n": n, "en": en, "i": i, "t": t, "g": g, "goals": goals, "opt": opt} for n, en, i, t, g, goals, opt in TREE],
        "small": SMALL, "goals": [{"k": k, "n": n, "i": i} for k, n, i in GOALS],
        "rooms": [{**r, "i": "r-" + r["k"], "base": r.get("base", 1), "max": r.get("max", 4), "mod": list(r["mod"]),
                   "dev": [list(d) for d in r.get("dev", [])], "more": {str(k): v for k, v in r.get("more", {}).items()},
                   "med": {str(k): v for k, v in r.get("med", {}).items()}, "notes": r.get("notes", [])} for r in ROOMS],
        "med": [{"n": n, "en": en, "i": i, "t": t, "use": u} for n, en, i, t, u in MEDALS],
        "rest": [{"n": n, "i": i, "t": t, "en": en, "note": note} for n, i, t, en, note in RESTRICTED],
        "vault": [{"n": n, "i": i, "p": p} for n, i, p in VAULT],
        "loot": [{"en": en, "i": i, "src": s} for en, i, s in LOOT],
        "walk": [{"h": h, "t": t, "c": c} for h, t, c in WALK],
    }


# ── 速刷女王逐步示範（照 Taco 影片整理的示意）：格子 (列, 欄)，列 0 靠阿茲里的密室、列 8 靠入口 ──
# t 中線路徑、o 還沒蓋的中線、f 功能房、n 這一步新放的功能房、a 建築師之室、d 建築師可能出現的位置、k 皇家通道室、b 限制房間路障、q 女王房前一格
def _cells(**groups):
    return {f"{r},{c}": k for k, cells in groups.items() for r, c in cells}


_TR = [(r, 4) for r in range(1, 9)]
_B = [(1, 0), (4, 0), (2, 7), (5, 8), (7, 6)]
WALK = [
    ("先認方向", "入口在左下，阿茲里的密室在右上。目標：兩者之間拉一條直線（中線）。", _cells(o=_TR + [(0, 4)])),
    ("直的路徑放中線", "每次 6 張卡：直的路徑沿中線往上接；功能房只放中線旁一格；用不上的卡不放。",
     _cells(t=_TR[4:], o=_TR[:4] + [(0, 4)], f=[(7, 5), (6, 3)])),
    ("中線蓋到只差一格", "蓋到女王房前一格為止。在這之前不要打女王；蓋歪了就多打幾次建築師讓它崩掉。",
     _cells(t=_TR, o=[(0, 4)], f=[(7, 5), (6, 3), (4, 5), (2, 3)])),
    ("第一次開：接上建築師", "建築師之室（紅）每次位置不同。放一間功能房把它接到中線，其他空格也塞房間。",
     _cells(t=_TR, o=[(0, 4)], f=[(7, 5), (6, 3), (4, 5), (2, 3), (5, 5)], n=[(3, 3)], a=[(3, 2)])),
    ("進去打建築師", "沿路順手清房間，清滿 4 間他的門才開。第一招冰圈比較痛。",
     _cells(t=_TR, o=[(0, 4)], f=[(7, 5), (6, 3), (4, 5), (2, 3), (5, 5), (3, 3)], a=[(3, 2)])),
    ("放門票和路障", "他旁邊的主控台亮起：皇家通道室（綠）放在和中線隔一格的地方；其他限制房間（褐）放最外圈和另一半。",
     _cells(t=_TR, o=[(0, 4)], f=[(7, 5), (6, 3), (4, 5), (2, 3), (5, 5), (3, 3)], a=[(3, 2)], k=[(7, 2)], b=_B)),
    ("出來，按關閉神廟", "會崩掉幾間，建築師換位置（虛線是他可能出現的地方）。門票沒貼著路，所以還在。",
     _cells(t=_TR, o=[(0, 4)], f=[(7, 5), (4, 5), (2, 3), (5, 5)], d=[(2, 2), (3, 2), (4, 2)], k=[(7, 2)], b=_B)),
    ("第二次開：補三間功能房", "接建築師、接皇家通道室、接女王房前那一格。其餘空格塞滿，讓崩塌有東西可崩。",
     _cells(t=_TR, f=[(7, 5), (4, 5), (2, 3), (5, 5), (6, 5), (2, 5)], n=[(4, 3), (7, 3), (0, 4)], a=[(4, 2)], k=[(7, 2)], b=_B)),
    ("建築師 → 門票 → 女王", "打建築師 → 進皇家通道室等過場演完 → 用紀錄點傳到女王房前打女王。她死後等聖徽掉下來，拿回密庫開箱。",
     _cells(t=_TR, f=[(7, 5), (4, 5), (2, 3), (5, 5), (6, 5), (2, 5), (4, 3), (7, 3)], q=[(0, 4)], a=[(4, 2)], k=[(7, 2)], b=_B + [(8, 0)])),
    ("關閉神廟，回到第 4 步", "女王打完崩得比較多，皇家通道室也消失。中線還在，下一次開又是：接建築師、放門票。",
     _cells(t=_TR, o=[(0, 4)], f=[(7, 5), (5, 5), (2, 3)], d=[(2, 2), (3, 2), (4, 2)], b=_B + [(8, 0)])),
]


def _i(name, cls="ex-i"):
    return f"<img class='{cls}' src='{I}{name}.webp' alt='' loading='lazy'>"


T_CRY = term("充能水晶", "啟動瓦爾烽塔得到。6 顆可以啟動一次神廟主控台，最多存 60 顆。")
T_HUB = term("瓦爾遺跡", "輿圖起點東北方的據點地圖，神廟主控台和神廟大門都在這裡。")
T_CON = term("主控台", "瓦爾遺跡裡的裝置：在格子上放房間卡，開啟、關閉神廟。")
T_PATH = term("路徑", "只負責連接的房間，有 2、3、4 個出口三種。")
T_TIER = term("階級", "房間有 1–3 階，點天賦後可到 4 階。階級越高，加成越大、裝置越好。")
T_MED = term("聖徽", "神廟裡的頭目和小頭目會掉的道具，在主控台上用來改房間或重抽房間卡。")
T_UNS = term("不穩定", "被標記的房間，下次離開神廟後會永久消失。")
T_ARC = term("建築師", "皇家建築師．賽匹卡托，神廟裡的頭目。他的房間位置隨機，打倒後可以放限制房間。")
T_RES = term("限制房間", "獎勵房間，只能在擊敗建築師後用他的主控台放。")
T_DEV = term("裝置", "房間裡的工藝台。可以當場對物品使用，大多也能直接拿走變成通貨。")
T_OWN = term("區域擁有者", "開這張圖或這座神廟的人。")

TOOL = f"""<div class='va-steps' role='tablist'>
<button data-s='1'>{_i('quest')}遇到烽塔</button><button data-s='2'>{_i('r-generator')}蓋廟畫面</button>
<button data-s='3'>{_i('temple')}進神廟</button><button data-s='4'>{_i('r-atziri')}打頭目</button>
<button data-s='5'>{_i('c-architect')}撿到東西</button><button data-s='6'>{_i('t-AlvaNotable3')}點天賦</button></div>

<section class='va-pane' data-p='1'>
<p class='see'><b>你會看到</b>小地圖上出現瓦爾烽塔的圖示，烽塔旁邊守著一群怪。</p>
<ol class='va-flow va-seq'>
<li>{_i('quest','ex-i lg')}<b>瓦爾烽塔</b><small>殺光被烽塔影響的怪，再走近烽塔。升起瓦爾寶箱，給 1 顆{T_CRY}。</small></li>
<li>{_i('temple','ex-i lg')}<b>{T_HUB}</b><small>輿圖起點東北方。每 6 顆水晶啟動一次{T_CON}，最多存 60 顆。</small></li></ol>
<div class='va-box'><div class='va-row'><span>手上水晶</span><div class='cx-num' id='vaCry'></div>
<span>碑牌額外水晶 %</span><div class='cx-num' id='vaCryP'></div></div><div id='vaCryOut' class='va-out' aria-live='polite'></div></div>
<div class='va-box'><div class='va-row'>{_i('r-access')}<span>水晶來源的區域等級</span><div class='cx-num' id='vaLv'></div>
<label class='ex-chk'><input type='checkbox' id='vaLvT'>{_i('t-AlvaNotable3')}訓練和準備</label></div>
<div id='vaLvOut' class='va-out' aria-live='polite'></div></div>
<div class='va-row'><span>{_i('tablet')}換界石有幾條詞綴</span><div class='cx-num' id='vaWsN'></div><b id='vaSlots' class='va-verdict'></b></div>
<div class='two' id='vaMods'></div>
<p class='note'>組隊：副本擁有者必得水晶，其他隊友各 50%。水晶、{T_MED}、神廟進度每個角色分開。</p></section>

<section class='va-pane' data-p='2'>
<p class='see'><b>你會看到</b>在瓦爾遺跡點主控台，跳出 9×9 的格子和 6 張房間卡。</p>
<ul class='va-rules'>
<li>{_i('r-generator')}每次啟動給 6 張房間卡，約一半是{T_PATH}。至少放 1 張才能開，沒放的作廢。</li>
<li>{_i('r-garrison')}房間只能放在路徑旁，或放在會跟它互動的房間旁。路徑不能旋轉，放下後會自動接上四周。</li>
<li>{_i('r-architect')}9×9 格。{T_ARC}之室位置隨機，阿茲里的密室在入口對面。</li>
<li>{_i('m-levelup')}相鄰特定房間會升{T_TIER}。下面選一張卡，看它該放在誰旁邊。</li></ul>
<details class='va-speed' open><summary>速刷女王：蓋成這樣</summary>
<div class='va-sp'><div id='vaWalk' class='va-plan'></div>
<div class='va-wtext'><div id='vaWalkText' aria-live='polite'></div>
<ul class='va-key'>
<li><i class='t'></i>中線（直的{T_PATH}）</li><li><i class='f'></i>功能房</li><li><i class='n'></i>這一步要放的</li>
<li><i class='a'></i>{T_ARC}之室</li><li><i class='k'></i>皇家通道室（門票）</li><li><i class='b'></i>{T_RES}（路障）</li></ul></div>
<p class='note'>兩次開廟打一次女王，共 12 顆水晶；60 顆可打 5 次。主幹道沒蓋到女王房之前不要打女王。圖是示意，左右可對調。皇家通道室是第一次開的時候放的，第二次開直接用。來源：<a href='https://www.youtube.com/watch?v=bTwJDsWGgW0'>Taco他口的影片</a>。</p></details>
<h3 class='va-h3'>抽到哪張房間卡</h3><div id='vaRooms' class='cx-chips'></div><div id='vaRoomOut' aria-live='polite'></div>
<h3 class='va-h3'>聖徽怎麼用</h3><div id='vaMed'></div>
<p class='note'>最多帶 6 個，帳號共用。每間房間只能套一個聖徽。神廟開著的時候不能對房間用聖徽。</p></section>

<section class='va-pane' data-p='3'>
<p class='see'><b>你會看到</b>放完卡按「運行神廟」，走進神廟大門，門廳通往你剛才排的房間。</p>
<ol class='va-flow va-seq'>
<li>{_i('temple','ex-i lg')}<b>進去</b><small>每次進入會隨機標記一批房間「{T_UNS}」，下次離開後消失。</small></li>
<li>{_i('r-commander','ex-i lg')}<b>清房間</b><small>門會關到打完。建築師的門要先完成幾間房間才開（影片裡是 4 間），沿路順手清。死掉或回檢查點，怪的血量不會重置。</small></li>
<li>{_i('c-architect','ex-i lg')}<b>{T_DEV}</b><small>當場用，或拿走變成通貨。只有神廟擁有者能用。</small></li>
<li>{_i('r-architect','ex-i lg')}<b>頭目最後打</b><small>死在建築師或阿茲里房會換新副本，其他房間的內容消失。</small></li>
<li>{_i('m-lock','ex-i lg')}<b>關閉神廟</b><small>出來後在主控台按。約 10% 房間消失；打過建築師約 30%；打過阿茲里大部分消失。</small></li></ol>
<h3 class='va-h3'>裝置：用還是拿走</h3><div id='vaDev'></div>
<h3 class='va-h3'>哪些一定會消失</h3>
<ul class='va-rules'>
<li>{_i('r-rw-currency')}能走到的限制房間：離開神廟必定不穩定。放下時已接到可走的房間也算。</li>
<li>{_i('r-corruption')}3 階以上的腐化之室、奇術師、鍊金實驗室、獻祭之室：裝置用了（或拿走）就不穩定。藏寶庫開了中央寶庫也是。</li>
<li>{_i('r-garrison')}被刪掉但還連著別的房間的，會變成普通路徑。排成一長條保不住前面的房間。</li></ul></section>

<section class='va-pane' data-p='4'>
<p class='see'><b>你會看到</b>神廟地圖上，你的路徑接到了建築師之室或阿茲里的密室。</p>
<h3 class='va-h3'>{_i('r-architect')}皇家建築師．賽匹卡托</h3>
<p class='note'>打完開 3 個寶箱，並可在主控台從 6 張{T_RES}卡裡挑著放。只能放在指定的格子（多在外圈），格子可能不夠放完。</p>
<div id='vaRest'></div>
<h3 class='va-h3'>{_i('r-atziri')}豔紅女王．阿茲里：現在能打嗎</h3><div id='vaAtz' class='va-box'></div>
<ul class='va-rules'>
<li>{_i('key')}她本人不掉東西，只掉阿茲里的聖徽，死後要等一下才掉。拿回密室入口的檢查點，開阿茲里的寶庫和 6 個皇家寶藏。</li>
<li>{_i('r-atziri')}剩 10% 血逃進鏡子，第二階段滿血。20% 血時開始擴張致命範圍，壓到約 5% 才會停。</li></ul>
<h3 class='va-h3'>阿茲里的寶庫必出一件</h3><div id='vaVault'></div>
<p class='note'>機率是 poe2wiki 的社群統計（0.4.0，100 次），不是官方數字。</p></section>

<section class='va-pane' data-p='5'>
<p class='see'><b>你會看到</b>背包裡多了沒看過的神廟通貨，或站在裝置前不知道該用還是拿走。</p>
<div id='vaLoot'></div></section>
<section class='va-pane' data-p='6'>
<p class='see'><b>你會看到</b>打開輿圖天賦樹，裡面有一棵瓦爾命途專屬的天賦樹。</p>
<div class='va-row'><span class='muted'>想要</span><div id='vaGoal' class='ex-seg'></div><b id='vaPts' class='va-pts'></b></div>
<div id='vaTree' class='va-tree'></div>
<p class='note'>天賦點：完成瓦爾遺跡附近的地圖；每次以{T_OWN}擊敗阿茲里再 6 點。</p></section>
<div id='cxToast' role='status'></div>"""


def quick(ctx):
    """30 秒看懂：最後一格帶今天最貴的掉落。"""
    from site_builder import price
    xd = ctx.get("ex_per_div") or 0
    by = {r["en"]: r for r in ctx.get("rows") or [] if r.get("div")}
    top = max(((by[en], i, src) for en, i, src in LOOT if en in by), key=lambda x: x[0]["div"], default=None)
    if top:
        r, ico, src = top
        last = ("vaal/" + ico, f"今天最貴：{html.escape(r['tw'])} {price(r['div'], xd)}，來自{html.escape(src.split('；')[0])}。")
    else:
        last = ("vaal/c-architect", "神廟通貨，和阿茲里寶庫裡的族裔輔助寶石。")
    return quick30("vaal", [
        ("vaal/quest", "地圖裡看到什麼", "小地圖出現瓦爾烽塔圖示，烽塔旁守著一群怪。"),
        ("vaal/temple", "你要做什麼", "殺光怪、走近烽塔拿水晶；集滿 6 顆到瓦爾遺跡蓋神廟再進去打。"),
        ("vaal/r-rw-currency", "會拿到什麼", "烽塔給瓦爾寶箱；神廟房間給通貨、傳奇和工藝裝置。"),
        (last[0], "值錢的是哪個", last[1]),
    ])


def vaal_body(ctx):
    data = json.dumps(tool_data(ctx), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>來源與哪些不確定</summary><ul class='tips'>"
             "<li>名稱：PoE2DB 輿圖頁把這個玩法叫「阿茲里的神廟」，任務線叫「瓦爾命途」，據點地圖叫「瓦爾遺跡」，圖內的遭遇叫「瓦爾烽塔」。</li>"
             "<li>房間名稱、各階數值、聖徽、天賦、碑牌詞綴：PoE2DB 正體中文站（遊戲檔案）。機制說明（放置規則、不穩定比例、遞減公式、頭目）：poe2wiki。</li>"
             "<li>情報師、魔像工坊、奇術師、軍團營房、超凡營房、腐化之室的效果，PoE2DB 只有數值沒有中文句子，文字是照 poe2wiki 的英文寫的。</li>"
             "<li>兩邊不一樣、這裡用 PoE2DB 的：鍊金實驗室 2 階稀有度 25%（wiki 10%）、4 階 40%（wiki 35%）；超凡營房 3 階 35%（wiki 30%）；"
             "腐化之室 3 階多的怪是無縛的猛獸（wiki 寫 Corrupted Abomination）。</li>"
             "<li>未確認：指揮官升階要幾間衛兵（wiki 2 間升一階、3 間升兩階；PoE2DB 只寫 ×3）；軍團營房會不會被情報師升階（PoE2DB 有列、wiki 說不會）；"
             "超凡營房怎麼升階；情報師能被刺殺升幾次。</li>"
             "<li>4 階：天賦原文只說「可以升至階級 4」。這裡假設相鄰條件最多到 3 階、第 4 階靠克特帕托聖徽，未確認（wiki 寫該聖徽最高到 3，可能是舊資料）。</li>"
             "<li>聖徽掉落欄是 PoE2DB 的房間說明；0.5.1 Hotfix 8 說瓦爾羅特聖徽只剩建築師和阿茲里會掉，房間說明可能沒更新。</li>"
             "<li>神廟等級表：PoE2DB「Temple Level」表，表頭寫 Player Level，這裡當成水晶來源的區域等級，未確認。wiki 另說接上建築師或阿茲里時怪物等級 +1。</li>"
             "<li>0.5.0b Hotfix 13 調降過 3、4 階房間與三個天賦的加成，官方說畫面數字要等之後更新；這裡的數字是遊戲檔案現值，可能和實際不同。</li>"
             "<li>不穩定比例（約 10%、30%）、遞減公式 0.9^(第幾間−3)、裝置 50% 機率、組隊 50% 水晶：poe2wiki，沒有官方數字。</li>"
             "<li>阿茲里寶庫的機率是社群 100 次樣本（0.4.0）。傳奇物品沒有每日行情，所以沒有標價。</li>"
             "<li>沒有公開掉率，不估每小時收益。可放幾塊碑牌：poe2wiki（1–2 條 1 塊、3–5 條 2 塊、6 條以上 3 塊）。</li>"
             "<li>搜尋字串照 PoE2DB 的詞綴原文寫並測過，還沒在遊戲裡貼過。換界石那一組沿用探險頁。</li>"
             "<li>速刷佈局、兩次開廟的節奏、「建築師之室會避開限制房間」、「建築師的門要先清 4 間」、不要點失落的建築師：只有 Taco他口的影片（2026-12-22）這一個來源，"
             "PoE2DB 和 poe2wiki 查不到，也沒進遊戲驗證。佈局圖是照影片畫面整理的示意，不是逐格照抄。</li>"
             "<li>影片說建築師後崩塌 2–3 間、女王後 3–4 間，和 poe2wiki 的約 30%、大部分不一樣，未確認。</li>"
             "<li>maxroll、mobalytics 擋自動讀取，沒有對照到；Gamerch、devilcatpoe 沒有查。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li></ul>"
             + _src(("PoE2DB 阿茲里的神廟", "https://poe2db.tw/tw/Atziris_Temple"), ("PoE2DB 瓦爾命途", "https://poe2db.tw/tw/Fate_of_the_Vaal"),
                    ("PoE2DB 瓦爾烽塔", "https://poe2db.tw/tw/Vaal_Beacon"), ("PoE2DB 神廟碑牌", "https://poe2db.tw/tw/Temple_Tablet"),
                    ("PoE2DB 輿圖", "https://poe2db.tw/tw/Atlas"), ("poe2wiki Atziri's Temple", "https://www.poe2wiki.net/wiki/Atziri%27s_Temple"),
                    ("poe2wiki Atziri, the Red Queen", "https://www.poe2wiki.net/wiki/Atziri,_the_Red_Queen"),
                    ("poe2wiki Xipocado", "https://www.poe2wiki.net/wiki/Xipocado,_Royal_Architect"),
                    ("Taco他口：瓦爾神廟速刷指南", "https://www.youtube.com/watch?v=bTwJDsWGgW0"),
                    ("官方 1.0.0 更新", "https://pathofexile2.com/community/post/683"),
                    ("官方 1.0.1 更新", "https://pathofexile2.com/community/post/24252"),
                    ("官方 1.0.1 Hotfix 5", "https://pathofexile2.com/community/post/26966"))
             + f"<p class='note src'>檢查到版本 {CHECKED}。</p></details>")
    return (_crumb("阿茲里的神廟") + "<link rel='stylesheet' href='atlas-vaal.css'>"
            "<h1 class='ex-h'>阿茲里的神廟 <small class='muted va-sub'>俗稱瓦爾遺跡・瓦爾命途</small></h1>" + quick(ctx) + TOOL + notes
            + f"<script>const VA={data};</script><script src='atlas-vaal.js'></script>")


GUIDE = ("Vaal", "atlas-vaal.html", "阿茲里的神廟", vaal_body, "瓦爾遺跡：水晶與碑牌搜尋字串、房間卡怎麼放、裝置用還是拿走、建築師與阿茲里")
