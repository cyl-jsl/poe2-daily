"""系統架構頁（system.html）的內容。"""
import html

E = html.escape

ARCH_SVG = """<svg class="arch" viewBox="0 0 1100 430" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,'Microsoft JhengHei',sans-serif">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#c8a24a"/></marker></defs>
<g font-size="13" fill="#8e8a80"><text x="30" y="34">資料來源</text><text x="300" y="34">雲端（GitHub Actions，每天 08:00）</text><text x="880" y="34">你的電腦／遊戲</text></g>
<rect x="290" y="46" width="540" height="368" rx="16" fill="none" stroke="#2a2e3a" stroke-dasharray="5 5"/>
<g fill="#1c1f28" stroke="#3a3f4f">
<rect x="20" y="70" width="210" height="70" rx="12"/><rect x="20" y="170" width="210" height="70" rx="12"/><rect x="20" y="270" width="210" height="70" rx="12"/>
<rect x="320" y="70" width="220" height="70" rx="12"/><rect x="320" y="170" width="220" height="70" rx="12"/><rect x="320" y="290" width="220" height="70" rx="12"/>
<rect x="590" y="70" width="210" height="60" rx="12"/><rect x="590" y="150" width="210" height="60" rx="12"/><rect x="590" y="230" width="210" height="60" rx="12"/><rect x="590" y="310" width="210" height="60" rx="12"/>
<rect x="870" y="150" width="210" height="70" rx="12"/><rect x="870" y="270" width="210" height="70" rx="12"/></g>
<g font-size="15" fill="#e7e3d8" font-weight="600">
<text x="36" y="100">poe.ninja 經濟 API</text><text x="36" y="200">官方交易所掛單</text><text x="36" y="300">港台官方譯名</text>
<text x="336" y="100">collect 抓行情</text><text x="336" y="200">verify 交叉驗證</text><text x="336" y="320">filter_overlay 分級</text>
<text x="606" y="96">每日報告 .md / .html</text><text x="606" y="176">網站（GitHub Pages）</text><text x="606" y="256">overlay.filter</text><text x="606" y="336">snapshots 歷史快照</text>
<text x="886" y="180">apply_filter 合併</text><text x="886" y="300">遊戲：Jin-Humber</text></g>
<g font-size="12" fill="#8e8a80">
<text x="36" y="122">14 類可堆疊物品、7 日走勢</text><text x="36" y="222">每種通貨分開查、最低 5 筆中位數</text><text x="36" y="322">tw_names.json + overrides.json</text>
<text x="336" y="122">換算神聖石、7 日漲跌校正</text><text x="336" y="222">高估／低估／掛單少／相符</text><text x="336" y="342">T0 / T1 / T2，不隱藏任何東西</text>
<text x="606" y="116">reports/</text><text x="606" y="196">今日行情、全部物品、歷史</text><text x="606" y="276">只有疊加規則</text><text x="606" y="356">跟昨天比較用</text>
<text x="886" y="202">登入、08:45、每 3 小時</text><text x="886" y="322">NeverSink + 今日行情</text></g>
<g stroke="#c8a24a" stroke-width="1.6" fill="none" marker-end="url(#a)">
<path d="M230,105H318"/><path d="M230,205H318"/><path d="M430,140V168"/><path d="M230,305C270,305 270,130 318,118"/>
<path d="M430,240V288"/><path d="M540,190C565,190 565,100 588,100"/><path d="M540,205H588"/><path d="M540,325C565,325 565,262 588,262"/>
<path d="M540,215C570,215 570,340 588,340"/><path d="M800,260C835,260 835,190 868,185"/><path d="M975,220V268"/></g>
</svg>"""

LAYERS = [
    ("1 · 蒐集", "live", "collect", ["poe.ninja 公開經濟 API，14 類可堆疊物品", "所有價格統一換算成神聖石",
                                     "7 日漲跌改成相對神聖石，避免基準不同"]),
    ("2 · 查核", "live", "verify", ["官方交易所線上掛單，每種通貨分開查", "取最低 5 筆中位數，跟 poe.ninja 比", "傳承輔助寶石改用物品搜尋",
                                    "差 2 倍以上標 ⚠；掛單 &lt; 3 筆只供參考", "官方有隱藏總限流：單雙日輪流驗證兌換所與寶石，另一類沿用前一天", "限流時主動停手，不拖垮排程"]),
    ("3 · 產出", "live", "publish", ["每日報告（Markdown、HTML）", "這個網站：今日行情、全部物品搜尋、歷史",
                                     "overlay.filter：只升級值錢物品"]),
    ("4 · 遊戲內", "live", "apply", ["本機排程合併成 Jin-Humber.filter", "開機、08:45、每 3 小時更新；錯過會補跑",
                                     "下載失敗保留舊檔，不會弄壞過濾器"]),
]

