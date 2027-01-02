# Validation status

檢查日期：2027-01-02。版本：0.3.1。

> **English summary**: Status is `implementation pass / external validation pending`. All local checks (`python3 scripts/validate_skill.py` — frontmatter, Markdown links, UTF-8, JSON/JSONL, Python compile, 30 unit tests, and SHA-256 `MANIFEST.json`) pass with Python 3 standard library only. Real-world human-reference blind benchmarks (`>= 20` pairs), cross-runtime with-skill vs. baseline evals, and real-device visual audits remain external validation steps.

## 本次已實際通過

- `SKILL.md` 的 `name`、`description`、`compatibility`、metadata 與目錄名稱符合 Agent Skills 現行格式；全文低於 500 行。
- 本機驗證 `python3 scripts/validate_skill.py` 通過，完整檢查 frontmatter、所有本機 Markdown 連結、UTF-8、JSON／JSONL、Python 編譯、30 項單元測試與 `MANIFEST.json` file set／SHA-256 checksum。
- 兩支工作工具（`scripts/michelin_lint.py`、`scripts/blind_eval.py`）與兩支維護工具（`scripts/validate_skill.py`、`scripts/package_skill.py`）均只使用 Python 3 標準函式庫。
- 單元測試涵蓋：台灣繁中／英文／雙語自動偵測、Threads／X／小紅書社群與英文學術寫作規則（`:`、`;`、`(50 = equal)`、post-2023 風格詞與 `.tex`／LaTeX 數學式／引用零誤殺防護）、HTML 真正巢狀卡片與平級卡片誤殺防護、CSS `:focus-visible` 誤殺防護、多檔／目錄掃描與 `--ignore`／行內忽略、`--require` 置頂與摘要、`--output` 覆寫防護與自動 `.json` 輸出、`blind_eval.py` 縮排 JSON 與選填 `--seed`、`INCOMPLETE` 與 `FAIL` 分離、`--lang zh-TW` 報告、Wilson interval、pilot／benchmark gate，以及 deterministic ZIP archive round trip。
- `evals/evals.json` 提供 6 個 skill 行為案例，包含 zh-TW audit、protected spans、非母語英文、mixed frontend audit、學術誠信邊界與 ACL／ICLR 英文摘要改寫。
- `scripts/package_skill.py` 會更新 `MANIFEST.json`、建立 deterministic ZIP、從 ZIP 重讀每個 payload checksum，再產生 archive SHA-256 檔。
- 專案已建立為 Git repository（`voidful/michelin`）。

可重跑：

```bash
python3 scripts/package_skill.py --date 2027-01-02 --output-dir /tmp/michelin-dist
python3 scripts/validate_skill.py
```

若本機已安裝 `uvx` 且可連網，可加上 `--official` 連同官方 `skills-ref` 一併檢查。

## 仍需要外部資料或獨立執行

- 尚未以乾淨 context 對多個真實 agent/runtime 執行 `evals/evals.json` 的 with-skill 與 baseline 對照；模擬使用者檢驗（`sims`）可驗證流程與工具可用性，但不能取代真實人類評估。
- 尚未使用真實且有權使用的 human reference 跑 20 組以上正式 blind benchmark，也沒有至少 2 個獨立真人 judge 的正式評分紀錄。
- 尚未對真實網站、產品介面、簡報或文件做 375px／1440px 等跨 viewport 視覺盲測與實機鍵盤／reduced-motion 檢查。

## 結論

目前狀態為 `implementation pass / external validation pending`。套件格式、雙語文件、靜態檢查與盲測工具、schema、單元測試與發布包流程皆已通過本機驗證；只有需要真實人類參考、獨立真人評審、實際介面或跨 runtime 的驗證仍待執行。不得把這個狀態寫成 `pilot pass` 或 `benchmark pass`。
