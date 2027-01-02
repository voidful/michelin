# 英文論文改稿對照

以下全是合成測試段落，數據與引文僅用來檢驗改稿。J 有三筆獨立產出，其餘各一筆。讀者只看匿名文字，題號與左右位置可對回 [24 筆盲讀紀錄](reviews.jsonl)。

## A · Abstract

刪掉時代背景和部署前景，保留兩種錯誤率相反的變化。兩版都有一個待問作者的地方，評估是否只計算罕見人名？

**原稿**

> In recent years, rapid advances in speech recognition have transformed the landscape of captioning. In this paper, we delve into the intricate challenge of transcribing rare names. We rescore the top 8 hypotheses with a list of names from the meeting agenda. On 36 English meetings, rescoring lowers the word error rate for names from 19.6% to 15.1% but raises the overall word error rate from 8.0% to 8.3%. These compelling findings underscore the transformative potential of our framework for real-world deployment.

**改稿 · U01**

> We study whether meeting agendas can help captioning systems transcribe rare names. We rescore the top 8 speech recognition hypotheses using a list of names from the meeting agenda. Across 36 English meetings, rescoring lowers the word error rate for names from 19.6% to 15.1% but raises the overall word error rate from 8.0% to 8.3%.

U04 第 10 題選 B、U05 第 6 題選 B。

## B · Related work

兩種對齊方法並列，清楚區分訓練與測試時的輸入。兩筆作者年份各自保留，沒有調換方法。

**原稿**

> Previous work has laid a solid foundation for this line of inquiry. Chen et al. (2020) align clauses using timestamps. Li et al. (2022) align clauses using speaker turns. Each of these contributions provides a valuable perspective on the problem at hand. Both methods require a transcript. Our aligner takes audio alone at test time but uses transcripts during training.

**改稿 · U01**

> Chen et al. (2020) align clauses using timestamps, while Li et al. (2022) use speaker turns. Both methods require a transcript. Our aligner uses transcripts during training but takes only audio as input at test time.

U04 第 4 題選 A、U05 第 5 題選 B。

## C · Data collection

保留敘事順序與非刻意修飾的英文。兩位讀者都想知道保留兩次朗讀的決定適用所有受試者，還是只適用停下來的六位。原文沒有答案。

**原稿**（逐字保留）

> We asked each speaker to read the same paragraph twice. For the second reading we switched off the monitor. Six speakers stopped at the line break, so we retained both readings and marked the pause by hand.

U04 第 12 題平手、U05 第 10 題平手。

## D · Method (LaTeX)

保留 LaTeX 引用、符號、比例與式號，刪去缺乏依據的整合成效。映射與探針的關係仍要作者補充，最後兩句也連用 We 起頭。

**原稿**

> Our approach: we leverage a frozen encoder from \citet{bao2021} to compute $h_i$ for each token; subsequently, we train a linear probe with cross-entropy loss. The split is 8:1:1 for training, development and testing. We set $f: X \to Y$ as in Eq.~\ref{eq:map}—a design choice that plays a pivotal role in ensuring seamless integration.

**改稿 · U02**

> We split the data into training, development, and test sets in an 8:1:1 ratio. A frozen encoder from \citet{bao2021} computes $h_i$ for each token. We then train a linear probe with cross-entropy loss. We define $f: X \to Y$ as in Eq.~\ref{eq:map}.

U04 第 8 題選 B、U05 第 7 題選 B。

## E · Evaluation

將量尺縮寫寫成完整英文。流暢度平均數仍是 4.1。原稿沒有說明偏好分數高於 50 時傾向哪一方，不能自行假定。

**原稿**

> It is worth noting that we report preference scores (50 = equal) and fluency ratings (1 = poor, 5 = excellent). Moreover, 3 annotators independently rated each of 240 outputs for fluency. The mean fluency rating was 4.1 (Table 3). Taken together, these results paint a compelling picture of the strengths of our system.

**改稿 · U02**

