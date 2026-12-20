"""實況主與攻略頻道：讀 YouTube 公開 RSS，找最近 7 天的 PoE2 影片，從標題辨識升華職業與技能。"""
import collections
import datetime as dt
import json
import os
import re
import time
import urllib.request
import xml.etree.ElementTree as ET

import builds

POE2 = re.compile(r"(?i)poe\s*2|path of exile 2|流亡黯道|流放之路|\b1\.0\b")
NS = {"a": "http://www.w3.org/2005/Atom"}


def _feed(cid):
    req = urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}",
                                 headers={"User-Agent": "poe2-daily"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return ET.fromstring(r.read())


def _terms(root):
    skills = json.load(open(os.path.join(root, "skills_tw.json"), encoding="utf-8"))
    cls = builds.CLASS_TW  # 只算升華職業；基礎職業名稱太常見（例如「戰士圖騰」）
    terms = [(en, tw, "class") for en, tw in cls.items()]
    terms += [(en, tw, "skill") for en, tw in skills.items() if len(en) >= 6]
    return terms


def _match(title, terms):
    hit = []
    for en, tw, kind in terms:
        if re.search(rf"(?i)\b{re.escape(en)}\b", title) or (len(tw) >= 2 and tw in title):
            hit.append((tw, kind))
    return hit


def run(root, today, days=7):
    cfg = json.load(open(os.path.join(root, "streamers.json"), encoding="utf-8"))
    terms = _terms(root)
    cut = dt.date.fromisoformat(today) - dt.timedelta(days=days)
    vids, errs = [], 0
    for ch in cfg["channels"]:
        try:
            feed = _feed(ch["id"])
        except Exception:
            errs += 1
            continue
        for e in feed.findall("a:entry", NS):
            title = e.findtext("a:title", "", NS)
            day = (e.findtext("a:published", "", NS) or "")[:10]
            if not day or dt.date.fromisoformat(day) < cut or not POE2.search(title):
                continue
            link = e.find("a:link", NS).get("href")
            vids.append({"ch": ch["name"], "region": ch["region"], "date": day, "title": title, "url": link,
                         "tags": _match(title, terms)})
        time.sleep(0.5)
    vids.sort(key=lambda v: v["date"], reverse=True)
    cnt = collections.Counter()
    for v in vids:
        for tw, kind in set(v["tags"]):
            cnt[(tw, kind)] += 1
    return {"videos": vids[:40], "top": cnt.most_common(15), "channels": len(cfg["channels"]), "errors": errs, "days": days}


def section(st):
    rows = [[f"{tw}（{'職業' if k == 'class' else '技能'}）", str(n)] for (tw, k), n in st["top"]]
    return ("實況主最近在玩什麼",
            f"追蹤 {st['channels']} 個國內外頻道的 YouTube 公開 RSS，最近 {st['days']} 天共 {len(st['videos'])} 支 PoE2 影片；"
            "從標題辨識升華職業與技能，標題沒寫的辨識不到。",
            ["被提到的職業／技能", "影片數"], rows or [["（標題裡沒辨識到）", "-"]])
