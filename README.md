# PoE2 每日行情報告

每天台灣時間早上 8 點由 GitHub Actions 自動產生（國際服，資料來源 poe.ninja 經濟 API）。

- 網頁版：https://cyl-jsl.github.io/poe2-daily/
- 最新報告：[reports/latest.md](reports/latest.md)
- 歷史報告：[reports/](reports/)
- 關注清單與撿取門檻：[watchlist.json](watchlist.json)

手動重跑：Actions → 「PoE2 每日行情報告」→ Run workflow。

譯名表 `tw_names.json` 由本機 pob2 離線資料匯出：`python daily_report.py --export-tw`。

## 過濾器疊加規則

每天跟報告一起產生 [docs/overlay.filter](docs/overlay.filter)（網址：https://cyl-jsl.github.io/poe2-daily/overlay.filter）。
只把今天值錢的可堆疊物品升級成 T0／T1／T2，不隱藏任何東西；被官方掛單驗證為「高估」的不升級。

本機套用：`python apply_filter.py`，會把疊加規則接在 NeverSink 過濾器最上方，存成 `Jin-Daily.filter`。

## 網站

https://cyl-jsl.github.io/poe2-daily/ 每天跟報告一起重新產生（`site_builder.py`、`site_system.py`、`web/`）：

- **今日行情**：匯率、關注清單、最值錢 20 項、7 日漲跌、今天的過濾器分級、全部物品搜尋與排序
- **系統架構**：痛點、架構圖、四層處理、每天的使用流程、資料可信度、接下來的規劃
- **歷史**：每天的原始報告
