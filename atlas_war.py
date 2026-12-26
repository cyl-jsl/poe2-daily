"""城堡頁（atlas-war.html，玩家俗稱「國戰」）：陣營戰況 → 軍閥與圖印 → 重鑄通貨 → 攻城與協防。
畫面互動在 web/atlas-war.js，樣式在 web/atlas-war.css；資料在 atlas_league_data.py。
個人據點（選陣營、建築、出兵、指揮官）在 atlas_stronghold.py。沒有公開掉率，不估每小時收益。
"""
import html
import json

import atlas_league_data as L
from atlas_pages import _crumb, _src, quick30, term

I = "icons/league/"
# 重鑄通貨種類：代號 → (名稱, 規則, 物品等級上限或 None)
KINDS = {
    "n": ("熔爐標記", "重鑄後變成隨機的破裂詞綴", 64),
    "g": ("高階熔爐標記", "破裂詞綴的最低詞綴等級 35", None),
    "p": ("完美熔爐標記", "破裂詞綴的最低詞綴等級 50", None),
    "u": ("升級熔爐標記", "不骰新詞綴，把選的那條提升 1 階；只在第一、二章掉", 35),
    "b": ("鮮血標記", "只能換後綴（最低詞綴等級 65），重鑄後變成專屬的血鍛詞綴；一件只能一個", None),
}
NO_CAP = {"Raw Bloodstone"}   # 粗劣血石在資料裡沒有物品等級上限
SLOTS = [("w", "武器"), ("q", "箭袋"), ("a", "護甲"), ("b", "腰帶"), ("n", "項鍊"), ("r", "戒指"), ("j", "珠寶")]


def tool_data(ctx):
    from site_builder import price
    xd, by = ctx.get("ex_per_div") or 0, {r["en"]: r for r in ctx.get("rows") or []}
    txt = lambda v: html.unescape(price(v, xd).replace("<small>", "").replace("</small>", ""))

    def pr(en):
        r = by.get(en)
        return {"d": r["div"], "t": txt(r["div"]), "c": r.get("chg7")} if r and r.get("div") else None

    quest = [{"n": n, "boss": b, "f": f, "sig": by[s]["tw"] if s in by else s, "si": si, "p": pr(s), "vial": v, "vi": vi, "slot": sl}
             for n, b, f, s, si, v, vi, sl in L.QUEST_CASTLES]
    cost = sum(q["p"]["d"] for q in quest) if all(q["p"] for q in quest) else None
    return {
        "live": L.castles(), "lo": L.loadout_data("wr"), "fac": {k: v[0] for k, v in L.FACTIONS.items()},
        "quest": quest, "sevira": cost and txt(cost),
        "marks": [{"en": en, "n": n, "i": i, "s": s, "k": k, "p": pr(en),
                   "max": None if en in NO_CAP else KINDS[k][2]} for en, n, i, s, k in L.MARKS],
        "kinds": {k: {"n": n, "d": d} for k, (n, d, _m) in KINDS.items()}, "slots": SLOTS,
        "silas": {"n": L.SILAS[1], "i": L.SILAS[2], "p": pr(L.SILAS[0])},
    }


def top_signet(ctx):
    """今天最貴的圖印「名稱 價格」，沒有行情回空字串。"""
    from site_builder import price
    by = {r["en"]: r for r in ctx.get("rows") or []}
    rs = [by[q[3]] for q in L.QUEST_CASTLES if q[3] in by and by[q[3]].get("div")]
    if not rs:
        return ""
    r = max(rs, key=lambda x: x["div"])
    return f"{html.escape(r['tw'])} " + price(r["div"], ctx.get("ex_per_div") or 0).replace("<small>", "").replace("</small>", "")


def quick_cells(ctx):
    top = top_signet(ctx)
    return [("league/b-2ad1ac1c", "遊戲裡看到什麼", "輿圖上三座任務城堡，另有 100 座標著玩家名字的城堡。"),
            ("league/u-705f5ab8", "你要做什麼", "帶兵攻進城堡，打倒軍閥，拿鑰匙開寶庫。"),
            ("league/iron3", "會拿到什麼", "圖印、血瓶、重鑄裝備用的材料和金幣。"),
            ("league/signet2", "值錢的是哪個", f"今天最貴：{top}。" if top else "三枚圖印：可以賣，也是打瑟薇拉的門票。")]


