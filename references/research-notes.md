# 研究來源與設計取捨

整理日期：2027-01-02（0.1.0–0.2.0 來源整理於 2026-07-20；0.3.0 社群來源整理於 2027-01-02）。

本文件記錄 `michelin` 的方法來源。它只做摘要與再設計，不複製各專案完整規則。使用時仍應查看原專案授權與最新版本。

## 0.4.3 的英文句法與中文譬喻

[公開引文、二手整理與譬喻研究](economist-reading.md)逐一標記查讀範圍。下方早期社群專案對英文標點的建議是設計沿革。現行版依文類與語意判斷，不依分號或破折號推論作者身分。中文譬喻另看語境、聲音與情緒，不能拿英文新聞的統計來套用。

## 0.4.1 的英文論文實例

[查讀紀錄](claim-sources.md)逐篇列出七份 GPT-4 前的論文版本、證據位置，以及小紅書、Threads 和 X 可取得的公開存檔或二手筆記。這次未直接存取原貼。下方舊版的社群摘要留作設計沿革。[主張強度指南](claim-calibration.md)以稿件本身的比較、條件及推論依據決定語氣。

## 2026–2027 社群與開源專案綜合（Threads、X 與 GitHub）

| 來源／專案 | 採用的核心想法 | Michelin 的調整 |
|---|---|---|
| `Raymondhou0917/speak-human-tw`（1.3k+ stars） | 繁體中文半形標點檢查、emoji 轟炸＋勸誡收尾、銷售頁誤殺防護（保護 CTA 力道、價格與期限）、改動前先列清單確認 | 整合為低誤殺的結構與在地規則，並保持跨媒介與獨立盲測定位 |
| `blader/humanizer`（86k+ stars） | 跨多平台 agent 安裝說明（含無終端機貼上法）、原稿缺少具體資訊時直接指出缺什麼而不虛構 | 強化 `README.en.md` / `README.md` 多平台安裝與缺事實誠實原則 |
| `pbakaus/impeccable`（135k+ stars）與 `funboy322/avoid-ai-design` | 漸層標題文字（`bg-clip-text text-transparent`）等前端模板訊號、deterministic lint 與設計詞彙互補 | 新增 `D01.web.gradient_text` 與中文化設計提示，不把單一美學設為絕對禁止 |
| `samber/cc-skills`（`frontend-design-deslop`） | 指出 AI 設計指紋會隨年份漂移（2022–2025 紫藍漸層 → 2026 暖米色＋斜體襯線體 hero），核心是對抗無理由的統計平均 | 納入 `SKILL.md`、`references/design.md` 與 `templates/design-brief.yaml` |
| `Krirox/anti-ai-slop-skills` 與 `LeoStehlik/no-slop-ui` | 完整 UI 狀態覆蓋（empty／loading／error／zero-data）、將反模板檢驗延伸到 dashboard、表單與表格 | 納入設計正向目標、`D12` 定義與 `design-brief.yaml` |
| 台灣 Threads 2026 AI 文討論與朱宥勳「AI 腔」分析 | 點出「穩、撐、懂」「接住」「底層邏輯」等社群雞湯口頭禪、過度破折號與「假對照」濫用 | 採聚集門檻（`>= 2` 類口頭禪才觸發 `C11.zh.threads_cliche`）降低誤殺 |
| 早期英文標點編輯建議（`harshaneel/humanize`、`Aboudjem/humanizer-skill`、`conorbronsdon/avoid-ai-writing`、`OmShiv/39-humanizer`） | 系統整理英文句中冒號（`:`）、分號（`;`）、破折號（`—`）與生硬括號注釋（如 `(50 = equal)`）對讀者造成的機械感，並強調保留原始數字、引用與論證強度 | 納入 `references/copy-en.md`、`references/academic-en.md` 與 `michelin_lint.py` 低誤殺靜態檢查（排除引用與 `(p = 0.01)` 統計記法） |
| 學術英文用語與句法的參考線索 | [Kobak 等人的摘要研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC12219543/)、[Reinhart 等人的語體研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC11874169/) 與 [Geng 和 Trotta 的用詞變化研究](https://aclanthology.org/2025.findings-acl.657/) 可供追查。這些是提供的閱讀線索，本版未獨立核實各研究的比率或效果量。 | 語料層級的趨勢不能判定單篇文章的作者。學術編修的 18 條是實務建議，數值門檻不當作通過條件。 |
| 小紅書論文投稿社群與 `adongwanai/adong-skills`（`vibe-paper-deai`） | 先用 Area Chair 視角拿掉膨脹主張與空泛消融再潤色；禁止機械同義詞替換破壞專有名詞；三步減法（刪無數據空評、拆過長嵌套從句與多餘被動、朗讀刪掉順口卻無資訊的句子）；避免「改得更高級」這類模糊 prompt | 納入 [references/academic-en.md](academic-en.md) 實作流程與 `SKILL.md` 學術英文校準，並明訂不得更動任何實驗事實與引用 |

原始連結：

- https://github.com/Raymondhou0917/speak-human-tw
- https://github.com/blader/humanizer
- https://github.com/pbakaus/impeccable
- https://github.com/funboy322/avoid-ai-design
- https://github.com/samber/cc-skills/blob/main/skills/frontend-design-deslop/SKILL.md
- https://github.com/Krirox/anti-ai-slop-skills
- https://github.com/LeoStehlik/no-slop-ui
- https://github.com/conorbronsdon/avoid-ai-writing
- https://github.com/Aboudjem/humanizer-skill
- https://github.com/OmShiv/39-humanizer
- https://harshaneel.github.io/humanize/
- https://github.com/adongwanai/adong-skills
- https://aclanthology.org/2025.findings-acl.657.pdf
- https://openreview.net/forum?id=fiohEI16sf
- https://arxiv.org/html/2610.11355v2

## 初始研究專案（0.1.0–0.2.0）

| 專案 | 採用的核心想法 | Michelin 的調整 |
|---|---|---|
| `leonxlnx/taste-skill` | 先讀 brief、依受眾選設計語言、主動避開模型預設美學 | 擴大到文案、文件與跨媒介，並加入盲測 |
| `kevintsai1202/Humanizer-zh-TW` | AI 寫作模式分類、保留原意、節奏與具體性 | 改成台灣用語優先，減少「注入靈魂」造成的假經歷風險 |
| `hardikpandya/stop-slop` | 結構反模式、直接性、節奏、信任與密度評分 | 不採用「所有副詞／被動都刪」的絕對規則，保留情境例外 |
| `hylarucoder/ai-flavor-remover` | 先診斷，再按結構、句式、詞語與細節處理 | 不採用 detector 降分作主要成功宣稱 |
| `MrGeDiao/shuorenhua` | protected spans、場景分流、Tier、scope、保真回讀與 residual audit | 延伸到 zh-TW、英文與視覺設計；採用匿名盲測 |
| `alchaincyf/nuwa-skill` | 表達 DNA、反模式、誠實邊界、獨立子 agent 測試與雙 reviewer 精煉 | 轉成 voice / design profile，禁止靠 catchphrase 猜作者 |
| `itallstartedwithaidea/writing-agent` | profile、writer、QA、adapter、polish 與 revision loop | 保留多階段管線；捨棄以 detector evasion 為核心的表述 |
| `hello-simpleai/chatgpt-comparison-detection` | 中英文 human vs. ChatGPT 對照資料與多種 detector 形式 | 視為歷史 baseline，不假設舊模型能代表 2026 產出 |
| `OUBIGFA/De-AI-Prompt-Enhancer-Writer-Booster-SKILL` | 結構優先、硬門檻、樣本蒸餾與 style lint | 取消過度固定的詞頻預算，改用場景化 lint 與 false-positive guard |
| `YuchuanTian/AIGC_text_detector` | 多尺度、中英文與短文本 detector | 僅作外部診斷選項，不當 ground truth |

原始連結：

- https://github.com/leonxlnx/taste-skill
- https://github.com/kevintsai1202/Humanizer-zh-TW
- https://github.com/hardikpandya/stop-slop
- https://github.com/hylarucoder/ai-flavor-remover
- https://github.com/MrGeDiao/shuorenhua
- https://github.com/alchaincyf/nuwa-skill
- https://github.com/itallstartedwithaidea/writing-agent
- https://github.com/hello-simpleai/chatgpt-comparison-detection
- https://github.com/OUBIGFA/De-AI-Prompt-Enhancer-Writer-Booster-SKILL
- https://github.com/YuchuanTian/AIGC_text_detector

## 額外設計來源

### Impeccable

提供 deterministic frontend anti-pattern catalog。可偵測 overused font、flat type hierarchy、icon tile、gradient text、AI palette、nested cards、monotonous spacing、everything centered、bounce easing、contrast 與 line length 等問題。

- https://github.com/pbakaus/impeccable

Michelin 採用「deterministic lint + LLM critique」分層，但不把任何常見美學設成無條件禁用。

## Agent Skills 格式

`SKILL.md` 只保留工作流程與判斷核心。較長 taxonomy、語言規則、設計準則與 validation protocol 放在 `references/`，工具放在 `scripts/`。

- https://agentskills.io/specification
- https://agentskills.io/skill-creation/best-practices
- https://agentskills.io/skill-creation/evaluating-skills

0.2.0 另依官方 eval 建議加入 `evals/evals.json`，用 realistic prompt、expected output 與 assertions 測 skill 行為。這組 eval 與 candidate 對 human reference 的匿名 blind benchmark 分開，避免把「skill 有效」與「單一完成稿來源難辨」混成同一個結論。

## Detector 的科學邊界

### Sadasivan et al. 2023

研究指出多種 detector 對遞迴改寫與 spoofing 有脆弱性，並從分布距離說明可靠偵測的根本限制。

- https://arxiv.org/abs/2303.11156

### RAID, ACL 2024

RAID 包含多模型、多領域、不同 decoding 與 adversarial attacks。研究發現 detector 會受未見模型、sampling 與攻擊影響。

- https://aclanthology.org/2024.acl-long.674/

### Liang et al. 2023

研究發現多個 GPT detector 會把非母語英文誤判為 AI。這也是 Michelin 禁止用 detector 迫使作者改成單一母語風格的理由。

- https://arxiv.org/abs/2304.02819

## 採用的驗證原則

1. 生成者與 validator 分離。
2. A/B 匿名、亂序與 matched comparison。
3. 同時評 origin、品質、brief fit、locale、保真與 hard fails。
4. detector 只能補充，不可替代人類／模型盲評。
5. 失敗時回傳 failure family，只改局部。
6. 維持 ratchet。新版本不得讓已通過項目退步。
7. 報告限定在本次 benchmark，不做絕對來源宣稱。
