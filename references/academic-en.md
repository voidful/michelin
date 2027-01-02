# Academic English & Pre-GPT-4 Conference Conventions

> 繁中導覽：本文件整理 GPT-4 發布前（2017–2022）ACL、NAACL、EMNLP、ICML、ICLR 與 NeurIPS 等頂會論文的寫作慣例，以及 2024–2026 實證研究與 Threads／X／小紅書社群歸納出的英文學術去 AI 味作法（含 Area Chair 視角先審論點、禁止機械同義詞替換，以及避開濫用 `:`、`;`、破折號與 `(50 = equal)` 這類生硬括號注釋）。

The goal of scholarly English editing is precision, verifiability, and natural authorial control. Good academic prose in top ML and NLP venues is neither promotional nor chatty.

## 1. What changed after ChatGPT and GPT-4 (empirical findings)

Large-scale corpus studies comparing pre-2023 papers with 2023–2026 submissions highlight three distinct AI-writing waves:

1. **First wave (2023–2024 excess style vocabulary)**: Analyses of PubMed and arXiv abstracts (Kobak et al., *Science Advances* 2025; Liang et al., 2024; Geng & Trotta, Findings of ACL 2025) found abrupt spikes in ornate verbs and adjectives rarely used by pre-2023 researchers: `delve`, `underscore`, `intricate`, `meticulous`, `pivotal`, `realm`, `showcasing`, `commendable`, `versatile`, `tapestry`, `multifaceted`, and boilerplate transitions (`Additionally,`, `Moreover,`, `Furthermore,`).
2. **Second wave (2025–2026 rhetorical inflation and contrast templates)**: Studies of 8,485 ICLR submissions from 2017 to 2025 and arXiv CS categories through 2026 (OpenReview 2026 counterfactual rhetorical style analysis; So, 2026) show that even after authors dropped `delve`, AI-assisted drafts surged in visionary framing and formulaic contrast constructions (`Rather than X, we Y`, `Not only X, but also Y`, `It is not X, it is Y`).
3. **Defensive over-hedging (2026 anticipated-reviewer style)**: Controlled rewriting experiments on 77 pre-ChatGPT computer science paper paragraphs (arXiv:2610.11355, 2026) found that newer LLMs inject redundant, ungrounded qualifications to appease imagined reviewers. Human readers rated these hedged rewrites as harder to read and less confident than the original pre-2023 authors.

Remember: no single word proves AI authorship, and perplexity-based AI detectors systematically misclassify clear non-native scholarly English (Liang et al., 2023). Fix patterns that weaken clarity or credibility, not a writer's legitimate non-native voice.

## 2. Hard punctuation and parenthetical rules

Community audits across X, Threads, and open-source anti-slop skills consistently flag four punctuation habits that make English prose read machine-generated:

### Avoid colons (`:`) inside running prose

- **AI tell**: Using a colon mid-sentence as a punchy label or restatement shortcut (`The problem: gradients vanish.`, `Key takeaway: larger batches hurt calibration.`, `Our approach: we freeze the encoder.`) or forcing every heading and bullet into a `Label: explanation` cadence.
- **Human fix**: Write a full sentence with an ordinary verb (`Gradients vanish after layer 12.`, `Larger batches hurt calibration.`, `We freeze the encoder during fine-tuning.`).
- **Keep `:` only for**: Formal mathematical notation or ratios, BibTeX/metadata fields, displayed equation introductions, and a grammatically complete lead-in sentence introducing a vertical list.

### Avoid semicolons (`;`) between prose clauses

- **AI tell**: Stitching loosely related independent clauses with semicolons (`The model converges quickly; however, memory usage remains high; furthermore, accuracy drops on long inputs.`). Most working ML/NLP researchers rarely write prose semicolons.
- **Human fix**: Split with a period, or connect with `and`, `but`, `while`, or `although` (`The model converges quickly, though memory usage stays high. Accuracy also drops on long inputs.`).
- **Keep `;` only for**: Multi-paper citations such as `(Vaswani et al., 2017; Devlin et al., 2019)` and complex list items that already contain internal commas.

