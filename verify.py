"""用官方交易所（trade2 exchange）的線上掛單交叉驗證 poe.ninja 的價格。

官方限制：每 IP 每 15 秒 5 次、90 秒 10 次、300 秒 30 次，所以每次查詢間隔 10 秒。
不登入、不密語、不交易，只讀掛單。
"""
import json
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "poe2-daily-report/0.2"
URL = "https://www.pathofexile.com/api/trade2/exchange/poe2/{league}"
GAP = 11.0


def _post(league, have, want):
    body = json.dumps({"query": {"status": {"option": "online"}, "have": have, "want": [want]},
                       "sort": {"have": "asc"}, "engine": "new"}).encode()
    req = urllib.request.Request(URL.format(league=urllib.parse.quote(league)), data=body,
                                 headers={"User-Agent": UA, "Content-Type": "application/json"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After", "60"))
            if e.code == 429 and attempt == 0 and wait <= 90:
                time.sleep(wait + 2)
                continue
            raise  # 等太久（官方可能鎖 30 分鐘）就放棄驗證，不拖垮排程


CORE = {"divine", "exalted", "chaos"}
NOT_EXCHANGE = {"LineageSupportGems"}


class NotOnExchange(Exception):
    pass


def official_ask(league, item_id, rates, ninja_div, budget):
    """每種通貨分開查（混查時官方按付款數量排序，便宜掛單會被擠掉）。
    回傳 (最低 5 筆的中位數[神聖石], 掛單數, 用掉的查詢次數)。"""
    to_div = {"divine": 1.0, "exalted": 1 / rates["exalted"], "chaos": 1 / rates["chaos"]}
    prices, calls = [], 0
    for cur in ("exalted", "chaos", "divine"):
        if cur == "divine" and ninja_div < 0.5:
            continue  # 便宜物品用神聖石標價的多半是亂標
        if calls >= budget:
            break
        try:
            data = _post(league, [cur], item_id)
        except urllib.error.HTTPError as e:
            if e.code == 400:
                raise NotOnExchange(item_id)
            raise
        finally:
            calls += 1
            time.sleep(GAP)
        for res in (data.get("result") or {}).values():
            for off in (res.get("listing") or {}).get("offers", []):
                ex, it = off.get("exchange", {}), off.get("item", {})
                if ex.get("currency") == cur and it.get("amount"):
                    prices.append(ex["amount"] / it["amount"] * to_div[cur])
    if not prices:
        return None, 0, calls
    prices.sort()
    return statistics.median(prices[:5]), len(prices), calls


def verify(league, rows, rates, ids, max_calls):
    """依序驗證 ids，總查詢次數不超過 max_calls；結果寫進 row["off"]、row["off_n"]、row["flag"]。"""
    by_id = {r["id"]: r for r in rows}
    done, calls, status = 0, 0, "ok"
    for i in ids:
        r = by_id.get(i)
        if not r or i in CORE or "off" in r or "flag" in r:
            continue
        if r.get("type") in NOT_EXCHANGE:  # 用物品搜尋才查得到，兌換所沒有
            r["flag"] = "不在兌換所"
            continue
        if calls + 3 > max_calls:
            status = "已達查詢上限"
            break
        try:
            ask, n, used = official_ask(league, i, rates, r["div"], max_calls - calls)
        except NotOnExchange:
            r["flag"] = "不在兌換所"
            calls += 1
            continue
        except Exception as e:  # 被擋或網路問題：停止驗證，報告註明
            status = f"中斷（{type(e).__name__}: {str(e)[:60]}）"
            break
        calls += used
        r["off"], r["off_n"] = ask, n
        if ask and n < 3:
            r["flag"] = "掛單少"
        elif ask:
            ratio = r["div"] / ask
            r["flag"] = "高估" if ratio > 2 else "低估" if ratio < 0.5 else "相符"
        else:
            r["flag"] = "無掛單"
        done += 1
    return done, status
