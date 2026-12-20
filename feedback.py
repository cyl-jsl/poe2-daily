"""漏撿／賣不掉回饋：讀這個 repo 的 GitHub issue（網站回饋頁開的），隔天自動調整過濾器。

[漏撿] 物品 → 14 天內一律用「關注」樣式標亮；[賣不掉] 物品 → 14 天內不升級。
"""
import datetime as dt
import json
import os
import re
import urllib.request

REPO = "cyl-jsl/poe2-daily"
DAYS = 14
KINDS = {"漏撿": "pin", "賣不掉": "nopick"}


def fetch():
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/issues?state=all&per_page=100",
                                 headers={"User-Agent": "poe2-daily", "Accept": "application/vnd.github+json"})
    tok = os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def parse(issues, today):
    cut = dt.date.fromisoformat(today) - dt.timedelta(days=DAYS)
    out = []
    for i in issues:
        if "pull_request" in i or i.get("state_reason") == "not_planned":
            continue
        m = re.match(r"^\[(漏撿|賣不掉)\]\s*(.+)$", i.get("title", ""))
        day = dt.date.fromisoformat(i["created_at"][:10])
        if not m or day < cut:
            continue
        en = re.search(r"^en:\s*(.+)$", i.get("body") or "", re.M)
        out.append({"kind": KINDS[m.group(1)], "label": m.group(1), "name": m.group(2).strip(),
                    "en": en.group(1).strip() if en else m.group(2).strip(), "date": str(day), "url": i["html_url"],
                    "until": str(day + dt.timedelta(days=DAYS))})
    return out


def apply(rows, fb):
    """在 rows 上標記，回傳要用「關注」樣式標亮的英文名稱。"""
    by = {}
    for r in rows:
        by.setdefault(r["en"], r)
        by.setdefault(r["tw"], r)
    pins = set()
    for f in fb:
        r = by.get(f["en"]) or by.get(f["name"])
        f["found"] = bool(r)
        if not r:
            continue
        if f["kind"] == "pin":
            pins.add(r["en"])
        else:
            r["nopick"] = True
    return pins


def section(fb):
    rows = [[f["label"], f["name"], f["date"], f["until"], "已套用" if f.get("found") else "找不到這個物品"] for f in fb]
    return ("你的回饋（漏撿／賣不掉）",
            f"在網站「回饋」頁送出。漏撿的 {DAYS} 天內在地上用青色標亮；賣不掉的 {DAYS} 天內不升級。",
            ["類型", "物品", "回報日", "有效到", "狀態"], rows or [["-", "目前沒有回饋", "-", "-", "-"]])
