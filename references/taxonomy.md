# AI 味 taxonomy

這份 taxonomy 用來定位問題，不用來判定作者身分。單一詞彙通常不足以構成 AI 味。問題通常來自多個訊號在同一區域聚集。

## Quick Code Reference (English / 中文速查)

Run `python3 scripts/michelin_lint.py --list-rules` to inspect every deterministic CLI rule ID.

| Code | English | 中文 |
|---|---|---|
| `C01` | Ceremonial opening, meta-commentary, sycophancy | 儀式性開場、元評論與客服式承接 |
| `C02` | Inflated significance or misplaced uncertainty | 意義膨脹或不當弱化 |
| `C03` | Hype & generic transformation jargon | 宣傳腔與通用利益 |
| `C04` | Vague authority / unsourced attribution | 無來源權威與假精確 |
| `C05` | False contrast / reversal template | 二分對照與假揭露 |
| `C06` | Tricolon & over-symmetry | 三段式與過度工整 |
| `C07` | Metronomic rhythm, unclear joins, empty closing | 均勻節奏、關係不清與空泛收束 |
| `C08` | Fake subject / hidden responsibility | 虛假主語與遮責任 |
| `C09` | Abstract noun stacking | 抽象名詞堆疊 |
| `C10` | Translationese, zh-TW locale drift, half-width CJK punctuation | 翻譯腔、地區用語漂移與半形標點 |
| `C11` | Forced voice or imagery, slogans, clichés | 假個性、突兀意象與社群口頭禪 |
| `C12` | Over-formatting (headings, bold, lists, emoji spam) | 過度格式化與 emoji 轟炸 |
| `D01` | AI palette, glow, glass stack, gradient text, shifting 2026 defaults | AI 預設視覺堆疊與漸層字 |
| `D02` | Centered hero default | 置中 hero 預設 |
| `D03` | Equal three-column feature cards | 三張等寬特色卡 |
| `D04` | Card nesting (card inside card) | 卡片套卡片 |
| `D05` | Flat visual hierarchy | 層級扁平 |
| `D06` | Token monotony (identical spacing/radius/shadow) | 間距與圓角單調 |
| `D07` | Default typography / CJK-Latin mismatch | 預設字型與中英排版失配 |
| `D08` | Decorative icon tiles | 裝飾性圖示方塊 |
| `D09` | Motion soup / bounce easing | 動效湯與彈跳預設 |
| `D10` | Fake proof / placeholder metrics | 假證據與佔位數字 |
| `D11` | Untouched component-library residue | 元件庫殘留 |
| `D12` | Responsive shrink, missing `alt`, removed focus, missing UI states | 響應式、無障礙與狀態失敗 |
| `F01` | Missing required literal string (`--require`) | 缺少必留原文或限制 |

## 嚴重度

| 等級 | 判準 | 預設動作 |
|---|---|---|
| `major` | 直接破壞可信度、責任歸屬、任務或視覺辨識度 | 必修 |
| `moderate` | 同段或同畫面聚集後形成模板感 | 優先修 |
| `minor` | 單獨可接受，只在密度高時處理 | 視情境保留 |

## 文案問題族

### C01. 儀式性開場與元評論

**訊號**：先稱讚問題、宣告要分析、重述使用者需求、告訴讀者「以下將」。

**為何像模板**：模型在管理回答流程，而不是直接處理內容。

**修法**：直接進入事實、判斷或動作。

### C02. 意義膨脹或不當弱化

論文同時檢查兩個方向。用實驗結果保證所有場景都有效時，縮小到實際比較範圍。反覆說「無法下結論」卻漏掉已量到的差異時，把差異寫回來。依[主張強度指南](claim-calibration.md)分開判斷觀察和解釋。

**訊號**：把普通事件描述成關鍵轉折、時代浪潮、深遠影響或革命。

**修法**：說明實際改變了什麼、影響誰、何時發生、可以如何觀察。

### C03. 宣傳腔與通用利益

**訊號**：無縫、直覺、強大、全面、創新、賦能、提升效率，但沒有功能與證據。

**修法**：把利益換成使用者行為、時間、錯誤率、步驟或限制。

### C04. 無來源權威與假精確

**訊號**：研究顯示、專家認為、業界普遍相信、許多使用者回饋，卻沒有可追溯來源。

**修法**：補來源、改成有邊界的作者判斷，或刪掉權威外殼。

### C05. 二分對照與假揭露

**訊號**：不是 X，而是 Y；問題不在 X，而在 Y；It is not X. It is Y.

**修法**：多數情況直接說 Y。只有真實對比有分析價值時才保留。

### C06. 三段式與過度工整

**訊號**：所有列表都三項；每段都是觀點、解釋、結論；每節都有同樣長度。

**修法**：逐項找出不同資訊。有三項實質內容就留三項。讓段落功能不同。

### C07. 節奏與句間關係

**訊號**　每段用短金句收尾，或一句用多個 and 把不同人的動作、實測差異和推測串起來。英文標點單獨不能判斷來源。

