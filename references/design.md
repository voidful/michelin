# 設計與前端 anti-AI-flavor

設計的 AI 味通常不是某一個顏色或元件。它來自一組沒有 brief 支持的預設決策同時出現。

## 先讀內容，再選形式

設計前回答：

1. 使用者來這裡要完成哪一件事？
2. 哪一份內容最能建立信任？
3. 哪個元素必須第一眼被看到？
4. 什麼資訊可以延後？
5. 品牌要讓人感到精準、親切、保守、實驗、奢華或高效？
6. 哪些競品做法需要避開？
7. 中文與英文的內容長度如何改變版面？

沒有答案時，不要先畫三張卡片。

## 八層 audit

### 1. Concept

- 畫面是否有一句可說清楚的概念？
- 概念是否來自產品、內容或品牌，而不是當季視覺效果？
- 每個效果是否支持同一概念？

### 2. Information architecture

- 主要任務是否在第一層？
- 證據是否靠近主張？
- 頁面是否重複同一種 section，只替換標題與圖片？
- 內容是否因模板被切成不必要的三、六或九項？

### 3. Composition

常見預設：

- badge + centered headline + subcopy + two CTAs + floating mockup
- 三張等寬 feature cards
- 左文右圖、右文左圖輪流複製
- 每一區都有獨立底色與圓角容器

修正方法：

- 讓最強證據成為構圖主角
- 依重要度建立不等比例區域
- 使用對齊、留白與尺度建立群組，不先加外框
- 同一頁允許不同 section grammar，但必須共享 token 與概念

### 4. Typography

- 先調整 hierarchy、line length、line height、weight、tracking 與中英混排
- 避免所有文字只靠一個字型、三個固定字級與灰階建立層級
- 中文正文通常需要比英文更寬鬆的行高
- 中文大標換行要看語意，不要只靠容器寬度隨機折行
- 英文全大寫、寬 tracking 與超小 label 不應直接套到長中文
- 字型選擇要有授權、載入策略與 fallback

### 5. Color and surface

- 不把「紫藍漸層＋深色背景＋霓虹光暈＋玻璃＋漸層字」當成預設科技感套餐
- **警覺會漂移的第二代 AI 預設**：AI 模板指紋會隨年份轉移（2022–2025 常見紫藍漸層與 Inter；2026 常見暖米色 cream 背景＋斜體襯線體 italic-serif hero）。關鍵是對抗「沒有 brief 理由的統計平均」，而不是只背一份過期黑名單
- 不用純黑、純白或灰字配彩色底作為無條件預設
- 一個頁面先定義功能色、品牌色與中性色角色
- 對比先過 WCAG，再談氣氛
- 圓角、邊框與陰影應表達層級或可互動性，不只是裝飾

### 6. Components, functional UI, and full states

- 卡片只用於可獨立操作、選擇、拖動或比較的單位；不要卡片套卡片
- **不只看行銷頁，也要審產品介面**：後台儀表板（dashboard）、表單與表格常見的 AI 模板病包含「重要操作按鈕被埋在多層卡片或選單裡」、「每張 KPI 卡同尺寸卻無主次」、「表格掃讀困難」
- 不要每個標題都配一個圓角 icon tile
- 元件庫只提供可用性起點。交付前要校準 token、密度、文案、狀態與品牌
- **完整狀態覆蓋（不只畫 happy path）**：empty、zero-data、loading、error、disabled、selected、success 與權限不足都要有明確設計與真實文案
- 可配合 [templates/design-brief.yaml](../templates/design-brief.yaml) 鎖定品牌方向、反參考與必測狀態

### 7. Motion

動效只用於：

- 狀態改變
- 因果回饋
- 空間關係
- 注意力引導
- 品牌情緒

避免：

- 所有 section 都用同一個 fade-up
- bounce 或 elastic 作為預設 easing
- 永久漂浮、發光或 parallax
- 動畫 width、height 等造成 layout shift 的屬性
- 沒有 `prefers-reduced-motion` 替代方案

### 8. Proof, localization, and accessibility

- 所有 KPI、logo、評語與媒體引用都要可追溯
- 沒有證據時，不製造社會認同
- 檢查 zh-TW 文案在 320、375、768、1440px 的換行與密度
- 所有互動可用鍵盤完成，焦點可見
- 色彩不是唯一狀態訊號
- 圖片有替代文字，裝飾圖正確標記
- 表單標籤、錯誤與說明要有程式關聯

## Human-made 不等於 handmade noise

不要加入：

- 隨機旋轉、錯位、手寫字與紙張紋理，只為了看起來「有人做」
- 不一致的間距與色碼
- 沒有概念的 collage
- 故意不完美的對齊
- 無法操作的藝術化導航

人類感來自有理由的選擇與取捨，不來自隨機誤差。

## Redesign 操作順序

1. 截圖或盤點現況，列出 3 個最高影響問題。
2. 保存功能、內容、追蹤、SEO、accessibility 與技術限制。
3. 先重建 hierarchy 與 page grammar。
4. 再調整 typography、spacing、surface 與 components。
5. 最後加入圖像與 motion。
6. 在 320、375、768、1024、1440px 實機或瀏覽器檢查。
7. 將新稿與 matched human reference 做匿名盲測。

## Deterministic lint 可抓到什麼

可用靜態規則提示：

- 過度使用 Inter 或單一字型
- 紫藍漸層、暗底 glow、glass stack
- `text-center`、大圓角、shadow、card class 密度過高
- `grid-cols-3` 的 feature default
- `animate-bounce`、overshoot easing、layout transition
- 缺 alt、焦點移除與明顯的 accessibility token 風險

靜態 lint 抓不到：

- 概念是否適合品牌
- hierarchy 是否真的清楚
- 圖像與文案是否形成敘事
- 某個常見模式是否在此 brief 中合理
- 視覺是否有情緒與文化辨識度

因此 deterministic lint 必須和 LLM critique、實機檢查與 blind validation 一起使用。