T_SIG = term("圖印", "軍閥掉的碎片；三枚各一可以挑戰瑟薇拉，也能直接賣")
T_WAR = term("軍閥", "三座任務城堡各自的頭目")
T_FM = term("熔爐標記", "還沒完成的詞綴；到重鑄台重鑄後變成隨機的破裂詞綴（官方關鍵字）")
T_BM = term("鮮血標記", "和熔爐標記一樣用，但重鑄後變成專屬的血鍛詞綴，一件只能一個（官方關鍵字）")
T_FR = term("破裂詞綴", "鎖定在物品上，之後怎麼做裝都不會變（官方 1.0.0）")
T_BENCH = term("重鑄台", "第一章任務「鑄於鮮血」解鎖的做裝台（玩家攻略）")
T_CMD = term("指揮官", "分給他部隊和換界石，他會派軍隊掃蕩地圖、帶回獎勵（官方 1.0.0）")
T_MIS = term("雙劍任務圖", "輿圖上雙劍交叉圖示的終局任務：給換界石進場，帶部隊打仗")


def _i(name, cls="ex-i"):
    return f"<img class='{cls}' src='{I}{name}.webp' alt='' loading='lazy'>"


TOOL = f"""<div class='wr-steps' role='tablist'>
<button data-s='1'>{_i('signet3')}任務叫你打城堡</button><button data-s='2'>{_i('iron3')}寶庫開出材料</button>
<button data-s='3'>輿圖上別人的城堡</button><button data-s='4'>{_i('silas')}想攻城或協防</button></div>

<section class='wr-pane' data-p='1'>
<p class='see'><b>你會看到</b><span>佔領最後堡壘後，瓦雷克要你沿路攻下三座城堡，各有一名{T_WAR}，會掉{T_SIG}。</span></p>
<div id='wrQuest' class='wr-cards'></div><div id='wrSevira' class='wr-box'></div>
<h3 class='wr-h3'>三座都打過了，想再刷</h3><ol class='wr-flow'>
<li><b>打{T_MIS}</b><small>階級 15 以上才會出現召喚軍閥（1.0.1）；戰力過門檻就好。</small></li>
<li><b>獎勵房選「召喚軍閥」</b><small>帶火焰的雙劍圖必定出現，一般雙劍圖看機率。</small></li>
<li><b>一座任務城堡重新開放</b><small>只想刷某一座：另外兩座重開後放著不打，之後只會重開你打掉的那座（玩家實測）。</small></li>
<li><b>打軍閥、拿鑰匙、開寶庫</b><small>城堡裡別死、別中途退出：有回報這樣圖印會不掉。</small></li></ol></section>

<section class='wr-pane' data-p='2'>
<p class='see'><b>你會看到</b><span>寶庫開出紅色的鐵錠、皮革、金錠和血瓶：這些是重鑄裝備的材料。</span></p>
<div class='wr-row'><span class='muted'>要做的裝備</span><div id='wrSlot' class='ex-seg'></div></div>
<div class='wr-row'><span>物品等級</span><div class='cx-num' id='wrIlvl'></div><b id='wrIlvlNote' class='wr-warn'></b></div>
<div id='wrMarks'></div>
<ul class='tips'><li>用法：選一條不要的詞綴換成{T_FM} → 到{T_BENCH}重鑄 → 變成鎖定的{T_FR}。</li>
<li>血瓶上的是{T_BM}。</li>
<li>熔爐標記數量不限，可以一次換好幾條再重鑄。</li><li>已經有破裂詞綴的物品不能再上標記。</li></ul></section>

<section class='wr-pane' data-p='3'>
<p class='see'><b>你會看到</b><span>輿圖上寫著玩家名字的城堡；左上面板有自己陣營的稀有度。</span></p>
<div class='wr-row'><span class='muted'>我的陣營</span><div id='wrFac' class='ex-seg'></div><small id='wrTime' class='muted'></small></div>
<div id='wrBars'></div>
<div class='wr-grid'><div id='wrMap' class='wr-map'></div><div id='wrTargets' aria-live='polite'></div></div>
<p class='note'>陣營每佔一座城堡，同陣營所有人 +1% 物品稀有度（要先擊敗瑟薇拉並回最後堡壘交任務）；不必自己去佔。</p></section>

<section class='wr-pane' data-p='4'>
<p class='see'><b>你會看到</b><span>點別陣營的城堡會顯示駐軍戰力；己方城堡上有個盾牌。</span></p>
<ol class='wr-flow'>
<li><b>清城堡周邊的任務圖</b><small>補給、軍隊都夠了再開攻城。</small></li>
<li><b>看彈出視窗要不要攻城武器</b><small>需要的任務會標示（1.0.0c）；投石車在第二章「號召起義」解鎖。</small></li>
<li><b>{_i('silas')}賽拉斯之印</b><small>對一座城堡施加血月，持續削弱駐軍戰力。<span id='wrSilas'></span></small></li>
<li><b>打到王座</b><small>可佔領城堡的王座在小地圖有圖示（1.0.1）。</small></li></ol>
<h3 class='wr-h3'>協防</h3>
<ul class='tips'><li>點城堡上的盾牌派駐{T_CMD}：花補給，佔用一名指揮官。</li>
<li>己方陣營佔領的城堡，可以直接當成拓圖的出發點，不必派駐。</li>
<li>兵力、補給都充裕了再投入攻城或協防。</li></ul></section>""" + L.loadout_html('wr') + "<div id='cxToast' role='status'></div>"


