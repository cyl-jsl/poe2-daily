"""商人／倉庫搜尋框 regex（繁中客戶端）。

每條字串含引號不超過 50 字，遊戲上限是 50 或 250 都能直接貼。
詞綴文字取自遊戲繁中資料（ggpk_display），數字照遊戲顯示格式（例如「增加30%移動速度」）。
"""
import re

LIMIT = 50

# (分組, 名稱, regex, 說明, 應該命中的範例, 不該命中的範例)
GEAR = [
    ("商人買裝", "鞋子跑速 ≥25%", r"增加(2[5-9]|3\d)%移動速度",
     "鞋子最重要的詞綴，商人看到直接買。", ["增加30%移動速度", "增加25%移動速度"], ["增加20%移動速度", "增加1%移動速度"]),
    ("商人買裝", "近戰技能 +2 以上", r"近戰技能的等級\+[2-5]",
     "匕首、項鍊的大詞綴，夜刃和潛影突襲都吃。", ["全部近戰技能的等級+2", "全部近戰技能的等級+3"], ["全部近戰技能的等級+1"]),
    ("商人買裝", "攻擊附加閃電傷害", r"攻擊附加.*閃電傷害",
     "手套、戒指、箭袋的元素點傷，數值自己看。", ["攻擊附加1至40閃電傷害", "攻擊附加3至59閃電傷害"], ["攻擊附加10至20火焰傷害"]),
    ("商人買裝", "攻擊速度 ≥10%", r"增加(1\d|2\d)%攻擊速度",
     "武器、手套、戒指都看這個。", ["增加12%攻擊速度", "增加25%攻擊速度"], ["增加8%攻擊速度", "增加12%施放速度"]),
    ("商人買裝", "攻擊元素傷害 ≥50%", r"增加([5-9]\d|1\d\d)%攻擊元素傷害",
     "武器的元素傷害大前綴。", ["增加60%攻擊元素傷害", "增加120%攻擊元素傷害"], ["增加35%攻擊元素傷害"]),
    ("商人買裝", "擊殺回魔", r"每個被擊殺的敵人，獲得\d+魔力",
     "解決狂刷夜刃時缺魔。", ["每個被擊殺的敵人，獲得15魔力"], ["每個被擊殺的敵人，獲得68生命"]),
    ("防禦補洞", "高生命 ≥100", r"\+(1\d\d|2\d\d)最大生命",
     "胸甲、頭盔、鞋子、腰帶。", ["+120最大生命", "+205最大生命"], ["+85最大生命"]),
    ("防禦補洞", "單抗 ≥30% 或全抗", r"\+[34]\d%(火焰|冰冷|閃電)抗性|全元素抗性",
     "補抗性缺口。", ["+35%火焰抗性", "+41%閃電抗性", "+12%全元素抗性"], ["+25%冰冷抗性", "+20%混沌抗性"]),
    ("防禦補洞", "偏斜／混沌抗", r"偏斜值|\+[2-4]\d%混沌抗性",
     "潛伏者的防禦核心。", ["獲得等同15%閃避值的偏斜值", "+25%混沌抗性"], ["+12%混沌抗性"]),
    ("賣前檢查", "可能值錢的稀有裝", r"等級\+[3-5]|增加3\d%移動速度|\+(1[5-9]|[23]\d)點全部能力值",
     "賣給商人前先搜一次，亮起來的先查價再決定。", ["全部近戰技能的等級+3", "增加35%移動速度", "+15點全部能力值"],
     ["全部近戰技能的等級+1", "增加25%移動速度", "+7點全部能力值"]),
    ("刷圖", "物品稀有度", r"找到的物品稀有度", "刷寶裝備。", ["增加15%找到的物品稀有度"], ["增加15%找到的物品數量"]),
]

SPECIAL = re.compile(r"[\\^$.|?*+()\[\]{}\"']")


def quoted(rx):
    return f'"{rx}"'


def check_gear():
    """每條字串都要在上限內，而且範例命中與不命中都正確。"""
    problems = []
    for group, name, rx, _note, yes, no in GEAR:
        q = quoted(rx)
        if len(q) > LIMIT:
            problems.append(f"{name}：{len(q)} 字超過 {LIMIT}")
        r = re.compile(rx, re.I)
        problems += [f"{name}：應命中「{s}」" for s in yes if not r.search(s)]
        problems += [f"{name}：不該命中「{s}」" for s in no if r.search(s)]
    return problems


def check_one(rx, hit, miss):
    """應命中的都命中、不應命中的都不中，且含引號不超過 LIMIT 字。"""
    r = re.compile(rx)
    return len(quoted(rx)) <= LIMIT and all(r.search(h) for h in hit) and not any(r.search(m) for m in miss)