PAINS = [
    ("刷圖時沒空一件件查價", "過濾器直接把今天值錢的東西變大、變色、響警報，地上一眼就知道要不要撿。"),
    ("poe.ninja 的價格不一定準", "每天用官方掛單抽查重點物品，對不上的標 ⚠，也不會被過濾器升級。"),
    ("中文名稱對不上英文資料", "全部用港台官方譯名，577 項兌換所物品核對過 576 項正確，剩下 1 項已修正。"),
    ("電腦不是一直開著", "雲端每天自己跑；本機開機就補更新，不用記得手動做。"),
]

FLOW = [
    ("08:00", "雲端抓 poe.ninja 行情、查官方掛單、產生報告與 overlay.filter，推上 GitHub"),
    ("08:45 或開機時", "本機排程下載 overlay.filter，接在 NeverSink 最上方，存成 Jin-Humber.filter"),
    ("進遊戲前", "在「選項 → 遊戲 → 物品過濾器」重新選一次 Jin-Humber"),
    ("刷圖中", "紅色＝T0 一定撿、紫色＝T1 高價、黃色＝T2 值得撿、棕底青框＝傳奇可能值錢；其餘照 NeverSink 3-STRICT（弱稀有裝與雜物已隱藏）"),
    ("包包裡的裝備", "滑鼠指著按 Ctrl+D（Exiled Exchange 2），直接看相似物品的開價；Ctrl+Alt+D 看詞綴階層"),
    ("整理倉庫", "商人 regex 找值錢通貨；把物品 Ctrl+C 貼到估價頁算總值、篩稀有裝"),
    ("下線後", "打開這個網站看漲跌、熱門職業，決定要賣什麼、囤什麼"),
]

ROADMAP = [
    ("遊戲內查價快捷鍵", "live", "第三方覆蓋視窗 Exiled Exchange 2（官方 GitHub，支援 1.0 與繁中）：Ctrl+D 查價、Ctrl+Alt+D 看詞綴階層。12-21 安裝；原本在設計裡，卻漏列在這張清單，所以一直沒做。"),
    ("傳奇裝備分級", "live", "依基底分 T0／T1／可能值錢，寫進過濾器。12-21 補上；原本只處理了可堆疊物品。"),
    ("傳承輔助寶石驗證", "live", "改用官方物品搜尋，每天驗證價格最高的 12 顆。"),
    ("商人與倉庫 regex", "live", "商人買裝、補防禦、賣前檢查的固定字串，加上依今日行情自動更新的倉庫找值錢通貨字串。"),
    ("估價頁", "live", "貼上遊戲裡複製的物品文字，算可堆疊物品總值；不用登入。"),
    ("稀有裝備判斷", "live", "估價頁依關鍵詞綴與 T1 階層粗篩「值得查價／直接賣商人」，不是實際價格。"),
    ("熱門職業追蹤", "part", "每天記錄 poe.ninja 公開的升華職業占比與變化。技能、裝備使用率與實況主構築是 poe.ninja 受保護的資料，沒有抓。"),
    ("過濾器自我檢查", "live", "合併時對照 NeverSink：只升級不降級、交易量太少不升級、保留隱藏白裝與沒插槽藍裝。"),
    ("每日最賺的碑牌與輿圖機制", "live", "依各機制前 5 名掉落物平均價排序，加上傳奇碑牌價格。是掉落物價值，不是每小時收益；一般碑牌沒有公開價格。"),
    ("我的下一件升級多少錢", "live", "upgrades.json 列出依你配置訂的升級目標，每天查官方交易網站最低開價與中位數；換裝後請 Claude 更新。"),
    ("你的構築基底小聲提示", "live", "物品等級 ≥ 75、NeverSink 本來要藏的稀有裝，如果是你構築用得到的基底，改成小聲提示（橘色風箏圖示）。全服熱門基底沒有公開資料來源，所以改用你的構築。"),
    ("我的升級 regex", "live", "商人 regex 頁新增「我的升級」，依 upgrades.json 的詞綴產生並自動檢查；全服熱門詞綴沒有公開資料，改用你的構築。"),
    ("漏撿與賣不掉的回饋", "live", "網站「回饋」頁開 GitHub issue；隔天起 14 天內，漏撿的用青色標亮、賣不掉的不升級。"),
    ("實況主與熱門構築", "live", "追蹤 13 個國內外 YouTube 頻道的公開 RSS，從影片標題辨識職業與技能。直播內容、構築網站（maxroll 禁止抓取、mobalytics 擋程式）與 poe.ninja 構築資料沒有抓。"),
    ("直接讀倉庫估價", "plan", "需要用你的登入 Cookie 讀倉庫，牽涉帳號安全，先不做；目前用估價頁貼文字代替。"),
]


