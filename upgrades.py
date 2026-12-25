"""個人升級目標（選用）：有 upgrades.json 才會每天查官方交易網站最低開價，沒有就整段不出現。"""
import json
import os

import verify


def load(root):
    p = os.path.join(root, "upgrades.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"items": []}


def run(root, league, rates, rows, budget=True):
    cfg = load(root)
    by_en = {r["en"]: r for r in rows}
    out = []
    for it in cfg.get("items", []):
        res = {"name": it["name"], "slot": it.get("slot", ""), "why": it.get("why", "")}
        if it.get("ninja"):
            r = by_en.get(it["ninja"])
            res.update(src="poe.ninja", lo=r and r["div"] * it.get("count", 1), med=None, n=None,
                       note=f"{r['tw']} ×{it.get('count', 1)}" if r else "poe.ninja 查不到")
        elif it.get("query") and budget:
            try:
                lo, med, n = verify.search_query(league, it["query"], rates)
                res.update(src="官方開價", lo=lo, med=med, n=n, note="")
            except Exception as e:  # 被限流就留到明天
                res.update(src="官方開價", lo=None, med=None, n=None, note=f"今天沒查到（{type(e).__name__}）")
                budget = False
        else:
            res.update(src="官方開價", lo=None, med=None, n=None, note="今天沒查")
        out.append(res)
    return {"based_on": cfg.get("based_on", ""), "items": out}


def section(up, fmt):
    rows = [[u["slot"], u["name"], fmt(u["lo"]) if u["lo"] is not None else "-",
             fmt(u["med"]) if u.get("med") is not None else "-",
             "-" if u.get("n") is None else str(u["n"]), u["note"] or u["why"]] for u in up["items"]]
    return ("你的下一件升級要多少錢",
            f"以 {up['based_on']} 為基準。官方開價＝交易網站線上、有標價的掛單，最低價常是不回覆的，參考中位數。"
            "換裝後請把新配置貼給 Claude 更新 upgrades.json。",
            ["部位", "目標", "最低開價", "最低 5 筆中位數", "掛單數", "說明"], rows)
