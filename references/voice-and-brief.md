# Voice 與 brief calibration

Michelin 不把「像人」定義成單一風格。它先建立 profile，再做改寫或設計。

## 最小 brief

```yaml
audience: 誰會看或使用
job_to_be_done: 對方要完成什麼
surface: website | product-ui | doc | slide | social | email | other
locale: zh-TW | en
formality: 1-5
expertise: novice | mixed | expert
brand_traits:
  - 精準
  - 克制
must_keep:
  - 數字與來源
  - 既有品牌色
anti_references:
  - 通用 AI SaaS landing page
  - 客服式承接
success_signal: 使用者能在 30 秒內找到試用限制
```

## 從樣本建立 voice profile

使用 5 至 10 份真實、經作者確認、同場景的樣本。不要混合私人聊天、學術論文與品牌廣告，再期待一個一致 voice。

提取六類特徵：

1. **資訊進場**：場景、事實、問題、主張、引言或問題句。
2. **證據偏好**：數字、例子、親身觀察、來源、類比或反例。
3. **句段分布**：句長、段長、列表頻率、標點與括號。
4. **立場**：確定性、保留語、批判強度與責任歸屬。
5. **詞彙**：領域詞、日常詞、外來語與台灣用語。
6. **邊界**：不說什麼，不用什麼姿態，哪些內容必須有來源。

不要提取：

- 可辨識個資
- 未授權私人訊息
- 單篇文章的偶然口頭禪
- 錯字與不穩定格式
- 作者沒有公開表達的立場

## Design profile

從既有品牌或作品提取：

- 核心概念與 anti-concept
- hierarchy pattern
- grid 與容器策略
- type scale、line length、CJK 規則
- color roles，不只是一組 hex
- radius、border、shadow、surface 語法
- image direction
- component density
- motion purpose 與 easing
- accessibility baseline
- 允許的例外與禁止的預設

## 對應範本與套用方式

- **品牌聲音檔**：複製 [templates/voice-profile.yaml](../templates/voice-profile.yaml) 到專案中填寫（或提供 5–10 篇真實樣本請 AI agent 以 `calibrate` 模式協助歸納）。後續請 agent `revise`／`create` 時一併附上即可生效。
- **設計審稿需求**：複製 [templates/design-brief.yaml](../templates/design-brief.yaml) 鎖定品牌方向、反參考與必要介面狀態。
- `michelin_lint.py` 為通用靜態規則掃描器，目前不自動讀取 YAML；品牌層級的語氣與視覺判斷由 agent 依範本執行。

## Profile validation

Profile 建立後，用兩類 holdout 任務測試：

- **已知場景**：應維持原有 voice 與設計邏輯。
- **新場景**：應保留原則，但承認哪些決策是推斷。

Validator 只看匿名結果，不看 profile 名稱。若只能靠 catchphrase 或 logo 猜出 profile，表示蒸餾過淺。