def body(ctx, cfg):
    tag = {"live": "<span class='tag live'>已上線</span>", "part": "<span class='tag part'>部分完成</span>",
           "plan": "<span class='tag plan'>規劃中</span>"}
    b = ["<section class='hero'><p class='eyebrow'>SYSTEM</p><h1>這個系統怎麼運作</h1>"
         "<p class='lead'>目標只有一個：刷圖時不用停下來查價。資料在雲端每天整理、查核，再變成遊戲裡看得到的過濾器規則；"
         "網站則是下線後做決定的地方。</p></section>"]
    b.append("<section><h2>要解決的痛點</h2><div class='cards'>"
             + "".join(f"<div class='card'><h3>{E(t)}</h3><p>{E(d)}</p></div>" for t, d in PAINS) + "</div></section>")
    b.append("<section><h2>系統架構</h2><p class='note'>虛線框內全部在雲端執行，電腦關著也會跑。</p>" + ARCH_SVG + "</section>")
    b.append("<section><h2>四層處理</h2><div class='flow'>"
             + "".join(f"<div class='node {s}'><div class='step'>{E(n)}</div><h3><code>{m}</code>{tag[s]}</h3>"
                       f"<ul>{''.join(f'<li>{x}</li>' for x in items)}</ul></div>" for n, s, m, items in LAYERS)
             + "</div></section>")
    b.append("<section><h2>每天的使用流程</h2><div class='timeline'>"
             + "".join(f"<div><b>{E(t)}</b><br>{E(d)}</div>" for t, d in FLOW) + "</div></section>")
    fs = ctx.get("filter_summary", {})
    b.append("<section><h2>今天這次執行</h2><div class='kpis'>"
             f"<div class='kpi'><div class='k-l'>抓到物品</div><div class='k-v'>{len(ctx['rows'])}</div><div class='k-s'>poe.ninja</div></div>"
             f"<div class='kpi'><div class='k-l'>官方驗證</div><div class='k-v'>{ctx['n_ok']}</div><div class='k-s'>{E(ctx['vstatus'])}</div></div>"
             f"<div class='kpi'><div class='k-l'>對不上</div><div class='k-v'>{ctx['flagged']}</div><div class='k-s'>高估或低估</div></div>"
             f"<div class='kpi'><div class='k-l'>過濾器升級</div><div class='k-v'>{sum(v for k, v in fs.items() if k.startswith('T'))}</div>"
             f"<div class='k-s'>T0 {fs.get('T0 頂級', 0)}｜T1 {fs.get('T1 高價', 0)}｜T2 {fs.get('T2 值得撿', 0)}</div></div></div></section>")
    b.append("<section><h2>資料能信到什麼程度</h2><div class='cards'>"
             "<div class='card'><h3>可信</h3><p>神聖石、崇高石、混沌石匯率；有「官方 … 」綠色標記的物品。</p></div>"
             "<div class='card'><h3>參考就好</h3><p>「掛單少」「未驗證」的物品，以及估計交易額。官方價格是開價，不是成交價。</p></div>"
             "<div class='card'><h3>沒涵蓋</h3><p>傳奇裝備、稀有裝備；傳承輔助寶石還沒經過官方驗證。</p></div></div></section>")
    b.append("<section><h2>接下來</h2><div class='cards'>"
             + "".join(f"<div class='card'><h3>{E(t)}{tag[s]}</h3><p>{E(d)}</p></div>" for t, s, d in ROADMAP)
             + "</div></section>")
    return "".join(b)
