# Changelog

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
