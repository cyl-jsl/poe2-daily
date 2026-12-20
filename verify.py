"""用官方交易所（trade2 exchange）的線上掛單交叉驗證 poe.ninja 的價格。

官方限制：兌換所每 IP 15 秒 5 次、90 秒 10 次、300 秒 30 次；依回傳的 X-Rate-Limit 標頭自動放慢。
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
SEARCH = "https://www.pathofexile.com/api/trade2/search/poe2/{league}"
FETCH = "https://www.pathofexile.com/api/trade2/fetch/{ids}?query={qid}"
GAP = 11.0  # 所有交易 API（兌換所、物品搜尋、取掛單）合計的最小間隔：
# 實測三種端點似乎共用一個沒公開的總限流（約 300 秒 30 次，超過鎖 600 秒），所以統一排隊。
_last = [0.0]


LOG = []  # 每次查詢後的限流狀態（除錯用）
_ready = {}  # 限流政策 → 可以再送的時間


def _pace(headers, key):
    """依官方回傳的 X-Rate-Limit 標頭自動放慢：任一時間窗快滿就等到窗口過去。"""
    rules = (headers.get("X-Rate-Limit-Ip") or "").split(",")
    state = (headers.get("X-Rate-Limit-Ip-State") or "").split(",")
    wait = 0
    for rule, st in zip(rules, state):
        try:
            mx, period, _ = map(int, rule.split(":"))
            cnt, _, penalty = map(int, st.split(":"))
        except ValueError:
            continue
        if penalty:
            wait = max(wait, penalty)
        elif cnt >= mx - 1:
            wait = max(wait, period)
    if wait:
        _ready[key] = max(_ready.get(key, 0), time.time() + wait + 1)


def _req(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"User-Agent": UA, "Content-Type": "application/json"})
    pol = "fetch" if "/fetch/" in url else "search" if "/search/" in url else "exchange"  # 三組各自限流
    for attempt in range(2):
        delay = max(_ready.get(pol, 0), _last[0] + GAP) - time.time()
        if delay > 0:
            if delay > 400:
                raise RuntimeError(f"官方限流要等 {delay:.0f} 秒")
            time.sleep(delay)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                _pace(r.headers, pol)
                LOG.append(f"{pol} {r.headers.get('X-Rate-Limit-Ip-State', '')}")
                return json.load(r)
        except urllib.error.HTTPError as e:
            _pace(e.headers, pol)
            wait = int(e.headers.get("Retry-After", "60"))
            if e.code == 429 and attempt == 0 and wait <= 90:
                time.sleep(wait + 2)
                continue
            if e.code == 429:
                st = e.headers.get("X-Rate-Limit-Ip-State", "")
                raise RuntimeError(f"官方限流 429，要等 {wait} 秒（{st}）") from e
            raise


def search_query(league, query, rates, n=10):
    """任意物品搜尋：按價格排序取最低 n 筆，回傳 (最低價, 最低 5 筆中位數, 掛單總數)，價格單位神聖石。"""
    to_div = {"divine": 1.0, "exalted": 1 / rates["exalted"], "chaos": 1 / rates["chaos"]}
    q = {"query": dict(query, status={"option": "online"}), "sort": {"price": "asc"}}
    q["query"].setdefault("filters", {}).setdefault("trade_filters", {"filters": {"sale_type": {"option": "priced"}}})
    lg = urllib.parse.quote(league)
    d = _req(SEARCH.format(league=lg), q)
    ids = (d.get("result") or [])[:n]
    if not ids:
        return None, None, 0
    f = _req(FETCH.format(ids=",".join(ids), qid=d["id"]))
    prices = sorted(p["amount"] * to_div[p["currency"]] for x in f.get("result") or []
                    for p in [(x.get("listing") or {}).get("price") or {}] if p.get("currency") in to_div)
    if not prices:
        return None, None, d.get("total", 0)
    return prices[0], statistics.median(prices[:5]), d.get("total", len(prices))


def search_ask(league, name, rates):
    """物品搜尋（不在兌換所的東西，例如傳承輔助寶石）：回傳 (最低 5 筆中位數, 掛單總數)。"""
    _, med, total = search_query(league, {"type": name}, rates)
    return med, total


def judge(r, ask, n):
    r["off"], r["off_n"] = ask, n
    if ask and n < 3:
        r["flag"] = "掛單少"
    elif ask:
        ratio = r["div"] / ask
        r["flag"] = "高估" if ratio > 2 else "低估" if ratio < 0.5 else "相符"
    else:
        r["flag"] = "無掛單"


def verify_by_search(league, rows, rates, max_items):
    """傳承輔助寶石：依 poe.ninja 價格由高到低，用物品搜尋驗證前 max_items 項。"""
    gems = sorted((r for r in rows if r.get("type") in NOT_EXCHANGE), key=lambda r: -r["div"])
    done = 0
    for r in gems[:max_items]:
        try:
            ask, n = search_ask(league, r["en"], rates)
        except Exception as e:
            return done, f"中斷（{type(e).__name__}: {str(e)[:60]}）"
        judge(r, ask, n)
        done += 1
    return done, "ok"


def _post(league, have, want):
    body = {"query": {"status": {"option": "online"}, "have": have, "want": [want]},
            "sort": {"have": "asc"}, "engine": "new"}
    return _req(URL.format(league=urllib.parse.quote(league)), body)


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
        if r.get("type") in NOT_EXCHANGE:  # 交給 verify_by_search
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
        judge(r, ask, n)
        done += 1
    return done, status


def carry(rows, prev, prev_date):
    """今天沒驗證到的物品，沿用前一份快照的官方價，用今天的 poe.ninja 價重新判定。"""
    n = 0
    for r in rows:
        if "flag" in r or r["id"] in CORE:
            continue
        p = prev.get((r["type"], r["id"])) if prev else None
        if not p or "off_n" not in p:
            continue
        judge(r, p.get("off"), p.get("off_n", 0))
        r["stale"] = p.get("stale") or prev_date
        n += 1
    return n
