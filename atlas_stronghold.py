"""最後堡壘頁（atlas-stronghold.html，玩家俗稱「堡壘」）：選陣營 → 蓋建築 → 出兵 → 指揮官。
畫面互動在 web/atlas-stronghold.js，樣式在 web/atlas-stronghold.css；資料在 atlas_league_data.py。
陣營互搶城堡（國戰）、圖印與重鑄通貨在 atlas_war.py。沒有公開掉率，不估每小時收益。
"""
import json

import atlas_league_data as L
from atlas_pages import _crumb, _src

I = "icons/league/"
# 建築順序：新兵種（2 萬補給以下）→ 產速 → 昂貴的新兵種 → 升階與省花費
PRICEY = 20000
# 一張階級 15、6 條詞綴的補給圖拿到的補給（Gamerch 整理的玩家回報，非保證）
SUPPLY_PER_MAP = (3500, 4000)
# 雙劍任務圖的補給消耗實例（Gamerch）：階級 1、階級 15
MISSION_COST = (750, 3529)
VET, ELITE = 1.5, 2.0          # 官方 1.0.0c：老兵 50% 更多、精英 100% 更多軍隊戰力
OUTPOST_GOLD_PER_POWER = 25    # 資料表裡每個部隊的前哨金幣都等於戰力 × 25


def recruit_building(en, fac):
    """這個兵種要先蓋哪一棟才能在堡壘招募；用建築效果裡的兵種名（複數）比對。"""
    stem = "Seraph" if en.startswith("Seraph") else en[:max(5, len(en) - 3)]
    hit = [b[0] for b in L.BUILDINGS if b[2] == fac and b[4] == "U" and stem in b[5]]
    return hit[0] if len(hit) == 1 else ""


def tool_data(ctx):
    live = L.castles()
    return {
        "fac": [{"k": k, "n": n, "en": en, "style": s, "d": d, "castles": live and live["n"][k],
                 "total": sum(b[3] for b in L.BUILDINGS if b[2] == k)} for k, (n, en, s, d) in L.FACTIONS.items()],
        "t": live and live["t"],
        "b": [{"en": en, "tw": tw, "f": f, "c": c, "k": k, "e": e, "i": i} for en, tw, f, c, k, e, i in L.BUILDINGS],
        "u": [{"en": en, "f": f, "p": p, "life": life, "dmg": dmg, "g": g, "j": j, "tr": tr, "o": o, "tag": tag, "i": i,
               "rk": en in L.HAS_RANKS,
               "b": recruit_building(en, f) if g and not tr else ""} for en, f, p, life, dmg, g, j, tr, o, tag, i in L.UNITS],
        "pricey": PRICEY, "perMap": SUPPLY_PER_MAP, "mission": MISSION_COST, "vet": VET, "elite": ELITE,
        "opg": OUTPOST_GOLD_PER_POWER,
    }


def _i(name, cls="ex-i"):
    return f"<img class='{cls}' src='{I}{name}.webp' alt='' loading='lazy'>"


TOOL = f"""<div class='sh-steps' role='tablist'>
<button data-s='1'>① 陣營</button><button data-s='2'>② 建築</button><button data-s='3'>③ 出兵</button><button data-s='4'>④ 指揮官</button></div>

<section class='sh-pane' data-p='1'>
<div id='shFac' class='sh-facs'></div><p class='note' id='shFacNote'></p>
<ol class='sh-flow'>
<li><b>佔領最後堡壘</b><small>輿圖起點東側，佔領後選陣營。</small></li>
<li><b>被圍困的村莊 → 三座任務城堡</b><small>每打完一名軍閥：拿鑰匙、開寶庫、救出指揮官。</small></li>
<li><b>擊敗瑟薇拉後回堡壘交任務</b><small>解鎖陣營的物品稀有度加成。</small></li></ol>
<p class='note'>換陣營：有玩家回報建築與升級進度要重來，還有冷卻時間，未確認。</p></section>

<section class='sh-pane' data-p='2'>
<div class='sh-row'><span>手上的補給</span><input id='shSup' class='sh-in' type='number' min='0' step='100' inputmode='numeric'>
<b id='shProg' class='sh-pts'></b></div>
<div id='shNext' aria-live='polite'></div>
<h3 class='sh-h3'>已經蓋好的打勾</h3><div id='shList' class='sh-list'></div>
<p class='note'>順序：新兵種 → 產速 → 昂貴的新兵種 → 升階。士兵要時間生產，升階可以存一批再做。</p></section>

<section class='sh-pane' data-p='3'>
<div class='sh-tiers'>
<div><img class='ex-i lg' src='icons/waystone.webp' alt=''><b>雙劍任務圖</b><small>階級 1：補給消耗實例 {MISSION_COST[0]:,}，階級 15 是 {MISSION_COST[1]:,}</small></div>
<div><img class='ex-i lg' src='icons/waystone.webp' alt=''><b>要召喚軍閥</b><small>階級 15 以上（1.0.1 起）</small></div>
<div><img class='ex-i lg' src='icons/waystone.webp' alt=''><b>補給圖</b><small>階級越高、詞綴越多，補給越多</small></div></div>
<div class='sh-box'><div class='sh-row'><span><img class='ex-i' src='icons/waystone.webp' alt=''>倉庫找階級</span>
<div class='cx-num' id='shTier'></div><span>以上</span><code id='shRx' class='sh-rx'></code><button class='cp' id='shCopy'>複製</button></div></div>
<h3 class='sh-h3'>這場要派多少兵</h3>
<div class='sh-row'><span>任務要求的軍隊戰力</span><input id='shNeed' class='sh-in' type='number' min='0' step='10' inputmode='numeric'></div>
<div class='sh-row'><select id='shAdd' class='sh-sel' aria-label='加入部隊'></select><label class='ex-chk'><input type='checkbox' id='shAll'> 列出其他陣營與前哨部隊</label></div>
<div id='shArmy'></div><div id='shVerdict' class='sh-box' aria-live='polite'></div>
<ul class='tips'><li>戰力剛好過門檻就好：敵軍戰力會跟著你投入的戰力調整（玩家回報）。</li>
<li>部隊放後排角落，自己擋在前面，損失最少。</li>
<li>軍隊全滅可以按重新挑戰，帶著全部兵力回到戰鬥起點（1.0.1）。</li></ul></section>

<section class='sh-pane' data-p='4'>
<div class='sh-row'><span>分給指揮官的戰力</span><input id='shCp' class='sh-in' type='number' min='0' step='10' inputmode='numeric'></div>
<div class='sh-row'><span>每張圖標示的戰力</span><input id='shCm' class='sh-in' type='number' min='1' step='10' inputmode='numeric'></div>
<div id='shCmd' class='sh-box' aria-live='polite'></div>
<ul class='tips'><li>解完最後堡壘任務才有指揮官；兵力欄右邊的頭像。</li>
<li>一次排好幾張相連的圖，用階級 1 開路；有收益的高階圖自己打。</li>
<li>碑牌一張圖只套用一枚（訪談說法）；給他帶換界石掉落率的碑牌，免得斷圖。</li>
<li>兵力不夠而停下來的指揮官，補兵後會自動接著跑（1.0.1）。</li>
<li>用探險碑牌完成地圖，指揮官可以帶回維里西姆合金（1.0.0c）。</li></ul></section>
<div id='cxToast' role='status'></div>"""


