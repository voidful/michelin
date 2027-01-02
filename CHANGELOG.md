# Changelog

## 0.4.3 - 2027-01-02

- [英文句法與中文譬喻](references/economist-reading.md)綜合《經濟學人》的公開摘錄、摘要和譬喻研究。原刊全文未取得。英文以語意和文類決定標點，論文仍遵守 18 條。中文先指出前後文的關係與情緒落差，再決定是否動筆。
- 新增 `C07.en.and_chain`、`C09.en.action_stack`、`C11.zh.image_stack` 三個文字提示。一般英文冒號、分號和風格詞的提示調低為 minor，避免將標點當成來源證據。保護引文和實物意義的 tapestry。
- 新增 9 項單元測試、8 題行為案例和 [Sims 初測及補測](sims/report-2027-01-02-5.md)。釐清「只診斷」的輸出範圍，保留問題和影響，省略改法。

## 0.4.2 - 2027-01-02

- [英文論文 18 條](references/academic-en.md)將引言的未解問題獨立為第 11 條。交代既有做法的限制，區分其他情境已知的做法和本文任務仍需研究的問題。句子規則順延為第 12 至 18 條。
- 學術模式加入研究問題與截止條件提示，補查句尾 motivating。保留充分的背景、正式的任務提案及有證據的限定語。
- 新增 4 項單元測試、6 題行為案例與 [Sims 重測](sims/report-2027-01-02-4.md)。

## 0.4.1 - 2027-01-02

- 新增[主張強度指南](references/claim-calibration.md)和[七篇 GPT-4 前論文的查讀紀錄](references/claim-sources.md)。分別核對量測、決策、機制、因果與適用條件，保留例外與必要限定。
- `--academic` 新增推論過強、重複限定與籠統自我否定的提示。原本在 `C02.en.evidence_scope` 下的實驗證明用語改由 `C02.en.overclaim` 提示。單獨的 “could potentially” 不再列入新規則。一般模式不啟用這三項提示。
- 補上 5 項單元測試、4 題行為評估，以及 [Sims 同證據改稿與匿名核對](sims/report-2027-01-02-3.md)。

## 0.4.0 - 2027-01-02

- [論文編修 17 條](references/academic-en.md) 先核對內容再處理句子。補上首次定義、比較和控制條件、圖說、貢獻類型、反向大綱、引用查核與作者待確認事項。保留必要背景和有依據的任務提案。
- 論文改稿預設先交一份完成稿。原始數據、術語、條件與比較關係需能回查。缺少證據時在稿外註明。
- 新增選用的 `--academic` 英文檢查與可重複的 `--alias VARIANT CANONICAL`，支援圖說面板標籤、LaTeX 行內公式及多參數引用。加入 7 項單元測試與 4 題稿件行為案例。

## 0.3.2 - 2027-01-02

- 修正英文學術指南的示範，改稿只使用原稿提供的實驗資訊。核對比較方向、條件、信賴區間、引用歸屬與未測項目。
- 新增英文段落首尾提示 `C01.en.empty_framing` 和 `C07.en.empty_summary`。即使零命中也提醒讀回首尾。區分統計術語 leverage 與常見動詞用法。
- 長行的提示顯示命中位置周圍的文字。`--help` 列出目錄掃描範圍及其他副檔名的讀取方式。補充整段數值順序的 `--require` 範例。
- 新增 8 項單元測試和 2 個行為評估案例。[Sims 重測](sims/report-2027-01-02-2.md) 以左右平衡的題包比較合成原稿與修稿。

## 0.3.1 - 2027-01-02

- 新增英文學術寫作與 GPT-4 前（2017–2022）頂會慣例指南 [references/academic-en.md](references/academic-en.md)，整合 ACL／NAACL／EMNLP／ICML／ICLR／NeurIPS 論文結構慣例、2024–2026 實證研究，以及 Threads、X 與小紅書研究社群實作經驗（含 Area Chair 視角先審論點、禁止機械同義詞替換、三步減法與朗讀檢查）。
- 強化英文與學術標點紀律（`SKILL.md`、`references/copy-en.md`、`references/taxonomy.md`）：明確禁止正文濫用句中冒號（`:`）、分號（`;`）、破折號（`—`）與 `(50 = equal)` 這類生硬括號注釋，並嚴格保護學術引用、首次縮寫、統計數據與圖表編號。
- 擴充 `scripts/michelin_lint.py`：支援 `.tex` 檔與 LaTeX 數學式／指令／Markdown 連結遮蔽，新增 7 條低誤殺英文與學術規則（`C01.en.recent_years`、`C02.en.role_inflation`、`C03.en.academic_ai_vocab`、`C07.punctuation.parenthetical_shorthand`、`C07.punctuation.semicolon_prose`、`C07.punctuation.colon_prose`、`C07.punctuation.parentheses_density`）。
- 清理 `scripts/blind_eval.py` 英文報告中的生硬括號注釋，並新增 `evals/evals.json` 第 6 題英文學術摘要改寫案例與 2 組學術英文／LaTeX 誤殺防護單元測試。

