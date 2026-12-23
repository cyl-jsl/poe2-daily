# PoE2 每日行情報告

每天台灣時間早上 8 點由 GitHub Actions 自動產生（國際服，資料來源 poe.ninja 經濟 API）。

- 網頁版：https://cyl-jsl.github.io/poe2-daily/
- 最新報告：[reports/latest.md](reports/latest.md)
- 歷史報告：[reports/](reports/)
- 關注清單與撿取門檻：[watchlist.json](watchlist.json)

手動重跑：Actions → 「PoE2 每日行情報告」→ Run workflow。

譯名表 `tw_names.json` 由本機 pob2 離線資料匯出：`python daily_report.py --export-tw`。

## 過濾器

這套過濾器叫 **Humber**：洞穴裡愛撿寶的小生物，寶物越貴，牠哼的旋律越完整。

遊戲裡選的是 `Jin-Humber.filter`，由兩部分合併而成：

```
雲端，每天 08:00（GitHub Actions）
  poe.ninja 行情 → 官方掛單查核 → 分級 → docs/overlay.filter

本機，登入時與 08:45 起每 3 小時（Windows 工作排程器「PoE2 過濾器每日更新」→ apply.cmd）
  overlay.filter + NeverSink 3-STRICT → apply_filter.py → Jin-Humber.filter
```

更新後要在遊戲「選項 → 介面」的物品篩選器先選別的、再選回 `Jin-Humber`；音效檔有換過就重開遊戲。

### 行情疊加規則

每天跟報告一起產生 [docs/overlay.filter](docs/overlay.filter)（網址：https://cyl-jsl.github.io/poe2-daily/overlay.filter）。
只把今天值錢的物品升級，不隱藏任何東西；被官方掛單驗證為「高估」或成交太少的不升級。

- T0：20 神聖石以上
- T1：2 神聖石以上
- T2：[watchlist.json](watchlist.json) 的 `filter_t2_ex` 以上（目前 20 崇高石）

### apply_filter.py 的處理順序

1. 下載 `overlay.filter`，不完整就停止並保留舊檔
2. 插入「隱藏白裝與沒插槽藍裝」
3. 把構築底材規則移到 NeverSink 隱藏稀有裝之前
4. 剔除 NeverSink 沒有的物品名稱，避免遊戲載入失敗
5. 比對樣式，疊加規則只升級、不降級
6. 套用四層音效，魔鏡獨立一條
7. 關閉所有物品落地聲，寫出 `Jin-Humber.filter`

### 四層音效

整套用同一段旋律，越貴重唱得越完整、越大聲；越常掉的越短越小聲。沒列出的掉落（金幣、蛻變石等）一律無聲。

| 層級 | 掉落 | 音檔（`jin-cute-*.wav`） | 音量 |
|---|---|---|---|
| 1 大獎 | 魔鏡 | `mirror` | 300 |
| | S 級通貨、最高價傳奇、20 級未切割寶石、行情 T0 | `epic-s` | 300 |
| 2 高價 | A 級通貨、高價傳奇、高價做裝底材、行情 T1 | `epic-a` | 270 |
| 3 看一眼 | 行情 T2、關注清單 | `sparkle` | 220 |
| | 可能值錢或特殊的傳奇 | `question` | 220 |
| | B 級以上稀有底材、頂級未鑑定裝 | `chirp` | 200 |
| 4 背景 | 任務物品、不認得的新物品 | `dingdong` | 200 |
| | B → C → D 級通貨 | `drop-b`、`drop-c`、`drop-d` | 180、150、120 |
| | 頂級特殊地圖與 T16 → T15 → 較低階地圖 | `bell-high`、`bell`、`tok` | 180、150、120 |
| | 普通傳奇與 C 級底材 → 低價傳奇 | `xylo`、`xylo-low` | 160、120 |
| | 構築底材 | `chirp` | 110 |

階層依 NeverSink 規則標題的樣式標籤（`!currency_a` 這類）判斷。缺音檔時，該項會退回遊戲內建提示音。

### 想改什麼看哪裡

| 想改 | 檔案 |
|---|---|
| 價格分級、顏色、字體 | [filter_overlay.py](filter_overlay.py) |
| 掉落對應的音效與音量、隱藏規則、基底過濾器 | [apply_filter.py](apply_filter.py) |
| 音效本身 | [make_sounds.py](make_sounds.py) |
| 關注清單、撿取門檻、行情 T2 門檻 | [watchlist.json](watchlist.json) |

### 換電腦或更新 NeverSink

以下的「過濾器資料夾」是「文件」裡的 `My Games\Path of Exile 2`。

1. 從 [NeverSink-Filter-for-PoE2](https://github.com/NeverSinkDev/NeverSink-Filter-for-PoE2) 下載，把 `.filter` 檔放進過濾器資料夾。NeverSink 本體不會自動更新，新聯盟前要手動重做這一步。
2. 產生音效（需要 `numpy`）：`python make_sounds.py "<過濾器資料夾>"`。只更新 NeverSink 時可略過。
3. 合併：`python apply_filter.py`，輸出要有「四層音效：N 條規則」。
4. 換電腦時，在 Windows 工作排程器建立定時工作執行 `apply.cmd`。程式填 `conhost.exe`、引數填 `--headless cmd.exe /c "<專案路徑>\apply.cmd"`，執行時就不會跳出視窗。

## 網站

https://cyl-jsl.github.io/poe2-daily/ 每天跟報告一起重新產生（`site_builder.py`、`site_system.py`、`web/`）：

- **今日行情**：匯率、關注清單、最值錢 20 項、7 日漲跌、今天的過濾器分級、全部物品搜尋與排序
- **系統架構**：痛點、架構圖、四層處理、每天的使用流程、資料可信度、接下來的規劃
- **歷史**：每天的原始報告
