# Changelog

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
