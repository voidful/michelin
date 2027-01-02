# Michelin

[繁體中文](README.md) · [English](README.en.md)

`michelin` 是一個雙語（`zh-TW` / `en`）、跨媒介的 anti-AI-flavor skill 與零相依 CLI 工具組。它先指出文字或設計哪裡像模板，再保留事實與限制做局部修正，最後以匿名 A/B 盲測驗證。

它支援：

- 台灣繁體中文與英文文案（含社群、行銷、銷售頁、技術文件、產品介面與英文學術論文）
- 英文學術寫作去 AI 味：整合 GPT-4 發布前（2017–2022）ACL／NAACL／EMNLP／ICML／ICLR／NeurIPS 論文慣例與 Threads／X／小紅書實戰經驗（見 [references/academic-en.md](references/academic-en.md)）
- 網站、產品介面、後台儀表板、表單、簡報與行銷素材的視覺審稿
- 既有稿件的 audit、改寫與 redesign
- 從真實樣本建立 voice / design profile（[templates/voice-profile.yaml](templates/voice-profile.yaml)、[templates/design-brief.yaml](templates/design-brief.yaml)）
- 獨立 validator、匿名 A/B 盲測、品質門檻與 targeted revision loop

[使用說明](SKILL.md) · [English Guide](README.en.md) · [學術英文指南](references/academic-en.md) · [工具程式](scripts) · [模板](templates) · [評估](evals) · [測試](tests) · [驗證狀態](VALIDATION.md)

## 核心差異

一般 humanizer 常停在「替換高頻詞」，容易改壞數字、抹掉語氣或把銷售頁改到沒力。Michelin 使用四層方法：

1. **先鎖定不可漂移的資訊**（數字、價格、期限、程式碼、術語與品牌限制）。
2. **再判斷結構、語氣、視覺與在地化問題**（區分模板感與合理功能，不誤殺銷售頁 CTA 或非母語英文）。
3. **只修命中的問題族**，不做全篇口語化美容；缺具體事即時直接標出待補，不虛構案例。
4. **以獨立盲測驗證**，並用品質與保真門檻防止為了過檢測而變差。

外部 AI detector 不是 ground truth。Michelin 的成功條件是本次 matched benchmark 中的低可辨識度，加上品質與保真不劣於 human reference。

## 安裝

### 通用 Agent Skills CLI（Claude Code、Codex、Cursor、Gemini CLI、OpenCode）

```bash
npx skills add https://github.com/voidful/michelin --skill michelin
```

本機手動安裝時，也可以把 `michelin/` 資料夾複製到對應 agent 的 skills 目錄：

```text
~/.agents/skills/michelin/
~/.claude/skills/michelin/
~/.codex/skills/michelin/
~/.cursor/skills/michelin/
```

### 不使用終端機（Claude Desktop / 網頁版對話）

在 Claude Desktop / Web 的 **Settings → Capabilities → Skills** 上傳 [SKILL.md](SKILL.md)；或直接複製 [SKILL.md](SKILL.md) 與對應參考文件貼入對話，再貼上你的草稿。

### 驗證套件健康狀態

本專案的 Python 工具只使用標準函式庫（不需 `pip install`）。請在 **`michelin/` 目錄內**執行完整本機驗證：

```bash
python3 scripts/validate_skill.py
```

若要連同固定版本的官方 `skills-ref` 一起檢查（需要本機已裝 `uvx` 且可連上 GitHub）：

```bash
python3 scripts/validate_skill.py --official
```

如果本機已全域安裝 `skills-ref`，請在 **`michelin/` 的上一層目錄**執行：

```bash
skills-ref validate ./michelin
```

目前驗證紀錄與未驗證邊界見 [VALIDATION.md](VALIDATION.md)。

## 使用範例

```text
用 michelin 的 audit 模式先標出這段 landing page 文案的 AI 味，先不要改稿。
```

```text
用 michelin 改寫這段台灣產品文案，保留所有價格、上限與產品術語，不要加沒出現過的功能或故事。
```

```text
Use michelin to audit this English product announcement. Keep the technical tone. Remove formulaic framing and vague claims.
```

```text
用 michelin 改寫這段 ACL／ICLR 英文論文摘要：對齊 GPT-4 前頂會寫法，移除句中冒號、分號與 `(50 = equal)` 類生硬括號，保留所有數據、引用與非母語研究者的清楚表達。
```

```text
用 michelin 檢查這個首頁與儀表板截圖和 HTML。先指出模板感與缺少的空／錯誤狀態，再重做資訊層級與文案。不要預設改成極簡風。
```

