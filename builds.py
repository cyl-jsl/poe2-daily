"""poe.ninja 公開的構築統計（build-index-state）：各升華職業占比與走勢。

poe.ninja 的技能、裝備使用率是受保護的端點，不抓；這裡只用公開資料。
"""
import json
import os
import urllib.request

URL = "https://poe.ninja/poe2/api/data/build-index-state"
UA = "poe2-daily-report/0.2"
# 港台官方名稱，取自遊戲繁中資料
CLASS_TW = {
    "Master at Arms": "萬兵之主", "Acolyte of Chayula": "夏烏拉侍僧", "Infiltrator": "潛伏者", "Deadeye": "銳眼",
    "Gemling Legionnaire": "古靈軍團", "Infernalist": "獄火師", "Titan": "泰坦", "Assassin": "刺客",
    "Blood Mage": "血法師", "Knight": "斷罪驍騎", "Invoker": "祈靈者", "Pathfinder": "追獵者", "Lich": "巫妖",
    "Witchhunter": "女巫獵人", "Warbringer": "戰爭使者", "Stormweaver": "風暴編織者", "Chronomancer": "時空幻術師",
    "Tactician": "智勇軍師", "Smith of Kitava": "奇塔弗工匠", "Amazon": "亞馬遜", "Ritualist": "儀式行者",
    "Disciple of Varashta": "瓦拉什塔門徒", "Oracle": "先知", "Shaman": "薩滿", "Spellblade": "魔刃", "Druid": "德魯伊",
}


def fetch(league):
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    for lb in data.get("leagueBuilds", []):
        if lb.get("leagueName") == league:
            return {"total": lb.get("total"), "url": lb.get("leagueUrl"),
                    "classes": [{"en": s["class"], "tw": CLASS_TW.get(s["class"], s["class"]),
                                 "pct": s["percentage"], "trend": s.get("trend", 0)}
                                for s in lb.get("statistics", [])]}
    return None


def with_change(root, today, cur):
    """跟前一份快照比，算每個職業的百分點變化。"""
    if not cur:
        return cur
    d = os.path.join(root, "snapshots")
    files = sorted(f for f in os.listdir(d) if f.endswith(".json") and f[:10] < today) if os.path.isdir(d) else []
    prev = {}
    for f in reversed(files):
        b = json.load(open(os.path.join(d, f), encoding="utf-8")).get("builds")
        if b:
            prev = {c["en"]: c["pct"] for c in b["classes"]}
            cur["prev_date"] = f[:10]
            break
    for c in cur["classes"]:
        c["delta"] = c["pct"] - prev[c["en"]] if c["en"] in prev else None
    return cur
