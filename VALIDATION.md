# Validation status

檢查日期：2027-01-02。版本：0.4.3。

> **English summary**: Status is `implementation pass / external validation pending`. All local checks (`python3 scripts/validate_skill.py` — frontmatter, Markdown links, UTF-8, JSON/JSONL, Python compile, 63 unit tests, and SHA-256 `MANIFEST.json`) pass with Python 3 standard library only. Real-world human-reference blind benchmarks (`>= 20` pairs), cross-runtime with-skill vs. baseline evals, and real-device visual audits remain external validation steps.

## 本次已實際通過

- `SKILL.md` 的 `name`、`description`、`compatibility`、metadata 與目錄名稱符合 Agent Skills 現行格式；全文低於 500 行。
- 本機驗證 `python3 scripts/validate_skill.py` 通過，完整檢查 frontmatter、所有本機 Markdown 連結、UTF-8、JSON／JSONL、Python 編譯、63 項單元測試與 `MANIFEST.json` file set／SHA-256 checksum。
- 兩支工作工具（`scripts/michelin_lint.py`、`scripts/blind_eval.py`）與兩支維護工具（`scripts/validate_skill.py`、`scripts/package_skill.py`）均只使用 Python 3 標準函式庫。
- 單元測試涵蓋：台灣繁中／英文／雙語自動偵測、Threads／X／小紅書社群與英文學術寫作規則（`:`、`;`、`(50 = equal)`、post-2023 風格詞與 `.tex`／LaTeX 數學式／引用零誤殺防護）、HTML 真正巢狀卡片與平級卡片誤殺防護、CSS `:focus-visible` 誤殺防護、多檔／目錄掃描與 `--ignore`／行內忽略、`--require` 置頂與摘要、`--output` 覆寫防護與自動 `.json` 輸出、`blind_eval.py` 縮排 JSON 與選填 `--seed`、`INCOMPLETE` 與 `FAIL` 分離、`--lang zh-TW` 報告、Wilson interval、pilot／benchmark gate，以及 deterministic ZIP archive round trip。
- `evals/evals.json` 提供 30 個 skill 行為案例，包含 zh-TW audit、protected spans、非母語英文、mixed frontend audit、學術誠信邊界、ACL／ICLR 英文摘要改寫、資訊不足、信賴區間、引言、比較、圖說、群組範圍、過度防禦、正式證明、等效性、引言未解問題、時間界線、英文長句與中文譬喻。
- `scripts/package_skill.py` 會更新 `MANIFEST.json`、建立 deterministic ZIP、從 ZIP 重讀每個 payload checksum，再產生 archive SHA-256 檔。
- 專案已建立為 Git repository（`voidful/michelin`）。

## 0.4.3 英文長句與中文譬喻

新增 9 項單元測試及第 23 至 30 題。[Sims 模擬使用者重測](sims/report-2027-01-02-5.md)首次匿名核對通過 7/8，兩段對照逐字保留。只要診斷時多給了修法，已釐清指示。原模擬編輯和讀者具名補測該題通過。新舊版 CLI 的提示另列，提示數不能衡量改稿品質。

用[七篇早期論文](references/claim-sources.md)的全文轉錄檢查兩條英文新規則。初版錯把 RoBERTa 論文介紹 GLUE 資料切分、伺服器和評估的並列當成長串子句。增加後續主語或動詞的檢查後，七份轉錄都沒有觸發這兩條提示。這些論文參與了規則調整，不能當獨立測試集。

另從 [CMGBench](https://github.com/PreciousLiu/CMGBench) 的五個 JSON 檔逐筆讀取 `source` 欄位，以 `--locale zh-TW` 檢查 `C11.zh.image_stack`。810 筆中有 805 種不同文字，最長 48 字。原簡體輸入與僅將規則涉及的字轉為繁體的版本都沒有觸發。這些短例缺乏整段脈絡，也沒有「用力過猛」標註，結果只能說明這條規則沒有因為看到單一譬喻就普遍報警。資料未隨套件散布。詳見[來源與適用範圍](references/economist-reading.md)。

## 英文論文改稿

0.4.2 新增 4 項單元測試，核對 11 條內容和 7 條句子規則的順序、研究問題、截止條件與句尾動機。[Sims 引言重測](sims/report-2027-01-02-4.md)使用第 17 至 22 題。兩位模擬作者各自操作，一位模擬讀者按原始要求匿名核對。四段改稿、一份只列問題的診斷及一段逐字保留的對照均符合題目。這是單一模型的流程檢查。

0.4.1 新增 5 項單元測試與 4 題行為案例。[Sims 主張強度重測](sims/report-2027-01-02-3.md)讓兩位模擬作者依相同筆記分別修正過強或過弱的表達，另一位模擬讀者依筆記匿名核對。四組的兩份修稿都被判為符合筆記，兩段對照保留原文。保留字串初測 41/42，唯一差異是 “one GPU” 用了同義寫法。補強指南後另做一次具名補測，原字串已保留。這批材料不能用來估算真人偏好。

另讀了[七篇 GPT-4 前論文的公開全文轉錄](references/claim-sources.md)，核對判斷與語氣。這些資料有用於調整檢查規則。未直接查讀出版商 PDF 或社群原貼。

0.4.0 增加 7 項單元測試，涵蓋學術模式、相鄰句首、附加子句、比較基準、標點、術語別名與 LaTeX。以先前 14 段合成原稿檢查 `--academic`，10 段待修各有提示。4 段對照中，L 因三句以 We 開頭而有一項輕微提示，應保留有意義的平行步驟。這批材料用於發展規則，不是未見過的測試集。新增的 4 題行為案例是供後續獨立評估的題目，不計入單元測試通過數。

0.3.2 的 [Sims 重測](sims/report-2027-01-02-2.md) 包含 4 段舊題及 4 段新題。兩位模擬讀者各自比較 8 組原稿與修稿，另有一段修訂後具名複核。這次比較針對文句與資訊保留，沒有判斷作者來源。下列指令可重新檢查存檔與目前的 lint 結果，不會產生新稿或新評分。

```bash
python3 sims/replay.py
python3 sims/replay.py --round 2
python3 sims/replay.py --round 4
python3 sims/replay.py --round 6
python3 sims/replay.py --round 7
```

## 重新驗證套件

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