```text
用 michelin calibrate 模式，根據我附上的 6 篇真實電子報幫我填寫 templates/voice-profile.yaml，推斷不出的欄位請留白標註。
```

```text
用 michelin validate 模式。把候選稿與我提供的人工稿做匿名 A/B 測試，品質與保真也要一起評。
```

## 靜態 lint（`scripts/michelin_lint.py`）

可在 `michelin/` 目錄內執行，或在任意專案與 CI 腳本中以完整路徑呼叫：

```bash
# 單一檔案（自動偵測 zh-TW / en / bilingual 與 text / web）
python3 scripts/michelin_lint.py draft.md

# 一次掃描多個檔案或整個目錄，輸出 JSON 報告給 CI（副檔名 .json 會自動輸出 JSON）
python3 scripts/michelin_lint.py src/ --output /tmp/ci-lint.json

# 從標準輸入（stdin）管線讀取
cat draft.md | python3 scripts/michelin_lint.py - --fail-on never

# 忽略與 ESLint / jsx-a11y 重疊或 brief 允許的規則（支援規則前綴）
python3 scripts/michelin_lint.py src/ --ignore D12.web.alt --ignore D07.web.inter

# 查看全部內建規則 ID（不用翻原始碼）
python3 scripts/michelin_lint.py --list-rules
```

重點行為：

- **Exit codes**：`0`＝通過門檻（或指定 `--fail-on never`）；`1`＝命中 `--fail-on` 嚴重度（預設 `major`），不是程式崩潰；`2`＝檔案、路徑或參數錯誤。
- **報告語言與確認訊息**：`--lang auto|zh-TW|en` 控制報告欄位語言（預設跟隨文件語系）；加上 `--output` 時會寫檔並在終端機印出一行摘要，不會在 exit code 1 時保持靜默。
- **行內忽略**：若某行經 brief 核准例外，可在同行或前一行註解加上 `michelin-ignore` 或 `michelin-ignore: D04.web.nested_cards`。
- **中英雙語文件**：同時含中文與英文段落時，會自動以 `bilingual` 同時檢查中文與英文規則。

### 核對不得刪改的原文

改稿前列出必須原樣保留的條件。每個 `--require` 指定一段文字；**在 bash 中含 `$`（例如 `NT$299`）請務必用單引號**，避免被 shell 展開：

```bash
python3 scripts/michelin_lint.py draft.md --output /tmp/lint-report.json \
  --require 'Note Pro 2.1' --require 'NT$299' --require '限新用戶' --require '每日最多 3 GB'
```

若改稿把「每日最多 3 GB」寫成「每日 3 GB」，報告會把 `F01.required` 置頂列出，並同時在摘要呈現已核對通過與缺少的必留字串。判定採全檔字面比對（區分大小寫與空白，容許 CRLF/LF 換行差異）；字串出現也可能被否定或放錯上下文，仍要讀回原句確認。

請把 `--output` 指向與原稿分開的報告檔。輸出若指回任一輸入檔（含 symlink / hardlink），工具會在寫入前以狀態碼 2 停止。

## 建立品牌聲音檔（Voice Profile）

1. 複製 [templates/voice-profile.yaml](templates/voice-profile.yaml) 到你的專案中（內含 1–5 評分尺規、場景選項與範例說明）。
2. 提供 5–10 篇已授權的同場景真實舊稿，請 AI agent 以 `michelin calibrate` 模式協助歸納並填入 `development`／`holdout` 樣本。
3. 後續改寫或撰稿時，把這份 YAML 連同草稿交給 agent（`michelin_lint.py` 為通用靜態掃描工具，目前不自動讀取 YAML）。

## 匿名盲測（`scripts/blind_eval.py`）

先用內建範本跑一次端到端冒煙測試（會直接跑通並產出 `PILOT PASS` 報告範本，輸出放在 `/tmp/` 不改動原專案）：

```bash
# 1. 亂序匿名化題目與答案 key（--seed 可省略，省略時自動產生並記錄）
python3 scripts/blind_eval.py prepare \
  --input evals/benchmark.template.jsonl \
  --tasks /tmp/tasks.jsonl \
  --key /tmp/key.jsonl \
  --seed 42

# 2. 合併評分並產出報告（加上 --lang zh-TW 可輸出繁體中文報告與白話指標說明）
python3 scripts/blind_eval.py score \
  --key /tmp/key.jsonl \
  --judgments evals/judgments.template.jsonl \
  --output /tmp/report.md \
  --pilot \
  --lang zh-TW
```

正式評測步驟：