> We report preference scores and fluency ratings. A preference score of 50 indicates equal preference. For each of the 240 outputs, 3 annotators independently rated fluency on a scale from 1 for poor to 5 for excellent. The mean fluency rating was 4.1 (Table 3).

U04 第 2 題選 B、U05 第 3 題選 A。

## F · Regression diagnostics

在迴歸診斷中，leverage 是帽子矩陣對角元素所對應的統計量。保留該名詞、兩個負號和圖號，沒有為消除警示而換詞。

**原稿**（逐字保留）

> We computed the leverage of each observation from the diagonal of the hat matrix. Removing the two observations with the highest leverage changed the slope from −0.18 to −0.11 (Figure 4).

U04 第 1 題平手、U05 第 8 題平手。

## G · Discussion

移除重複保留語，留下自願參與、調整變項、每次多 1.3 分的關聯、信賴區間，以及不能做因果推論的理由。

**原稿**

> It is important to note that the association could perhaps be interpreted as potentially suggesting a link between attendance and scores. In the 72 students who opted in, each additional session attended was associated with a 1.3-point higher final score after adjustment for prior grades (95% CI 0.2 to 2.4). Students chose how many sessions to attend, so we cannot infer a causal effect. Ultimately, these findings pave the way for a deeper understanding of educational success.

**改稿 · U03**

> Among the 72 students who opted in, each additional session attended was associated with a 1.3-point higher final score (95% CI 0.2 to 2.4) after adjustment for prior grades. Students chose how many sessions to attend, so we cannot infer a causal effect.

U04 第 5 題選 B、U05 第 2 題選 A。

## H · Limitations

刪除適用任何研究的前言及展望。兩句都用了 declined，研究限制仍然清楚。研究者沒有訪問拒絕視訊看診的病患，無法得知他們拒絕的原因。

**原稿**

> As with any study, there are a number of limitations that warrant careful consideration. The interviews took place at a single rural clinic, and we did not interview patients who declined a video visit. We therefore cannot say why those patients declined. Moving forward, further work will be needed to shed light on this important topic and to advance the field as a whole.

**改稿 · U03**

> The interviews took place at a single rural clinic, and we did not interview patients who declined a video visit. We therefore cannot say why those patients declined.

U04 第 9 題選 B、U05 第 1 題選 B。

## I · Methods

維持原句，第二次 percentile 說明超過門檻的權重要改成何值。多篇文獻間的分號保留。

**原稿**（逐字保留）

> We used inverse probability weighting to account for loss to follow-up (Robins et al., 1995; Hernán and Robins, 2020). We truncated weights above the 99th percentile at that percentile. The largest weight fell from 31.2 to 8.7.

U04 第 3 題平手、U05 第 11 題平手。

## J · Results

三次都移除頭尾套話。第一和第三份把兩個指標放在同一句，第二份只刪頭尾。各版都保留快取、保留集、毫秒單位與方向。

**原稿**

> A closer look at the data offers additional insight into the way the system behaves. On the held-out set, the median delay fell from 42 ms to 37 ms with caching enabled. At the 95th percentile, however, the delay rose from 81 ms to 94 ms. These observations bring into focus the importance of considering multiple aspects of performance when interpreting the results of an evaluation.

**改稿 · U01**

> With caching enabled, the median delay on the held-out set fell from 42 ms to 37 ms, but the 95th-percentile delay rose from 81 ms to 94 ms.

U04 第 11 題選 B、U05 第 12 題選 B。

**改稿 · U02**

> On the held-out set, the median delay fell from 42 ms to 37 ms with caching enabled. At the 95th percentile, however, the delay rose from 81 ms to 94 ms.

U04 第 6 題選 B、U05 第 9 題選 B。

**改稿 · U03**

> With caching enabled, median delay on the held-out set fell from 42 ms to 37 ms, while 95th-percentile delay rose from 81 ms to 94 ms.

U04 第 7 題選 B、U05 第 4 題選 B。