def pack_names(names, limit=LIMIT):
    """把物品名稱塞進數條 ≤ limit 字的 regex（含引號）。名稱有特殊字元的跳過。"""
    lines, cur, skipped = [], [], []
    for n in names:
        if SPECIAL.search(n) or len(n) + 2 > limit:
            skipped.append(n)
            continue
        if len(quoted("|".join(cur + [n]))) > limit:
            lines.append(cur)
            cur = []
        cur.append(n)
    if cur:
        lines.append(cur)
    return [quoted("|".join(c)) for c in lines], skipped


def stash_lines(rows, tiers, max_lines=4):
    """依今天過濾器分級，產生倉庫／背包找值錢可堆疊物品的字串（T0 先，再 T1）。"""
    tw = {r["en"]: r["tw"] for r in rows}
    div = {r["en"]: r["div"] for r in rows}
    out = []
    for name in ("T0 頂級", "T1 高價"):
        names = sorted(tiers.get(name, []), key=lambda n: -div.get(n, 0))
        lines, skipped = pack_names([tw.get(n, n) for n in names])
        out.append((name, lines[:max_lines], len(names), skipped))
    return out


COMBO = ("商人一次看", "跑速／近戰等級／閃電點傷", r"增加(2[5-9]|3\d)%移動速度|近戰技能的等級\+[2-5]|攻擊附加.*閃電",
         "進商人先貼這條，一次標出三種最重要的東西。")


def page_body(ctx):
    import html
    E = html.escape

    def row(name, rx, note):
        q = quoted(rx) if not rx.startswith('"') else rx
        return (f"<div class='rx'><div class='rx-h'><b>{E(name)}</b><span class='muted'>{len(q)} 字</span></div>"
                f"<div class='rx-b'><code>{E(q)}</code><button class='cp' data-t='{E(q)}'>複製</button></div>"
                f"<div class='note'>{E(note)}</div></div>")

    b = ["<section class='hero'><p class='eyebrow'>REGEX</p><h1>商人與倉庫搜尋字串</h1>"
         "<p class='lead'>在商人、倉庫或背包按 Ctrl+F，貼上字串，符合的物品會亮起來。全部是繁中客戶端的字，"
         "每條含引號都在 50 字以內。</p></section>"]
    b.append("<section><h2>進商人先貼這條</h2>" + row(COMBO[1], COMBO[2], COMBO[3]) + "</section>")
    mine = (ctx.get("upgrades_cfg") or {}).get("regex")
    if mine and check_one(mine["pattern"], mine["hit"], mine["miss"]):
        b.append("<section><h2>我的升級</h2><p class='note'>依你的構築需要的詞綴產生（upgrades.json），換裝或改構築時跟著更新。</p>"
                 + row(mine["label"], mine["pattern"], "倉庫、商人、背包都能用；亮起來的再看價格頁「你的下一件升級」。") + "</section>")
    for group in ("商人買裝", "防禦補洞", "賣前檢查", "刷圖"):
        items = [g for g in GEAR if g[0] == group]
        b.append(f"<section><h2>{E(group)}</h2><div class='rxs'>"
                 + "".join(row(n, rx, note) for _g, n, rx, note, *_ in items) + "</div></section>")
    st = stash_lines(ctx["rows"], ctx.get("filter_tiers", {}))
    parts = []
    for name, lines, total, skipped in st:
        covered = sum(q.count("|") + 1 for q in lines)
        for i, q in enumerate(lines, 1):
            parts.append(row(f"{name}（第 {i} 條）", q,
                             f"今天 {name} 共 {total} 項，這幾條涵蓋價格最高的 {covered} 項。"))
    b.append("<section><h2>倉庫／背包：今天值錢的通貨</h2><p class='note'>每天依今日行情自動更新。"
             "倉庫太滿找不到時用，跟過濾器的 T0、T1 同一份名單。</p><div class='rxs'>" + "".join(parts) + "</div></section>")
    b.append("<section><div class='how'><b>注意</b><ol>"
             "<li>商人買裝的字串只看詞綴，不看基底；亮起來後還要自己確認是不是你能用的部位或武器。</li>"
             "<li>「鞋子跑速」也會命中「衝刺時增加…移動速度」，看到請自己分辨。</li>"
             "<li>這些字串是依遊戲資料寫的，還沒有在遊戲裡實際貼過；不亮或亮錯請截圖給我。</li></ol></div></section>")
    b.append("<script>document.querySelectorAll('.cp').forEach(b=>b.onclick=async()=>{await navigator.clipboard.writeText(b.dataset.t);"
             "b.textContent='已複製';setTimeout(()=>b.textContent='複製',1200)})</script>")
    return "".join(b)
