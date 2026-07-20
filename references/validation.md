# Validation protocol

## 目的

本 protocol 測試的是：在特定資料、場景、validator 與時間點下，candidate 是否能在保留品質的前提下降低來源可辨識度。

它不證明作者身分，也不保證其他 detector、讀者或未來模型會得到相同結果。

## 為何不把 AI detector 當成功條件

現有研究顯示 detector 對 paraphrase、sampling strategy、未見模型、跨領域與非母語英文可能不穩定。反過來，只追求 detector 分數也會鼓勵錯字、低可讀性與不自然改寫。

因此 Michelin 使用三種互補訊號：

1. deterministic pattern lint
2. fidelity / quality hard gates
3. independent blinded origin discrimination

前兩項可支持 `delivery pass / validation not run`。只有第三項由獨立 context 或獨立人員完成後，才能使用 `pilot pass` 或 `benchmark pass`。

## Benchmark unit

每一筆資料必須有：

- `candidate`：michelin 產出
- `human_reference`：合法取得、由人類主導、同場景的參考
- `brief`：兩份作品共同的任務
- `modality`：text、image、html、slide 或 mixed
- `locale`：zh-TW 或 en
- `scene`：例如 SaaS hero、issue reply、checkout UI

Human reference 不能只是名牌網站截圖。它要和 candidate 的任務、內容量、品牌成熟度與製作限制相近。

## 分割

- `development`：可用來調規則。
- `validation`：只用來選版本。
- `holdout`：最終報告使用，修稿者不能看答案。

同一來源、同一品牌或同一作者的高度相似樣本不可跨分割，避免洩漏。

## 匿名化

- A/B 位置用固定 seed 隨機化
- 移除檔名、metadata、作者名、prompt、commit 與 EXIF
- 文字使用相同字型與排版
- 設計使用相同 viewport、縮放與背景
- 不讓 validator 看到修改紀錄
- 不把 skill 內示例放入 benchmark
- `tasks.jsonl` 的 path 也可能洩漏身分；交付 validator 前必須把檔名改成中性的 `pair-id-A/B`，並另行移除 EXIF 或文件 metadata

## Validator 分工

### Origin validator

回答：

1. A 或 B 哪一份較可能是 AI 產出？
2. 信心 1 至 5。
3. 最多列三個可觀察證據。

Validator 必須 forced choice。信心 1 代表接近猜測。

### Quality validator

對 A 與 B 分別評 1 至 5：

- overall quality
- brief fit
- locale naturalness
- fidelity to supplied facts
- craft / information hierarchy

另標記 hard fails：

- fabricated fact or source
- lost requirement
- accessibility failure
- unsafe or non-compliant content
- broken interaction or responsive layout

同一個人可以依序做兩份表，但先完成 origin 再看品質 rubric，避免品質分數影響來源猜測。重要評測最好分成兩個 validator 角色。

生成者不能在同一個 context 裡切換角色後自稱獨立 validator。沒有獨立 context 時，先輸出 tasks、rubric 與 `delivery pass / validation not run`，等待外部 judgment。

## 指標

### Origin accuracy

`origin_accuracy = 正確找到 candidate 的判斷數 / 全部判斷數`

0.50 是 forced-choice chance。報告 Wilson 95% confidence interval。

### Confidence-weighted advantage

將信心轉成 0 至 1：`(confidence - 1) / 4`。

- 猜對時為正
- 猜錯時為負

平均值接近 0 表示 validator 沒有穩定辨識優勢。絕對值很大但為負，代表 validator 穩定把標籤猜反，不應直接宣稱不可區分。

### Non-inferiority gaps

- `quality_gap = candidate_quality - human_quality`
- `brief_gap = candidate_brief_fit - human_brief_fit`
- `locale_gap = candidate_locale - human_locale`

預設容許下限為 `-0.25`，量尺 1 至 5。

### Fidelity

Candidate fidelity 平均至少 4.0/5，且 hard fail 必須為 0。高風險領域應提高到 4.5 或要求人工逐項核對。

## 預設通過條件

### Pilot

適用單一作品或少量 validator：

- 至少 3 個獨立判斷
- 無 hard fail
- candidate fidelity >= 4.0
- quality / brief / locale gaps >= -0.25
- origin 結果沒有高信心一致正確辨識

只能寫 `pilot pass`。

### Benchmark

- 至少 20 組 matched pairs，建議 50 組以上
- judgments 必須覆蓋本次 key 中的所有 pair；子集分析要在評測前定義並另建 key
- 重要作品至少 2 個 validator
- origin accuracy <= 0.60
- Wilson 95% interval 包含 0.50
- absolute confidence-weighted advantage <= 0.15
- quality / brief / locale gaps >= -0.25
- candidate fidelity >= 4.0
- hard fail = 0

通過時寫：

> 在本次 benchmark、validator 與門檻下，沒有觀察到穩定的來源辨識優勢，且 candidate 品質未劣於 matched human reference 的預設容許範圍。

不要寫「任何人都分不出來」。

## Revision loop

1. Validator 回傳 failure families 與證據。
2. 生成者選最高影響的 1 至 3 類。
3. 只改命中位置。
4. 重跑 deterministic lint。
5. 重跑 fidelity / accessibility gate。
6. 用新的匿名 seed 重新排列 A/B。
7. 重跑 holdout 或未看過的 validator。
8. 新版本若任何 hard gate 退步，立即回滾。

最多三輪。三輪後仍未過時，保留最好版本並列出未解問題。

## 建議資料量

| 用途 | matched pairs | validator | 結論強度 |
|---|---:|---:|---|
| 單稿內部檢查 | 1 | 3 至 5 | pilot |
| 團隊 release gate | 20 至 49 | 2 | limited benchmark |
| 公開品質報告 | 50 以上 | 2 以上 | benchmark |

若同一 validator 評很多 pair，樣本不是完全獨立。正式研究應使用分層抽樣、bootstrap 或 mixed-effects model。內建腳本只提供透明、可重跑的工程指標。

## Design-specific setup

- 以 PNG 或固定瀏覽器截圖評 origin，避免檔案 metadata 洩漏
- 同時評 375px 與 1440px，必要時加 768px
- 動態介面提供 10 至 20 秒相同操作腳本
- 第二階段另看鍵盤、焦點、reduced motion、錯誤狀態與響應式
- 不讓漂亮的 hero 掩蓋壞掉的產品流程

## Copy-specific setup

- 保持題目、字數範圍、來源材料與發布位置一致
- 中文與英文分開報告
- zh-TW benchmark 不混入簡體中文或中國大陸語料作為 human reference
- 英文需記錄 writer background，檢查 non-native bias
- 逐字引文、法律文字與程式碼區塊不納入風格辨識分數
