# Michelin evals

> English quickstart is at the bottom of this file. For an English validator prompt, use [`templates/validator-prompt.en.md`](../templates/validator-prompt.en.md).

## 1. Benchmark input

建議每行一筆單行 JSON（JSONL，亦相容多行縮排 JSON 物件）。完整欄位定義見 [`benchmark.schema.json`](benchmark.schema.json)。這是 candidate 對 human reference 的 blind benchmark，不是 skill 本身的行為 eval；skill 行為案例在 [`evals.json`](evals.json)。

```json
{"id":"tw-product-hero-001","modality":"text","locale":"zh-TW","scene":"website-copy","brief":"為台灣中小企業說明發票自動辨識功能，80 至 120 字，不新增數字。","candidate":{"type":"text","value":"..."},"human_reference":{"type":"text","value":"..."}}
```

圖片可以使用：

```json
{"type":"image","path":"renders/candidate-375.png"}
```

路徑會保留在匿名 tasks 中。請另行移除 EXIF、檔名線索與不必要 metadata。

## 2. Prepare

```bash
python3 scripts/blind_eval.py prepare \
  --input evals/benchmark.jsonl \
  --tasks /tmp/tasks.jsonl \
  --key /tmp/key.jsonl \
  --seed 20260720
```

`--seed` 為選填（省略時自動產生隨機整數並寫入 `key.jsonl`）。`tasks.jsonl` 交給 validator；`key.jsonl` 只能由評測負責人保留。

## 3. Judge

依 [`templates/validator-prompt.md`](../templates/validator-prompt.md)（英文版：[`templates/validator-prompt.en.md`](../templates/validator-prompt.en.md)）收集 `judgments.jsonl`。格式見 [`judgment.schema.json`](judgment.schema.json)。

- 每個 pair 可以有多位 judge，各自一行；同一個 `pair_id` + `judge_id` 不得重複。
- **Pilot 模式（`--pilot`）**：預設至少需要 **3 筆評分**、**1 組 pair**、**3 個獨立 `judge_id`**。
- **正式 Benchmark 模式**：預設至少需要 **20 組 pair**、**20 筆評分**、**2 個獨立 `judge_id`**（範例中若每組 pair 皆由 2 位 judge 評，總筆數為 40，可設 `--min-judgments 40`）。
- **試算表（Excel／Google Sheets）評分流程**：執行 `blind_eval.py export-csv --tasks /tmp/tasks.jsonl --output /tmp/judgments.csv --judges j1,j2,j3` 匯出含 UTF-8 BOM 的評分表，填完後再以 `blind_eval.py import-csv --input /tmp/judgments.csv --output /tmp/judgments.jsonl` 轉回嚴格 JSONL。

## 4. Score

正式 benchmark：

```bash
python3 scripts/blind_eval.py score \
  --key /tmp/key.jsonl \
  --judgments evals/judgments.jsonl \
  --output /tmp/report.md \
  --min-judgments 40 \
  --min-pairs 20 \
  --lang zh-TW
```

少量內部前測（pilot）：

```bash
python3 scripts/blind_eval.py score \
  --key /tmp/key.jsonl \
  --judgments evals/judgments.jsonl \
  --output /tmp/pilot-report.md \
  --pilot \
  --lang zh-TW
```

## 5. Interpretation

- `PASS`：本次 benchmark 通過所有預設門檻。
- `PILOT PASS`：小規模前測通過，不能提升成統計性結論。
- `INCOMPLETE`：稿件本身的品質、保真與辨識門檻皆已通過，但評分筆數、題組數或獨立評審數尚未達標；請補齊盲評，不代表稿件需要重改。
- `FAIL`：候選稿未通過品質、保真或來源辨識門檻，請查看 failure families 做 targeted revision。
- Score 預設要求 key 中每個 pair 都有 judgment；`--allow-partial` 只供事先定義的子集分析，不能用來事後挑樣本。
- 不要刪掉失敗紀錄。用 [`run-manifest.template.json`](run-manifest.template.json) 記錄日期、validator、seed、資料版本、候選版本與檔案 checksum。

---

## English quickstart

1. **Create pairs** matching [`benchmark.schema.json`](benchmark.schema.json) (compact JSONL or pretty-printed JSON objects are both accepted).
2. **Anonymize & shuffle** (`--seed` is optional):
   ```bash
   python3 scripts/blind_eval.py prepare \
     --input evals/benchmark.template.jsonl \
     --tasks /tmp/tasks.jsonl \
     --key /tmp/key.jsonl \
     --seed 42
   ```
3. **Collect blind judgments** using [`templates/validator-prompt.en.md`](../templates/validator-prompt.en.md) and [`judgment.schema.json`](judgment.schema.json). Never share `key.jsonl` with validators.
4. **Score & generate report** (`--lang en` is default; pass `--lang zh-TW` for Traditional Chinese):
   ```bash
   python3 scripts/blind_eval.py score \
     --key /tmp/key.jsonl \
     --judgments evals/judgments.template.jsonl \
     --output /tmp/report.md \
     --pilot
   ```
5. **Gates summary**:
   - `--pilot`: requires `>= 3` judgments, `>= 1` pair, `>= 3` unique judge IDs, `0` hard fails, `fidelity >= 4.0`, `quality/brief_fit/locale gaps >= -0.25`, and no high-confidence consensus (`confidence >= 4` correct guesses `<= max(1, floor(n * 0.5))`).
   - Formal benchmark (default): requires `>= 20` pairs, `>= 20` judgments, `>= 2` unique judge IDs, `origin accuracy <= 0.60`, 95% Wilson CI containing `0.50`, `|confidence-weighted advantage| <= 0.15`, plus all quality/fidelity gates.
   - `INCOMPLETE` means all candidate gates passed and only sample/judge counts are missing; `FAIL` means the candidate failed a quality, fidelity, or origin gate.
