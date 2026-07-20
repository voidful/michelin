# 範例

以下皆為合成範例，只用來示範操作。它們不能當 validation 的 human reference。

## zh-TW 行銷文案

### 原稿

> 在當今快速發展的 AI 時代，我們致力於打造一個無縫、直覺且強大的平台，賦能團隊釋放前所未有的生產力。這不只是一項工具，更是一場工作方式的革命。

### 診斷

1. `C01 儀式性開場`：第一句沒有產品資訊。
2. `C03 通用利益`：無縫、直覺、強大、生產力都沒有證據。
3. `C05 假揭露`：「不只是一項工具」是模板收束。
4. `C10 地區與語域`：「賦能」在此台灣產品文案中不自然。

### 完成稿

> 把會議錄音丟進來，系統會整理決議、負責人和期限。團隊可以直接在同一頁確認，不必再回頭翻逐字稿。

## zh-TW 技術狀態更新

### 原稿

> 值得注意的是，目前系統在高併發場景下仍面臨一些挑戰。團隊正在積極推進相關優化，確保服務能夠穩定運行。

### 完成稿

> 目前瓶頸在 Redis 連線池。每秒超過 8,000 個請求時，p95 會從 180 ms 升到 620 ms。後端今天先把 pool size 從 50 調到 120，明天補壓力測試結果。

這個改法需要原文真的有這些數字與行動。若沒有，只能保守改成：

> 高併發時仍會出現延遲。團隊正在檢查 Redis 連線池，測試結果尚未完成。

## English product copy

### Before

> In today's rapidly evolving business landscape, our cutting-edge solution empowers organizations to unlock seamless collaboration and drive meaningful outcomes.

### Diagnosis

- ceremonial opening
- generic transformation language
- no actor, workflow, or evidence

### Revision

> Add a decision to the thread. The owner, deadline, and unresolved questions stay attached to it.

## Design

### 原稿模式

- 深色背景加紫藍光球
- 置中 badge、大標、副標與兩個 CTA
- 下方三張等寬 feature cards
- 每張卡都有漸層 icon tile
- 所有區塊用相同 `rounded-2xl` 與 `shadow-xl`

### 診斷

1. `D01 AI palette stack`：效果組合沒有品牌理由。
2. `D02 Centered hero default`：主要任務與產品證據被模板取代。
3. `D03 Equal feature cards`：三個特點重要度不同，卻被做成同級。
4. `D06 Token monotony`：所有容器使用相同視覺重量。

### Redesign direction

- Hero 左側只保留一個具體主張與主要 CTA。
- 右側直接展示「決議、負責人、期限」的真實產品狀態。
- 最有力的自動整理能力佔較大區塊，另外兩項改成次要行內證據。
- 使用品牌既有墨綠與暖灰，不加 glow。
- 卡片只保留在可操作的任務項目，不包住所有說明。
- 手機版先顯示主張與操作畫面，再顯示次要證據。

## 不好的 humanization

### 錯誤做法

> 說真的，這工具超猛啦！我上週半夜三點親自測了一輪，直接省下兩小時，真的有夠扯 XD

問題：原文沒有這段經歷。口語、錯字與情緒不能取代真實性。

### 正確做法

> 測試流程從 11 步縮成 7 步。這是目前 staging 的結果，production 還沒驗證。
