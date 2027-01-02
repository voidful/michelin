# 英文論文怎麼拿捏主張強度

**同一段可以有兩種確定程度。** 表格能回答誰高誰低，就把比較寫明。作者對原因只有假說，就把保留語放到解釋那一句。遇到反例，寫清楚表現在哪個條件下反轉。讀者由此知道結果能用在哪裡。

## 一段話改兩次

以下是依原始表格重述的示範，英文句子由編者撰寫。Karpukhin 等人用單一資料集訓練 DPR，和 BM25 比較檢索表現。表 2 的 top-20 測試準確率在兩個資料集上方向不同。

| 寫法 | 讀者會怎麼理解 |
|---|---|
| “DPR is superior to BM25.” | 抹掉了 SQuAD 上的反例。 |
| “The results may possibly suggest that DPR can be competitive.” | 讀者無法得知差異方向，連最明確的發現都退成猜測。 |
| “On Natural Questions, top-20 retrieval accuracy was 78.4% for single-dataset DPR and 59.1% for BM25. On SQuAD, DPR scored 63.2% and BM25 scored 68.8%.” | 保留相同指標、訓練設定、數值和反向結果。 |

若段落要談原因，原文第 5.1 節另外提出 SQuAD 詞彙重疊等解釋。可以接一句 “The authors conjecture that lexical overlap between questions and passages favors BM25 on SQuAD.” 單看表格無法推出這個解釋。若作者沒有提供假說，就停在比較結果。

## 七篇 GPT-4 發布前的論文

查讀日為 2027-01-02。選入條件為能讀到 2023-03-14 以前版本的全文文字，並能在同一篇文章定位觀察與解釋，或定理與適用條件。日期以該版本為準。連結分別指向 arXiv 的版本頁與本次實際查讀的 GitHub 全文轉錄。網路設定限制了 arXiv 和出版商網站的直接存取，未對照排版 PDF。這是刻意挑選的機器學習和自然語言處理案例，無法推估作者群的慣用詞頻率。

