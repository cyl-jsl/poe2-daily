"""不抓行情，用最新的 snapshot 把輿圖玩法頁產生到指定資料夾，給本機預覽用。
用法：python tools/preview_atlas.py <輸出資料夾>，再 python -m http.server <port> --directory <輸出資料夾>"""
import glob
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import atlas_pages  # noqa: E402
import mechanics  # noqa: E402
import site_builder  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
snap = json.load(open(sorted(glob.glob(os.path.join(ROOT, "snapshots", "*.json")))[-1], encoding="utf-8"))
flags = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "docs", "data.json"), encoding="utf-8"))}
rows = [{**r, **{k: flags.get(r["id"], {}).get(k) for k in ("flag", "off", "off_n", "stale")}} for r in snap["rows"]]
one = next(r for r in rows if r["div"])
ctx = {"rows": rows, "ex_per_div": one["ex"] / one["div"], "mech": mechanics.rank(rows)}
for name, title, body in atlas_pages.pages(ctx):
    open(os.path.join(out, name), "w", encoding="utf-8").write(site_builder.page(title, body, "輿圖玩法", "本機預覽"))
open(os.path.join(out, "ledger.html"), "w", encoding="utf-8").write(site_builder.page("記帳", site_builder.ledger_body(ctx), "記帳", "本機預覽"))
shutil.copy(os.path.join(ROOT, "docs", "data.json"), out)
for f in glob.glob(os.path.join(ROOT, "web", "*.*")):
    shutil.copy(f, out)
shutil.copytree(os.path.join(ROOT, "web", "icons"), os.path.join(out, "icons"), dirs_exist_ok=True)
for c in ({"rows": [], "ex_per_div": 300}, {"rows": rows[:3], "ex_per_div": 300, "mech": None}):  # 缺資料也不能壞
    atlas_pages.pages(c)
print("ok", [n for n, _t, _b in atlas_pages.pages(ctx)])
