# Validation status

檢查日期：2026-07-20。版本：0.2.0。

## 本次已實際通過

- 官方 Agent Skills `skills-ref` 驗證通過。使用 commit `38a2ff82958afee88dadf4831509e6f7e9d8ef4e`，從父目錄驗證 `./michelin`。
- `SKILL.md` 的 `name`、`description`、`compatibility`、metadata 與目錄名稱符合現行格式；全文低於 500 行。
- 本機驗證會檢查 frontmatter、所有本機 Markdown 連結、UTF-8、JSON／JSONL、Python 編譯、單元測試與 MANIFEST file set/checksum。
- `benchmark.schema.json` 與 `judgment.schema.json` 通過 Draft 2020-12 metaschema 檢查；兩份 JSONL template 分別通過對應 schema。
- 兩支工作工具與兩支維護工具都只使用 Python 標準函式庫。
- 14 項單元測試通過。涵蓋文案／前端 lint、code fence、台灣用語、em dash 誤殺防護、A/B 亂序、空／歧義輸入、完整 pair 覆蓋、judge 與 failure family 驗證、Wilson interval、pilot／benchmark gate，以及 deterministic archive round trip。
- `evals/evals.json` 提供 5 個 skill 行為案例，包含 zh-TW audit、protected spans、非母語英文、mixed frontend audit 與學術誠信邊界。
- `scripts/package_skill.py` 會更新 MANIFEST、建立 deterministic ZIP、從 ZIP 重讀每個 payload checksum，再產生 archive SHA-256 檔。

可重跑：

```bash
python3 scripts/package_skill.py --date 2026-07-20
python3 scripts/validate_skill.py --official
```

## 仍需要外部資料或獨立執行

- 尚未以乾淨 context 執行 `evals/evals.json` 的 with-skill 與 baseline 對照；目前只完成 eval 定義與機械驗證，不能宣稱 skill 已在多個 agent/runtime 上提高品質。
- 尚未使用真實且有權使用的 human reference 跑 20 組以上正式 blind benchmark，也沒有至少 2 個獨立 judge ID 的真實 judgment。
- 尚未對真實網站、產品介面、簡報或文件做 375px／1440px 等跨 viewport 視覺盲測與鍵盤／reduced-motion 檢查。
- 目前工作區不是 Git repository，尚未發布到 GitHub、skills registry 或其他公開來源。

## 結論

目前狀態為 `implementation pass / external validation pending`。套件格式、機械檢查、工具、schema、測試與發布包流程已完成；只有需要真實人類參考、獨立 judge、實際介面或跨 runtime 的驗證仍待執行。不得把這個狀態寫成 `pilot pass` 或 `benchmark pass`。