**修法**　按條件、觀察和解釋分句，保留必要並列、共用條件及直接引語。一般文章依功能判斷。英文論文正文採[第 12 條](academic-en.md)的標點偏好。

### C08. 虛假主語與遮責任

**訊號**：數據告訴我們、市場獎勵、決策浮現、文化轉變、問題被解決。

**修法**：找出真正做決定、付款、觀察、修改或承擔責任的人。

### C09. 抽象名詞堆疊

**訊號**：能力建設、價值實現、體驗提升、策略落地、協作賦能。

**修法**：改成可看到的動作與結果。英文若有多個動作名詞，先核對各自的施事，保留已定義的流程與術語。

### C10. 翻譯腔與地區漂移

**訊號**：長定語鏈、被動句、`基於...透過...來...` 疊加；台灣文案出現不合場景的地區詞。

**修法**：縮短主語，提前動詞，按目標地區重寫而非逐字替換。

### C11. 假個性與突兀意象

**訊號**：硬塞第一人稱、未發生的親身經驗、刻意髒話、網路梗、錯字或語病。

**修法**：查[中文譬喻對照](copy-zh-TW.md)。連前後句說出具體畫面與人物視角，保留有作用的跳接。只改換了場景卻沒增加意思、代替讀者決定感受或遮蔽任務的部分。

### C12. 過度格式化

**訊號**：短文有大量標題、粗體、emoji、分隔線、卡片式條列。

**修法**：格式服務掃讀與任務。能用一段說完時，不建立新層級。

## 設計問題族

### D01. AI palette stack

**訊號**：紫、藍、粉漸層，暗底霓虹，發光球，玻璃效果同時出現。

**修法**：從品牌、內容與媒介選一個色彩邏輯。刪除沒有資訊功能的效果。

### D02. Centered hero default

**訊號**：膠囊 badge、置中大標、兩行副標、兩個 CTA、漂浮 mockup。

**修法**：先問主要行為與最有力證據。依內容選擇產品畫面、資料、敘事或導覽作為主角。

### D03. Equal feature cards

**訊號**：三張等寬卡片，圖示方塊、標題與兩行說明完全同構。

**修法**：依資訊重要度改變尺寸、位置或呈現方式。不是所有特點都值得一張卡。

### D04. Card nesting

**訊號**：頁面背景、區塊、卡片、內卡片與 badge 層層包裝。

**修法**：用留白、對齊、分隔線與字級先建立群組。卡片只用於真的可操作或可移動單位。

### D05. Flat hierarchy

**訊號**：所有元素都醒目，或所有元素都灰；標題、數字、說明與 CTA 競爭。

**修法**：為每個畫面指定主角、輔助證據與背景資訊。

### D06. Token monotony

**訊號**：所有區塊同一 gap、padding、radius、shadow、height。

**修法**：token 仍要一致，但尺寸要對應內容角色。建立少量明確層級。

### D07. Typography default

**訊號**：單一字型與字重撐完整頁面；中文沿用英文追蹤與 line-height；Inter 成為無條件預設。

**修法**：先處理字級、行長、行高、字重與中英混排，再決定字型。

### D08. Decorative icon stack

**訊號**：每個標題上方都有圓角漸層圖示方塊。

**修法**：圖示只在辨識、操作或導覽有價值時保留。

### D09. Motion soup

**訊號**：所有區塊都 fade-up；按鈕彈跳；背景持續漂浮；滑鼠磁吸沒有任務價值。

**修法**：動效只負責狀態、因果、空間關係或品牌情緒。遵守 reduced motion。

### D10. Fake proof

**訊號**：無來源的 99.9%、10K+、假公司 logo、泛用 testimonial。

**修法**：使用真實證據。沒有證據時，改成產品能力或清楚限制。

### D11. Library residue

**訊號**：元件庫預設 radius、灰階、間距、icon 與交互沒有品牌校準。

**修法**：保留可用性，重設 token、層級、文案與狀態。

### D12. Responsive shrink, accessibility & state gaps

**訊號**：手機版只是桌面版縮小，閱讀順序、表格、CTA 與導航沒有重排；`<img>` 缺 `alt`；移除 `outline` 卻未補 `:focus-visible`；對比不足；或只做理想狀態、缺少 empty／loading／error／zero-data 狀態。

**修法**：按手機任務重新排序與裁切（檢查 320 至 430px），補齊 `alt`、鍵盤焦點與完整介面狀態。

## 誤殺防護

以下情況不應只因「常見」就修改：

- 公共服務、醫療、金融與企業系統需要穩定、保守的元件
- 設計 brief 明確要求置中、玻璃、漸層、卡片或特定字型
- 銷售頁與活動頁的明確 CTA 力道、優惠期限、價格與急迫感（屬於功能而非 AI 味）
- 技術文件需要一致句型與術語，方便搜尋與維護
- 學術摘要需要結構明確，但不應因此被口語化
- 品牌本來就以規整、對稱或高密度為識別
- 引文、法規文字、程式碼、介面字串與正式名稱
