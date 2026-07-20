# Michelin evals

## 1. Benchmark input

每行一筆 JSON。請參考 `benchmark.schema.json`。這是 candidate 對 human reference 的 blind benchmark，不是 skill 本身的行為 eval；skill 行為案例在 `evals/evals.json`。

```json
{
  "id": "tw-product-hero-001",
  "modality": "text",
  "locale": "zh-TW",
  "scene": "website-copy",
  "brief": "為台灣中小企業說明發票自動辨識功能，80 至 120 字，不新增數字。",
  "candidate": {"type": "text", "value": "..."},
  "human_reference": {"type": "text", "value": "..."}
}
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
  --tasks evals/tasks.jsonl \
  --key evals/key.jsonl \
  --seed 20260720
```

`tasks.jsonl` 可以交給 validator。`key.jsonl` 只能由評測負責人保留。

## 3. Judge

依 `templates/validator-prompt.md` 產生 `judgments.jsonl`。格式見 `judgment.schema.json`。每個 pair 可以有多位 judge，各自一行。同一個 pair 與 judge 不得重複。Pilot 至少需要 3 個獨立 judge；正式 benchmark 預設至少需要 20 組 pair 與 2 個 judge ID。

## 4. Score

```bash
python3 scripts/blind_eval.py score \
  --key evals/key.jsonl \
  --judgments evals/judgments.jsonl \
  --output evals/report.md \
  --min-judgments 40 \
  --min-pairs 20
```

少量內部檢查：

```bash
python3 scripts/blind_eval.py score \
  --key evals/key.jsonl \
  --judgments evals/judgments.jsonl \
  --output evals/pilot-report.md \
  --min-judgments 3 \
  --min-pairs 1 \
  --pilot
```

## 5. Interpretation

- `PASS` 只代表本次 benchmark 通過預設門檻。
- `PILOT PASS` 不能提升成統計性結論。
- `FAIL` 要查看 failure families，做 targeted revision。
- Score 預設要求 key 中每個 pair 都有 judgment；`--allow-partial` 只供事先定義的子集分析，不能用來事後挑樣本。
- 不要刪掉失敗紀錄。用 `run-manifest.template.json` 記錄日期、模型／人類 validator、seed、資料版本、候選版本與檔案 checksum。
