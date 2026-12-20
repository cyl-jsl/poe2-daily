# PoE2 每日行情報告

每天台灣時間早上 8 點由 GitHub Actions 自動產生（國際服，資料來源 poe.ninja 經濟 API）。

- 網頁版：https://cyl-jsl.github.io/poe2-daily/
- 最新報告：[reports/latest.md](reports/latest.md)
- 歷史報告：[reports/](reports/)
- 關注清單與撿取門檻：[watchlist.json](watchlist.json)

手動重跑：Actions → 「PoE2 每日行情報告」→ Run workflow。

譯名表 `tw_names.json` 由本機 pob2 離線資料匯出：`python daily_report.py --export-tw`。
