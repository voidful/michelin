# 怎麼說清楚一句話哪裡「用力過猛」

**先說出那句話讓讀者看見了什麼。** 同一句「他搬走那晚，冰箱忽然很大」，把「很大」換成「我很孤單」，讀者就看不見兩人曾共用的空間。這個意外的形容值得留。若再接「孤獨的巨浪在我心中翻湧」，敘述忽然從冰箱移到海上，還規定了情緒的強度。單看這兩句，我會試刪後一句。若前面幾段一直在寫潮汐與離別，判斷可能改變。

這是編輯示例。以下分開記錄英文材料、譬喻研究和 Michelin 的實作取捨。查讀日期為 2027-01-02。

## 《經濟學人》實際比較了什麼

[〈How to spot AI writing〉](https://www.economist.com/culture/2026/07/30/how-to-spot-ai-writing)發表於 2026-07-30。本次無法直接開啟原刊全文或核對圖表。可讀材料包括以下幾組。

- [John Gruber 刊出的段落存檔](https://github.com/crocidb/feeds/blob/f2ee8af0670ed7f47ea5de29ace63464d7f6fead/library/categories/General/daring-fireball/the-economist-how-to-spot-ai-writing.md)與 [Danny Smith 的摘錄](https://github.com/dannysmith/dannyis-astro/blob/1ac17ec437ed2239ccd7bd63d8079b8cf6349a12/src/content/notes/2026-08-14-how-to-spot-ai-writing.md)有重疊，算同一份原始報導的引文。可對照 [Daring Fireball 的文章頁](https://daringfireball.net/linked/2026/08/11/economist-ai-writing)。
- [Claudio Cammarano 的摘要](https://github.com/ClaudioCamm/claudio-cammarano-site/blob/f1e93609fd70eb632e60555faddadcdc6f646e95/src/curated/2026-07-30-economist-ai-writing-detection.md)整理了用詞、名詞化、排比和對照句。[edwinhu 的讀書筆記](https://github.com/edwinhu/workflows/blob/1613b6784d147432e70650c001951a8ad196cb0b/skills/ai-anti-patterns/references/12-economist-2026-corpus-study.md)也談到同期社論以及該專案自己的數據。這些評論不能當作原刊獨立重複實驗。
- 中文讀者提出的疑問是「為什麼新奇的比喻有的自然，有的卻很生硬」。這是一個另外的編輯問題。下面的中文做法不能歸為原刊結論。

按公開引文，編輯給 ChatGPT、Claude、Gemini 和 Grok 的是該刊文章的**摘要**，要求不查網路，另寫文章。比較涉及 55,940 句、約 120 萬個詞，另參照 CNN、《紐約時報》、《華盛頓郵報》和 1950 至 2022 年間出版的暢銷小說選段。這種設計能觀察模型在特定寫作任務的傾向，無法推出一篇中文散文或英文論文的作者身分。

| 可以追溯的觀察 | 實際編修時問什麼 |
|---|---|
| 引文提到更新後的模型使用破折號的方向不同。當次比較只有 Claude 高於人類，ChatGPT 低於其他受比較者。 | 這裡的停頓是否有用？一般文章依文類判斷。論文正文按第 12 條拆句，屬於行文約定。 |
| 引文提到較長的句子、多用 and、逗號和分號較少，括號及專家引語也少。 | 句中何處已從量測轉入解釋？分句後條件還管得到嗎？已有引文就保護好，沒有來源就註明缺口。切勿編造引語或補標點來湊比例。 |
| 引文談到用長字包裝簡單陳述。摘要另提到名詞化、部分曾流行的字眼減少。 | 能從原稿找回具體的動作與負責人嗎？有固定定義的長術語和原本精準的被動句照留。 |
| 摘要和讀書筆記談到否定對照與三項排比。 | 去掉否定後會讓人誤會哪一點？三項是三個結果，還是同一個評價換字說三遍？單看句型無法判斷作者是否在防禦。 |

## 有人研究譬喻的「生命力」嗎

有研究把這個直覺拆成情緒、創意、語境和新奇感來看。以下依作者釋出的資料集說明及 ACL Anthology 收錄的研究摘要整理，未重做實驗。沒有一項足以把「中文讀來生硬」直接當成生成來源的判準。

| 研究和查讀範圍 | 能幫助編輯區分的問題 |
|---|---|
| Regneri、Aghajari 和 Kroedel（2026），[Artful Writing, Authentic Emotions](https://aclanthology.org/2026.nonliteral-1.6/) | 在詩歌和科普材料中比較人與模型針對相同概念寫的譬喻。詩歌樣本裡，人寫的譬喻在傳達情緒上較突出。摘要也報告人類標註者難以分辨來源。能感到什麼和猜中誰寫的是兩件事。 |
| Liu 等人（2025），[CMGBench](https://doi.org/10.3724/2096-7004.di.2025.0084) 的[作者資料說明](https://github.com/PreciousLiu/CMGBench) | 810 個中文例子涵蓋明喻和隱喻，標示本體、喻體、字面對應及部分詞的語境義。可用來思考「在寫誰、借了什麼、語境改變了哪個詞」。這份資料不提供「自然」的分數線。 |
| Reimann 和 Scheffler（2024），[When is a Metaphor Actually Novel?](https://aclanthology.org/2024.law-1.9/) | 讀者覺得新奇，和字典是否已收錄這個意思，常有出入。面對罕見搭配，先找上下文線索。 |
| Sitter 等人（2026），[Decomposing Creativity](https://aclanthology.org/2026.nonliteral-1.11/) | 小型德文資料中，譬喻密度和原創性評分的關聯只出現在文學子集。旅行文字和文學語料的年代也不同，不能把差異全歸因於文類，更不宜規定每段該有幾個譬喻。 |

研究摘要可回查 ACL Anthology 的 [2026 年工作坊紀錄，第 6、11 篇](https://github.com/acl-org/acl-anthology/blob/52b150ceced02ac5da46a3e16d4a62e6614e1932/data/xml/2026.nonliteral.xml)及 [2024 年工作坊紀錄，第 9 篇](https://github.com/acl-org/acl-anthology/blob/52b150ceced02ac5da46a3e16d4a62e6614e1932/data/xml/2024.law.xml)。

## 兩個改稿示例

**英文先看證據有沒有被連接詞混在一起。** 假設紀錄只支持下列句中的資訊。

> On cold mornings the doors stayed shut longer and the sensors recorded lower temperatures and slower motors may explain the delay.

可改為以下兩句。

> On cold mornings the sensors recorded lower temperatures and the doors stayed shut longer. Slower motors may explain the delay.

前兩項是觀察，後一項是解釋。條件和 may 都有用。用 because 連起來就會多出一項因果主張。若只改標點，仍要檢查這層意思。

**中文先看拿掉意象損失什麼。** 句子「她從舊大衣裡掏出一張又一張車票。那個冬天從口袋裡下了車。」讓時間和搭車共享一個動作。放進月票到期公告，讀者卻要多讀一句才找到期限。判斷時交代具體詞、上下文和讀者要做的事。缺乏上下文時，保留可能的讀法。

工具只標位置。長句、動作名詞或同句切換畫面都可能合理。原稿裡只有一個比喻，甚至沒有「像」字，也要靠編輯回到情境判斷。修訂後重讀全文，檢查是否保住原有的視角、事實和限制。

## 工具能看到多少

Michelin 0.4.3 的文字工具只做局部查找。三項提示的條件由專案選定，與原刊統計無關。

- `C07.en.and_chain` 留意同一句裡至少 30 個英文詞、至少三次 and、至多一個逗號的段落。還要有四個較長的片段，至少兩處接續部分有主語或動詞的線索。它無法認定每一段都是子句。
- `C09.en.action_stack` 找相距很近的兩個動作名詞搭配 of，例如 completion of 和 publication of。它不推測實際的執行者。
- `C11.zh.image_stack` 尋找同一句裡相鄰的兩種不同意象，只涵蓋部分比喻句型、量詞和常見搭配。像「站牌還在等人」這種沒有標誌詞的擬人，必須靠上下文判斷。

在七篇 GPT-4 發布前的英文論文上試跑時，第一版曾標出 RoBERTa 的一段正常並列。收窄條件後，這七篇轉錄未觸發兩條英文新提示。CMGBench 的 810 筆原文短例也未觸發中文意象切換提示。這批例句最長只有 48 字。這些檢查無法估計對新稿件的誤報率或漏報率。