def stronghold_body(ctx):
    data = json.dumps(tool_data(ctx), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>來源與哪些不確定</summary><ul class='tips'>"
             "<li>建築補給、部隊戰力／生命／傷害／金幣：vaal.tools 的遊戲檔案資料表；三陣營全建築總額與另一個來源相符。</li>"
             "<li>建築與部隊的正體中文名 PoE2DB 沒有收錄，只有玩家攻略出現過的幾個填了中文，其餘是英文原名。</li>"
             "<li>建築的前置條件只知道同名 I→II→III 要依序蓋，其他前置查不到。</li>"
             "<li>建築順序是巴哈姆特攻略作者的做法；「2 萬補給以上的兵種建築延後」是本站自己的取捨。</li>"
             "<li>金幣是資料表數值。1.0.0c 把終局招募與升級的金幣減半，資料表有沒有反映未確認"
             "（大教堂的熾天使：資料表 777，Gamerch 寫 389）。前哨價＝戰力 × 25 是從資料表歸納的。</li>"
             "<li>各建築每小時產多少兵、建築的建造時間：沒有可靠數字，沒列。</li>"
             f"<li>補給圖一張 {SUPPLY_PER_MAP[0]:,}–{SUPPLY_PER_MAP[1]:,}、任務圖消耗 {MISSION_COST[0]:,}／{MISSION_COST[1]:,}：Gamerch 整理的玩家實例，非保證。</li>"
             "<li>指揮官每張圖消耗的戰力約等於該圖標示的戰力：巴哈姆特作者實測；1.0.1 降低過所需與消耗的戰力，實際可能更少。</li>"
             "<li>敵軍戰力隨投入戰力調整、終局敵軍戰力下限 1,800：Gamerch 轉述，未確認。</li>"
             "<li>陣營城堡數是產生網頁時抓的官方資料（國際服標準聯盟），之後會變。稀有度每座 +1% 是玩家攻略的說法。</li>"
             "<li>搜尋字串沿用探險頁的寫法，還沒在遊戲裡貼過。沒有公開掉率，不估每小時收益。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 vaal.tools 與 PoE2DB；本站非官方。</li></ul>"
             + _src(("vaal.tools 征服者資料表", "https://vaal.tools/mechanics/conquerors-of-wraeclast/"),
                    ("PoE2DB 瓦爾克拉斯征服者", "https://poe2db.tw/tw/Conquerors_of_Wraeclast"),
                    ("PoE2DB 關鍵字", "https://poe2db.tw/tw/Keywords"),
                    ("官方 1.0.0", "https://pathofexile2.com/community/post/683"),
                    ("官方 1.0.0c", "https://pathofexile2.com/community/post/12865"),
                    ("PoE2DB 1.0.1", "https://poe2db.tw/tw/Version_1.0.1"),
                    ("巴哈姆特攻略", "https://forum.gamer.com.tw/C.php?bsn=82273&snA=4776"),
                    ("Gamerch", "https://gamerch.com/poe2/1046548?hl=zh-TW"),
                    ("Ludens", "https://www.ludens.com.tw/path-of-exile-2-conquerors-of-wraeclast-guide/"),
                    ("官方城堡資料", L.CASTLE_API))
             + f"<p class='note src'>檢查到版本 {L.CHECKED}。</p></details>")
    return (_crumb("最後堡壘") + "<link rel='stylesheet' href='atlas-stronghold.css'>"
            "<h1 class='ex-h'>最後堡壘 <small class='muted'>俗稱「堡壘」</small></h1>"
            "<p class='note'>陣營互搶城堡、圖印與重鑄通貨在 <a href='atlas-war.html'>城堡（國戰）</a>。</p>"
            + TOOL + notes + f"<script>const SH={data};</script><script src='atlas-stronghold.js'></script>")


GUIDE = ("Stronghold", "atlas-stronghold.html", "最後堡壘", stronghold_body, "賽季玩法「堡壘」：選陣營、建築順序、出兵戰力試算、指揮官")
