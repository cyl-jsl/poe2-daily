"""今天最賺的輿圖機制與碑牌：用 poe.ninja 公開價格，比較各機制掉落物的價值。

注意：這是「掉落物值多少」，不是每小時收益；掉率與刷法不在資料裡。一般碑牌（非傳奇）poe.ninja 沒有價格。
"""
MECH = {  # poe.ninja 類別 → (機制名稱, 碑牌英文關鍵字)
    "Ritual": ("儀式", "Ritual"), "Delirium": ("譫妄", "Delirium"), "Breach": ("裂痕", "Breach"),
    "Abyss": ("深淵", "Abyss"), "Expedition": ("探險", "Expedition"), "Essences": ("精髓", None),
    "Verisium": ("維里西姆", None),
}
MIN_VOL = 10.0  # 估計交易額太小的不算，避免假價格


def rank(rows):
    out = []
    for t, (name, tab) in MECH.items():
        items = sorted((r for r in rows if r["type"] == t and r.get("vol", 0) >= MIN_VOL and r.get("flag") != "高估"),
                       key=lambda r: -r["div"])
        if not items:
            continue
        top5 = items[:5]
        chg = [r["chg7"] for r in items[:10] if r.get("chg7") is not None]
        out.append({"type": t, "name": name, "tablet": tab, "score": sum(r["div"] for r in top5) / len(top5),
                    "n1": sum(1 for r in items if r["div"] >= 1), "n": len(items),
                    "chg7": sum(chg) / len(chg) if chg else None,
                    "top": [(r["tw"], r["en"], r["div"]) for r in items[:3]]})
    return sorted(out, key=lambda x: -x["score"])


def tablets(lines, m):
    """傳奇碑牌價格（poe.ninja UniqueTablets）。"""
    out = []
    for ln in lines:
        if ln.get("corrupted") or (ln.get("listingCount") or 0) < 3 or (ln.get("primaryValue") or 0) < 0.05:
            continue
        out.append({"name": m.get(ln["name"], ln["name"]), "en": ln["name"], "base": m.get(ln.get("baseType"), ln.get("baseType")),
                    "div": ln.get("primaryValue") or 0, "n": ln.get("listingCount") or 0})
    return sorted(out, key=lambda x: -x["div"])[:8]


def section(mech, tabs, fmt):
    rows = [[f"{i + 1}. {x['name']}", f"{x['score']:.2f} 神聖石", f"{x['n1']} / {x['n']}",
             "-" if x["chg7"] is None else f"{x['chg7']:+.0f}%",
             "、".join(f"{tw}（{fmt(d)}）" for tw, _, d in x["top"])] for i, x in enumerate(mech)]
    rows += [[f"碑牌：{t['name']}", fmt(t["div"]), f"{t['n']} 筆掛單", "-", t["base"] or ""] for t in tabs]
    return ("今天最賺的輿圖機制與碑牌",
            "依各機制前 5 名掉落物的平均價格排序（只算估計交易額 ≥ 10 神聖石、沒被標高估的）。"
            "這是掉落物值多少，不是每小時收益；一般碑牌 poe.ninja 沒有價格，只列傳奇碑牌。",
            ["機制", "前 5 名平均", "≥1 神聖石的物品", "7 日（前 10 名平均）", "最值錢的掉落"], rows)