def war_body(ctx):
    data = json.dumps(tool_data(ctx), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notes = ("<details class='ex-more'><summary>來源與哪些不確定</summary><ul class='tips'>"
             "<li>戰況是產生網頁時抓的官方城堡資料（國際服標準聯盟的 100 座），不是即時；玩家帳號名稱沒有保留。</li>"
             "<li>「相對強度」是官方資料的 relative_strength 欄位（0–1），官方沒有說明算法；這裡只拿來排順序。</li>"
             "<li>地圖用官方資料的格子座標畫，上下左右和遊戲內輿圖是否一致沒有核對。</li>"
             "<li>稀有度每座 +1%、協防方式、己方城堡可當出發點：巴哈姆特與 Gamerch 的玩家攻略。官方只說奪下城堡可提高物品稀有度、取得特殊地圖資格。</li>"
             "<li>特殊地圖的內容、少數陣營的攻城補正、城堡武器（可摧毀另一座城堡）的規則：查不到可靠說明，沒寫。</li>"
             "<li>召喚軍閥的出現規則、只刷單一城堡的做法、死亡或退出會不掉圖印：玩家實測與回報，官方沒有說明。</li>"
             "<li>軍閥、圖印、血瓶的對應：圖印依 Gamerch；血瓶依 PoE2DB 的圖示檔名（艾茲麥／馬拉克斯／卡魯頭目）。</li>"
             "<li>瑟薇拉的掉落率沒有公開，所以只算門票成本，不算期望值。</li>"
             "<li>重鑄通貨的規則：PoE2DB 關鍵字與物品說明；一般熔爐標記的物品等級上限 64 來自 poe2brain 的資料。"
             "鮮血標記最低詞綴等級 65 來自 poe2brain。</li>"
             "<li>重鑄通貨與賽拉斯之印今天在行情資料裡沒有就顯示「沒有行情」，不代表不值錢。</li>"
             "<li>圖示是遊戲原圖，版權屬 Grinding Gear Games，取自 PoE2DB；本站非官方。</li><li>換界石與碑牌的配法來自 Gamerch 的玩家攻略與 1.0.1 更新說明；碑牌詞綴原文取自 PoE2DB 碑牌頁。搜尋字串還沒在遊戲裡貼過。</li></ul>"
             + _src(("官方城堡資料", L.CASTLE_API), ("PoE2DB 城堡", "https://poe2db.tw/tw/Castles"), ("PoE2DB 碑牌", "https://poe2db.tw/tw/Tablet"),
                    ("PoE2DB 瓦爾克拉斯征服者", "https://poe2db.tw/tw/Conquerors_of_Wraeclast"),
                    ("PoE2DB 熔爐標記", "https://poe2db.tw/tw/Forgemarks"),
                    ("PoE2DB 挑戰", "https://poe2db.tw/tw/Conquerors_of_Wraeclast_challenges"),
                    ("官方 1.0.0", "https://pathofexile2.com/community/post/683"),
                    ("官方 1.0.0c", "https://pathofexile2.com/community/post/12865"),
                    ("PoE2DB 1.0.1", "https://poe2db.tw/tw/Version_1.0.1"),
                    ("巴哈姆特攻略", "https://forum.gamer.com.tw/C.php?bsn=82273&snA=4776"),
                    ("Gamerch", "https://gamerch.com/poe2/1046548?hl=zh-TW"))
             + f"<p class='note src'>檢查到版本 {L.CHECKED}。</p></details>")
    return (_crumb("城堡") + "<link rel='stylesheet' href='atlas-war.css'>"
            "<h1 class='ex-h'>城堡 <small class='muted'>俗稱「國戰」</small></h1>"
            "<p class='note'>這一頁是帶兵打城堡和處理戰利品；兵從哪裡來看 <a href='atlas-stronghold.html'>最後堡壘</a>。</p>"
            + quick30("war", quick_cells(ctx)) + TOOL + notes + f"<script>const WR={data};</script><script src='atlas-war.js'></script>")


GUIDE = ("War", "atlas-war.html", "城堡", war_body, "賽季玩法「國戰」：陣營戰況與可打的城堡、圖印今天哪座值錢、重鑄通貨怎麼用")