## 0.3.0 - 2027-01-02

- 新增完整英文文件 [README.en.md](README.en.md)、英文盲測評審範本 [templates/validator-prompt.en.md](templates/validator-prompt.en.md)、`SKILL.md` 英文速覽與 `references/taxonomy.md` 中英代碼速查表。
- 強化 `scripts/michelin_lint.py`：支援多檔／目錄掃描、`-` stdin、`--ignore` 與行內 `michelin-ignore`、`--list-rules`、`--lang auto|zh-TW|en`、`--format auto`（`.json` 自動輸出 JSON）、中英雙語自動偵測（`bilingual`）、必留文字（`--require`）置頂與通過摘要、帶 `--output` 時印出單行確認與 exit code 說明，並以 HTML 標籤堆疊修正 `D04.web.nested_cards` 誤殺平級卡片問題及修正 CSS `:focus-visible` 誤報。
- 整合 2026–2027 Threads 與 X 社群回饋：新增繁中半形標點（`C10.tw.halfwidth_punct`）、社群雞湯口頭禪聚集（`C11.zh.threads_cliche`）、emoji 轟炸（`C12.structure.emoji_density`）與漸層標題文字（`D01.web.gradient_text`）檢查，並補充銷售頁 CTA 誤殺防護、2026 暖米色＋斜體襯線體預設警覺、完整 UI 狀態覆蓋與後台介面審稿原則。
- 強化 `scripts/blind_eval.py`：補齊子命令 `--help` 說明、`--seed` 改為選填、容許縮排與單行 JSON array、拒絕非標準 `NaN`/`Infinity` 並雙側驗證 schema、新增 `--lang zh-TW` 全繁中報告與原始分顯示、明確區分 `INCOMPLETE`（評審或樣本數未滿）與 `FAIL`（稿件未過關）、新增給 Excel／Google Sheets 評審用的 `export-csv`／`import-csv` 轉換指令，並將 `evals/judgments.template.jsonl` 補為 3 位範本評審讓 README 冒煙測試直接跑通。
- 補齊 `templates/voice-profile.yaml` 與 `templates/design-brief.yaml` 的填寫尺規、選項與使用流程說明，同步更新 `VALIDATION.md` 與 `MANIFEST.json`。

## 0.2.2 - 2026-12-29

- 改寫與新撰稿件附上決策清單，列出代使用者決定的事，影響最大的排最前面。每項編號，備選標字母，回「1b、2a」就能改。

## 0.2.1 - 2026-12-27

- 防止 lint 與盲測工具把輸入檔覆寫成報告、題目或答案。
- 以可重複的 `--require` 檢查改稿後必須原樣保留的字串。

## 0.2.0 - 2026-07-20

- 以官方 `skills-ref` 實際驗證 skill 格式。
- 新增官方建議格式的 skill 行為 eval cases，與 blind benchmark 分開。
- 加嚴 blind eval 的空資料、欄位、pair 覆蓋、failure family 與 evidence 驗證。
- 修正 pilot 的預設 judgment 數，並在報告中列出 key 覆蓋與 hard-fail pair。
- 擴充 TypeScript、JavaScript 與 Astro 前端 lint，降低單一 em dash 的誤殺。
- 新增本機驗證、deterministic ZIP、archive 重驗與 SHA-256 產生工具。
- 明確區分一般交付、pilot 與正式 benchmark 狀態，禁止同一 context 自評自證。

## 0.1.0 - 2026-07-20

- 建立 `michelin` 核心 skill。
- 加入台灣繁體中文與英文文案規則。
- 加入視覺設計、前端與混合媒介 audit。
- 加入 protected spans、fidelity gate 與 residual audit。
- 加入匿名 A/B validation loop、ratchet 與 rollback。
- 加入標準函式庫版本的文字／HTML lint 與盲測計分工具。
- 加入 benchmark schema、validator prompt、voice profile 與 design brief 模板。