### Avoid awkward parentheses `()` and shorthand glosses

- **AI tell**: Stuffing compressed key-value glosses or editorial side-comments into parentheses, such as `(50 = equal)`, `(0.500 = chance)`, `(1 = low, 5 = high)`, `(higher is better)`, or piling multiple parenthetical asides into one paragraph.
- **Human fix**: Express scales and interpretations in plain English prose or move them to a table caption or footnote.
  - Awkward: `We report win rate (50 = equal) and human ratings (1 = poor, 5 = excellent).`
  - Natural: `We report win rate, where 50 indicates parity between systems, alongside human ratings on a 1-to-5 scale.`
- **Keep `()` strictly for standard scholarly roles**:
  - Citations: `(Devlin et al., 2019)`
  - First-use acronyms: `natural language inference (NLI)`
  - Exact statistics and hyperparameters: `(p < 0.01)`, `(n = 120)`, `(lr = 3e-5)`
  - Cross-references: `(Table 2)`, `(Section 3.1)`, `(Eq. 4)`

### Avoid em-dash (`—`) clutter

- **AI tell**: Dramatic mid-sentence `— asides —` appearing once or twice per paragraph.
- **Human fix**: Use commas, a period, or restructure the clause. In ACL/ICML/NeurIPS prose, plain commas and shorter sentences read cleaner than em dashes.

## 3. Pre-GPT-4 ACL / NAACL / ICML / ICLR / NeurIPS conventions

Before late 2022, accepted papers at ACL, NAACL, EMNLP, ICML, ICLR, and NeurIPS shared clear, restrained structural habits:

| Section | Pre-GPT-4 convention | Post-2023 AI-draft tell to cut |
|---|---|---|
| **Title** | Direct task, method, or empirical claim (`Attention Is All You Need`, `BERT: Pre-training of Deep Bidirectional Transformers...`, `LoRA: Low-Rank Adaptation...`). | Hype metaphors (`Unleashing`, `Revolutionizing`, `Bridging the Gap`, `Towards a Holistic Paradigm`). |
| **Abstract** | 4–5 tight moves in 120–200 words: concrete problem, gap in prior work, proposed method, exact numbers on named benchmarks, optional code release. | Opening with `In recent years, rapid advancements in...`; closing with `Our work paves the way for future breakthroughs.` |
| **Introduction** | Start directly with the technical problem or concrete example in sentence 1. State 2–4 concrete, falsifiable contributions. | 2–3 paragraphs of textbook background before mentioning what the paper actually does; inflated contribution bullets. |
| **Related Work** | Organize by mechanism or assumption; state concrete differences (`Unlike X (2020), which requires paired data, we train...`). | Sequential summary list (`Author A proposed... Author B introduced...`) ending in `However, these approaches fail to capture intricate nuances.` |
| **Method** | Define symbols before use; explain design choices with plain verbs (`compute`, `project`, `minimize`, `train`, `sample`). | Over-dressed verbs (`leverage`, `harness`, `facilitate`, `orchestrate`, `seamlessly integrate`) and `Step 1: ...` chat-style formatting inside prose. |
| **Experiments** | Report datasets, metrics, baselines, ablations, and failure cases cleanly. Let numbers carry the claim (`Table 2 shows a 2.3-point drop when removing X`). | Editorializing (`These compelling results vividly underscore the pivotal superiority of our framework`). |
| **Limitations** | State claims cleanly in Results; place concrete, evidence-backed scope limits (compute, language coverage, dataset bias) in a dedicated `Limitations` section. | Defensive hedging tacked onto every single result sentence even when the experiment supports the claim. |

## 4. Practical workflow & common pitfalls (from X, Threads, and Xiaohongshu)

Working researchers sharing NeurIPS/ICML/ACL submission advice on Xiaohongshu, X, and Threads converge on four field-tested habits that prevent "polish" passes from making a manuscript sound *more* artificial:

1. **Area Chair pass before prose polish**: Read the draft like an Area Chair first (the core rule behind `vibe-paper-deai`). Strip inflated claims, vague ablations, and unsupported significance statements before touching sentence style, while keeping every experimental fact intact.
2. **Never do blind synonym swapping**: Automated paraphrasing tools or mechanical thesaurus swaps corrupt fixed domain terms (e.g., mutating `convolutional neural network` or `cross-entropy loss`) and turn plain verbs into louder AI tells (`important` → `pivotal`/`crucial`) while leaving the exact same mechanical sentence skeleton behind.
3. **Run the three-pass edit**:
   - *Pass 1 (Cut empty evaluations)*: Delete closing filler sentences that add zero data or citations (`In summary, this study holds great significance...`, `These findings pave the way...`).
   - *Pass 2 (Unpack nested clauses)*: Split over-long nested clauses into clean semantic sentences and replace unnecessary passive voice with concrete actors (`We evaluate...`, `Table 2 reports...`).
   - *Pass 3 (Read-aloud filter)*: Read each paragraph aloud and cut any sentence that glides smoothly yet conveys no new experimental fact, constraint, or logical step.
4. **Use structural prompts and verify every anchor**: Never ask an LLM to "polish this to sound more advanced/academic" — vague prestige prompts reliably trigger AI bloat. Lock domain terms, symbols, and citations first, and cross-check that every citation matches the exact claim and every figure/table number matches the body text.

## 5. Before and after examples

### Abstract (NLP / ACL style)

Before (AI-flavored):

> In recent years, rapid advancements in large language models have revolutionized natural language processing. However, evaluating long-context reasoning remains a pivotal challenge: existing benchmarks often overlook intricate multi-hop dependencies; furthermore, human evaluation is costly (50 = equal performance). In this paper, we delve into this crucial gap—introducing a meticulous, comprehensive framework that leverages synthetic perturbations to showcase model robustness. Our empirical findings underscore the transformative potential of our approach and pave the way for future research.

After (Pre-GPT-4 ACL/NAACL register):

> Long-context benchmarks often test retrieval rather than multi-hop reasoning across distant paragraphs. We introduce a perturbation suite that swaps intermediate facts in 1,200 multi-document questions while keeping surface lexical overlap constant. Across five open-weight models, accuracy falls by 14.2 to 23.8 points under factual swaps, even when retrieval recall stays above 90%. Training on 8,000 perturbed examples recovers 9.4 points on held-out domains without hurting standard QA scores. Code and data are released for reproducibility.

### Experimental result (ML / ICML / NeurIPS style)

Before:

> Key finding: removing the auxiliary loss degrades calibration across all splits; moreover, variance increases noticeably (0.00 = perfect calibration)—underscoring the vital role of regularization in ensuring robust generalization.

After:

> Removing the auxiliary loss increases expected calibration error from 0.031 to 0.058 across all three test splits and doubles run-to-run variance across five random seeds.

## 6. Prompting checklist when drafting with an LLM

When you ask an LLM to polish or revise academic English, include these explicit constraints:

1. Preserve all numbers, citations, equations, fixed domain terms, dataset names, and claim strength verbatim. Do not invent results, swap fixed terminology, or add unrequested defensive caveats.
2. Do not use mid-sentence colons (`:`), prose semicolons (`;`), or em dashes (`—`). Use periods, commas, or standard conjunctions instead.
3. Do not insert parenthetical shorthand glosses like `(50 = equal)` or chatty parenthetical asides. Use parentheses only for citations, first-use acronyms, exact statistics such as `(p < 0.01)`, and figure or table references.
4. Avoid post-2023 hype and excess style vocabulary (`delve`, `underscore`, `intricate`, `meticulous`, `pivotal`, `showcase`, `tapestry`, `leverage`, `seamlessly`, `plays a crucial role`).
5. Match pre-2023 ACL, NAACL, ICML, ICLR, and NeurIPS prose: open directly with the problem, use plain verbs, vary sentence length naturally by information unit, cut empty evaluative summaries, and stop when the evidence is stated.
6. Preserve clear non-native English phrasing unless a sentence is ambiguous or ungrammatical.