1. 依 [evals/benchmark.template.jsonl](evals/benchmark.template.jsonl) 建立真實 candidate 與有授權的 matched human reference（單行 JSONL 或縮排 JSON 物件皆可讀取）。
2. 執行 `prepare` 產生 `tasks.jsonl` 與 `key.jsonl`（`key.jsonl` 只由負責人保管，不給評審看）。
3. 把 `tasks.jsonl` 連同 [templates/validator-prompt.md](templates/validator-prompt.md)（英文評審用 [templates/validator-prompt.en.md](templates/validator-prompt.en.md)）交給獨立 validator。
4. 收集 `judgments.jsonl`（`--pilot` 需至少 3 位獨立 judge ID、3 筆評分、1 組 pair；正式 benchmark 需至少 20 組 pair、20 筆評分、2 位 judge ID）。**若由非工程背景同事在 Excel／Google Sheets 評分，可用內建 CSV 轉換免手寫 JSONL**：
   ```bash
   python3 scripts/blind_eval.py export-csv --tasks /tmp/tasks.jsonl --output /tmp/judgments.csv --judges alice,bob,carol
   # 填完 CSV 後轉回 JSONL：
   python3 scripts/blind_eval.py import-csv --input /tmp/judgments.csv --output /tmp/judgments.jsonl
   ```
5. 執行 `score` 產生報告。若僅因評審人數或題數尚未湊齊而未結案，狀態會明確標成 `INCOMPLETE`（不會誤導審稿主管把通過品質門檻的稿件退回改寫）。

`score` 預設要求 judgments 覆蓋 key 中的每一組 pair，避免只挑有利樣本。只有事先定義好的子集分析才能使用 `--allow-partial`，並必須在報告中說明。詳見 [evals/README.md](evals/README.md)。

## Skill 行為 eval

[evals/evals.json](evals/evals.json) 依 Agent Skills 官方建議，定義 audit、revise、英文、前端 mixed audit 與誠信邊界案例。這一組測的是 skill 是否改進 agent 行為；`benchmark.template.jsonl` 測的是 candidate 與 human reference 的匿名比較，兩者不能互相替代。

## 打包

```bash
python3 scripts/package_skill.py --output-dir dist
```

指令會更新根目錄的 `MANIFEST.json`（省略 `--date` 時自動帶入今天日期，亦可加 `--date YYYY-MM-DD` 固定重現）、建立 deterministic ZIP、重讀 ZIP 驗證所有 entry，再寫出 archive 的 `.sha256`。產物放在 `--output-dir`（預設 `dist/`），不會被包回 skill。若只想乾跑試打而不改動原工作目錄，請先複製資料夾再指定 `--root`。

## 目錄

```text
michelin/
├── SKILL.md
├── README.md                    # 繁體中文說明
├── README.en.md                 # English guide
├── VALIDATION.md                # 目前驗證紀錄與待補邊界
├── CHANGELOG.md
├── MANIFEST.json                # 套件檔案 SHA-256 清單
├── LICENSE
├── references/
│   ├── taxonomy.md
│   ├── copy-zh-TW.md
│   ├── copy-en.md
│   ├── academic-en.md
│   ├── design.md
│   ├── voice-and-brief.md
│   ├── validation.md
│   ├── examples.md
│   └── research-notes.md
├── scripts/
│   ├── michelin_lint.py
│   ├── blind_eval.py
│   ├── validate_skill.py
│   └── package_skill.py
├── templates/
│   ├── voice-profile.yaml
│   ├── design-brief.yaml
│   ├── validator-prompt.md
│   └── validator-prompt.en.md
├── evals/
│   ├── evals.json
│   ├── benchmark.schema.json
│   ├── judgment.schema.json
│   ├── benchmark.template.jsonl
│   ├── judgments.template.jsonl
│   ├── run-manifest.template.json
│   └── README.md
└── tests/
```

## 限制

- 「人類感」沒有單一、固定的美學。規則必須依媒介與受眾校準。
- 盲測只能支持「在這個 benchmark 與 validator 設定下難以區分」，不能證明來源。
- Human reference 品質差或場景不匹配時，評測結果沒有意義。
- 台灣用語會隨產業、品牌與社群改變。詞彙表只提供預設，不取代編輯判斷。
- 圖像、攝影、插畫與複雜動態仍需要人類 art direction 與實機檢查。

## 名稱聲明

`michelin` 是依本次需求選定的 skill 名稱。本專案與 Michelin Group 或 Michelin Guide 沒有關係，也不代表任何官方評鑑。

## 授權

MIT。研究來源各自保留原授權。本專案只綜合方法，不複製其完整規則或資料集。
