# PoE2 每日行情報告

每天台灣時間早上 8 點由 GitHub Actions 自動產生（國際服，資料來源 poe.ninja 經濟 API）。

- 網頁版：https://cyl-jsl.github.io/poe2-daily/
- 最新報告：[reports/latest.md](reports/latest.md)
- 歷史報告：[reports/](reports/)
- 關注清單與撿取門檻：[watchlist.json](watchlist.json)

手動重跑：Actions → 「PoE2 每日行情報告」→ Run workflow。

譯名表 `tw_names.json` 由本機 pob2 離線資料匯出：`python daily_report.py --export-tw`。

## 安裝（給所有人）

任何職業都能用。需要 Windows、PoE2 國際服，以及 [Python 3](https://www.python.org/downloads/)（安裝時勾選「Add python.exe to PATH」）。

**過濾器資料夾**是「文件」裡的 `My Games\Path of Exile 2`，先開過一次遊戲才會有。

1. **下載 NeverSink**：到 [NeverSink-Filter-for-PoE2](https://github.com/NeverSinkDev/NeverSink-Filter-for-PoE2) 按「Code → Download ZIP」，解壓縮後把裡面的 `.filter` 檔放進過濾器資料夾。
2. **下載本專案**：在本頁按「Code → Download ZIP」，解壓縮到固定的位置。
3. **開啟終端機**：進到解壓縮後的資料夾，在空白處按右鍵 →「在終端中開啟」，依序執行：

   ```powershell
   python -m pip install numpy
   python -m sound.synth
   python apply_filter.py
   ```

   第二行產生音效，只要做一次。第三行產生過濾器，看到「已更新」就是成功。
4. **進遊戲選過濾器**：在「選項」的物品過濾器選 `Humber`。第一次裝音效時，遊戲要重開。

之後想更新行情，就再執行一次 `python apply_filter.py`，並在遊戲裡重新選一次過濾器。

### 改成自己的設定

先複製一份，之後只改 `my.json`；有這個檔案就會優先使用，更新專案也不會蓋掉它：

```powershell
Copy-Item profile\filter.json profile\my.json
```

用記事本打開 `profile\my.json`，改完重新執行 `python apply_filter.py`。

| 想要什麼 | 改哪一項 |
|---|---|
| 顯示多一點或少一點 | `base`：換成其他嚴格度，檔名要跟過濾器資料夾裡的一樣，例如 `NeverSink's filter 2 - 1-REGULAR.filter` |
| 藏掉白裝 | `hide_white_gear`：`true` |
| 藏掉沒插槽的藍裝 | `hide_socketless_magic_gear`：`true` |
| 異界地圖少掉一點東西 | `maps_` 開頭的四項，`false` 或 `0` 是不藏 |
| 完全不想看到的物品 | `hide_items`：填英文名稱，例如 `["Djinn Barya", "Inscribed Ultimatum"]`（巨靈之幣、最後通牒雕刻） |
| 提示自己流派用的基底 | `my_bases`：填基底英文名稱，例如 `["Ruby Ring", "Sapphire Ring"]` |
| 換音效或調音量 | `sounds`：`[音檔, 音量 0-300]`，自己的音檔放進過濾器資料夾 |
| 留著遊戲原本的落地聲 | `mute_drop_sounds`：`false` |
| 不要每日行情 | `overlay_url`：`null` |
| 改過濾器名字 | `output` |

### 自動更新（選用）

在 Windows 工作排程器新增工作，程式填 `conhost.exe`，引數填 `--headless cmd.exe /c "<專案路徑>\apply.cmd"`，執行時不會跳出視窗。結果記在 `apply.log`。

### 常見問題

- **找不到 python**：重新安裝 Python，記得勾選「Add python.exe to PATH」，再重開終端機。
- **找不到基底過濾器**：NeverSink 的 `.filter` 檔沒放對資料夾，或 `base` 的檔名不一樣。
- **聽到的是遊戲內建提示音**：音效檔還沒產生，執行 `python -m sound.synth` 後再執行一次 `python apply_filter.py`，並重開遊戲。
- **新聯盟**：NeverSink 不會自動更新，請重做第 1 步。

## 過濾器

這套過濾器叫 **Humber**：洞穴裡愛撿寶的小生物，寶物越貴，牠哼的旋律越完整。

遊戲裡選的是 `Humber.filter`，由兩部分合併而成：

```
雲端，每天 08:00（GitHub Actions）
  poe.ninja 行情 → 官方掛單查核 → 分級 → docs/overlay.filter

本機，登入時與 08:45 起每 3 小時（Windows 工作排程器「PoE2 過濾器每日更新」→ apply.cmd）
  overlay.filter + NeverSink 3-STRICT → apply_filter.py → Humber.filter
```

更新後要在遊戲「選項 → 介面」的物品篩選器先選別的、再選回 `Humber`；音效檔有換過就重開遊戲。

### 行情疊加規則

每天跟報告一起產生 [docs/overlay.filter](docs/overlay.filter)（網址：https://cyl-jsl.github.io/poe2-daily/overlay.filter）。
只把今天值錢的物品升級，不隱藏任何東西；被官方掛單驗證為「高估」或成交太少的不升級。

- T0：20 神聖石以上
- T1：2 神聖石以上
- T2：[watchlist.json](watchlist.json) 的 `filter_t2_ex` 以上（目前 20 崇高石）

### apply_filter.py 的處理順序

1. 下載 `overlay.filter`，不完整就停止並保留舊檔
2. 依設定插入隱藏白裝、沒插槽藍裝與異界地圖的精簡規則（預設都不藏）；`hide_items` 點名的物品放在整份最上面
3. 把 `my_bases` 的提示放到隱藏稀有裝的規則之前（預設沒有）
4. 剔除 NeverSink 沒有的物品名稱，避免遊戲載入失敗
5. 比對樣式，疊加規則只升級、不降級
6. 套用四層音效，魔鏡獨立一條
7. 關閉所有物品落地聲，寫出 `Humber.filter`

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
| | 自己設定的流派底材 | `chirp` | 110 |

階層依 NeverSink 規則標題的樣式標籤（`!currency_a` 這類）判斷。缺音檔時，該項會退回遊戲內建提示音。

### 模組分工

| 模組 | 只負責什麼 | 檔案 |
|---|---|---|
| 篩選器 | 合併行情規則與 NeverSink，處理顯示與隱藏 | [filter/](filter/) |
| 音效 | 合成音檔、決定哪條規則屬於哪一階、靜音 | [sound/](sound/) |
| 設定 | 嚴格度、隱藏開關、流派底材、每一階的音檔與音量 | 公開預設 [profile/filter.json](profile/filter.json)；自己的 `profile/my.json`（不會上傳） |
| 本機執行入口 | 讀設定、下載行情、依序呼叫上面兩個模組、寫檔 | [apply_filter.py](apply_filter.py) |

篩選器與音效互不呼叫。行情、網站與報告還沒拆分，仍在根目錄；行情規則的價格分級、顏色與字體在 [filter_overlay.py](filter_overlay.py)，關注清單與門檻在 [watchlist.json](watchlist.json)。

### 自由組合搜尋字串

網站的「商人 regex」頁最上面是點一下就複製的卡片，下面可以搜尋詞綴、改門檻、避開不要的，組好後能存成自己的卡片。詞綴目錄在 [regex_mods.py](regex_mods.py)，想加詞綴就照格式加一行；畫面在 [web/composer.js](web/composer.js)。

## 網站

https://cyl-jsl.github.io/poe2-daily/ 每天跟報告一起重新產生（`site_builder.py`、`site_system.py`、`web/`）：

- **今日行情**：匯率、關注清單、最值錢 20 項、7 日漲跌、今天的過濾器分級、全部物品搜尋與排序
- **系統架構**：痛點、架構圖、四層處理、每天的使用流程、資料可信度、接下來的規劃
- **歷史**：每天的原始報告

## 授權

本專案的程式與音效採用 [MIT 授權](LICENSE)。NeverSink 過濾器不包含在內，請依它自己的授權使用；遊戲名稱與物品資料屬於 Grinding Gear Games，本專案與其無關。