| 論文與段落 | 哪裡可以直接說 | 哪裡需要限定 |
|---|---|---|
| [Goodfellow 等，GAN，2014](https://arxiv.org/abs/1406.2661v1) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1406.2661.md#L289-L347)，定理 1、命題 2 | 直接陳述虛擬訓練目標何時達到全域最小值。 | 命題的收斂條件包括模型容量、每步判別器達到最優及分布更新方式。不能據此保證每次實作都收斂。 |
| [He 等，ResNet，2015](https://arxiv.org/abs/1512.03385v1) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1512.03385.md#L730-L760)，第 4.1 節、表 2 | 在 ImageNet 驗證集的 10-crop 評估中，34 層普通網路的 top-1 錯誤率是 28.54%，18 層是 27.94%。 | 作者以 “We conjecture” 提出可能的收斂速率解釋。驗證錯誤率與訓練動態要分開讀。 |
| [Devlin 等，BERT，2019](https://arxiv.org/abs/1810.04805v2) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1810.04805.md#L1038-L1167)，第 5.2 節、表 6 | 報告不同模型配置的開發集準確率，取五次微調的平均。 | 作者對少量下游資料仍能受益的原因使用 “we hypothesize”。比較多種配置不等於單獨識別某個因素。 |
| [Liu 等，RoBERTa，2019](https://arxiv.org/abs/1907.11692v1) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1907.11692.md#L518-L606)，第 4.2 節、表 2 | 保留 NSP 損失時，MNLI-m 開發集準確率中位數在 SEGMENT-PAIR 是 84.0，在 SENTENCE-PAIR 是 82.9。 | 同一句前半報告表現，後半以 “we hypothesize” 推測長距依賴學習受限。表格沒有直接量測這個機制。 |
| [Karpukhin 等，DPR，2020](https://arxiv.org/abs/2004.04906v3) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/2004.04906.md#L491-L644)，第 5.1 節、表 2 | 直接報告檢索準確率，指名 SQuAD 是例外。 | 對例外的解釋用 “We conjecture”。上面的改寫只選表中兩組對照。 |
| [Dosovitskiy 等，ViT，2021](https://arxiv.org/abs/2010.11929v2) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/2010.11929.md#L1528-L1678)，附錄 D.4、表 8 | ViT-B/16 的 ImageNet 5-shot 線性評估中，有無位置嵌入的差異比各種位置編碼間的差異明顯。 | 作者用 “We speculate” 討論影像區塊作為輸入的影響。小差異本身不足以證明各種編碼等效。 |
| [Wei 等，Chain-of-Thought，2023-01](https://arxiv.org/abs/2201.11903v6) · [查讀段落](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/2201.11903.md#L1326-L1345)，附錄 A.4 | 僅以算式作為中間步驟時，部分資料集受益，GSM8K 沒有大幅改善。 | 作者以質性分析為依據提出語意難度的解釋。保留「沒有大幅改善」的程度，勿改成「完全無效」。 |

## 一項會誤報的規則

初版把 “could potentially” 一律列為重複限定。把三種新提示套在上述七份全文轉錄，出現三處，分別是 [BERT 的多任務微調](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1810.04805.md#L2004-L2010)、[RoBERTa 的額外訓練資料](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1907.11692.md#L1074-L1076)及 [Chain-of-Thought 的標註成本](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/2201.11903.md#L732-L735)。三處都在推想可能的改進。RoBERTa 的轉錄有跨欄斷句，僅採用可辨認的子句。

因此，新版不因這兩個詞單獨出現就提醒改寫。若語氣修飾的對象是已確認的量測值，則要回頭檢查它是否遮住了已知結果。

擴充「同一推論加了兩次保留」的檢查後，最終三項規則在七份全文轉錄合計留下 1 處輕微提示。[RoBERTa 第 4.2 節](https://github.com/ATOM00blue/machine-learning-library/blob/5e1e934ba4d745962b9012aabb5b62c9bd663895/corpus/papers/1907.11692.md#L601-L609) 同時使用 “It is possible that” 和 “may only have removed”。作者在推測另一篇論文的實作，必須保留不確定性及「只移除某一項」的範圍。即使決定精簡，仍不能改成已核實的事實。這七份轉錄是調整規則的參考樣本，無法用來估計誤報率。

重查時從每份 Markdown 的第一個頁碼開始，移除頁碼標題，接合換行處以連字號斷開且下行為小寫字母的字詞，合併空白並做 Unicode NFKC 正規化。只檢查 `C02.en.overclaim`、`C02.en.hedge_stack`、`C02.en.defensive_scope`。這個步驟包含轉錄的附錄和參考文獻，沒有判定作者來源。

## 小紅書、Threads 與 X 的查讀範圍

三個平台的站內搜尋均受目前的網路設定限制。下列內容來自 GitHub 公開收錄的貼文文字、筆記或轉述，附原貼連結供回查。原貼版本、留言脈絡與作者身分未獨立核實。這些材料用來找編修問題，不作平台共識或成效證明。

- **小紅書**的[〈如何精準提升寫作能力〉文字存檔](https://github.com/BlueX888/xiaohongshu-research-notes/blob/0e55f130def304b2406782db392da2fad38ceeb4/帖子/017-如何精准提升写作能力.md)（[原貼](https://www.xiaohongshu.com/explore/6ab87a2a0000000014001afb)）建議精讀同領域論文，逐句問這句為何存在。套用時先標出該句負責報告、比較或解釋，再判斷刪掉限定詞會失去什麼。
- **小紅書**另一篇[頂會寫作的配圖筆記](https://github.com/Revonia-gh/defensive-writing-web-access-test/blob/0da47e1b06d061a408c1b952f234dfd53bb33cd5/01_xiaohongshu_capture/01_vibe_top_conference_skills.md)（[原貼](https://www.xiaohongshu.com/explore/6a63587f000000001102e3c1)）提醒作者不要為假想批評反覆自辯。採用縮小主張範圍的做法。對會改變結論的反例、代價和未測項目，仍需明確交代。
- **Threads** 的[研究分享存檔](https://github.com/tw0517tw/what-i-read-today/blob/c9672e041a8d53923ba289b9f215a83ccdd92071/2026/2026-08.md#L98)（[原貼](https://www.threads.com/@jayckao/post/DbujKgVjld6)）分開談子群差異和跨地區推論。這裡只參考表達方式，未核對其研究結果。另一篇[寫作者談用詞的存檔](https://github.com/tw0517tw/what-i-read-today/blob/c9672e041a8d53923ba289b9f215a83ccdd92071/2026/2026-08.md#L124)（[原貼](https://www.threads.com/@hikarukaru/post/DbyOxg6FIq0)）提醒先辨認有意的用詞。單個 “may” 不構成編修理由。
- **X** 的[科研工具比較轉述](https://github.com/lychen2/pi_config/blob/53095e881d9f00080bca420146612a68973262f8/skills/research/MANIFEST.md#L105-L109)（[原文](https://x.com/i/article/2123261173286215681)）提到小規模任務缺乏可直接比較的已發表 BLEU 成績。這是間接線索。套用的檢查是資料、評估協定和比較組是否相容。缺少可比基準時，照實報出本次測量，省去領先幅度。

另參考 [Kiterlin 的開源寫作說明](https://github.com/Kiterlin/anti-defensive-writing) 對重複免責與適用範圍的區分。上列編修做法仍須由作者筆記、圖表或證明決定是否適用。判斷時可直接問兩件事。把這句寫強一點，會多承諾什麼？把它寫弱一點，會漏掉哪個已知結果？
