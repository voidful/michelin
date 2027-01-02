# How strongly can the paper state this claim?

**先把讀者能從表裡讀出的結果寫清楚，再看哪一句需要推論。** 同一段可以直接報告差異，明確指出例外，並把原因寫成假說。若作者只提供結果，就停在結果。

## Edit one claim at a time

1. Underline the **claim**, including its direction, any negation and the population it covers. Split a measured outcome from its suggested explanation, even when they share a sentence. Check the record for each part separately. Keep the author’s certainty about *each* proposition.
2. Read the **evidence** without the draft's adjectives. What could a reader verify in the table, protocol or proof? State that much clearly, including a loss or reversal. Name the comparator and the setting once where they apply. Repeat them if a new paragraph, caption or abstract needs to stand alone.
3. Check **each qualifier** by removing it temporarily. Would the change turn an estimate into a fact about a population, a hypothesis into an observation, an association into a cause, or an untested case into a failure? Restore it. If it merely repeats the same doubt or answers an objection nobody raised, cut it. A scope condition and an uncertainty marker often do different jobs.
4. **Read the revision in both directions.** What would a skeptical reader think was established? What would they still be able to learn? If the first answer exceeds the evidence, narrow the subject, outcome or quantifier. If the second loses a measured difference or documented decision, restore it. Check the strongest sentence again in the title, abstract and conclusion.

When evidence is missing or inconsistent, retain the defensible part and flag the precise gap outside the paper. If the author’s intent is unclear or the requested edit is language only, leave the disputed claim intact and query it. Never silently change a scientific conclusion. Note any material correction and the evidence for it in the change list.

## Match the sentence to the evidence

| Evidence supplied | Wording to keep or restore | Boundary to check |
|---|---|---|
| Protocol, definition or completed decision | “We froze the encoder.” Give the documented reason if it matters. | A planned analysis stays in the future. An intended benefit does not establish that it occurred. |
| Measured comparison | “On the test set, A scored higher than B.” Give the metric, values and exceptions available. | A sample ordering alone says nothing about statistical significance, other systems or future runs. A negative finding deserves equal specificity. |
| Estimate with uncertainty | Give the estimate, reference, unit and interval. State a supported inference at the level warranted by the analysis. | Check the correct null, usually 0 for differences and 1 for ratios. A nonsignificant test alone cannot establish equality. An equivalence claim needs a justified margin and appropriate evidence. |
| Association, intervention or ablation | Describe the observed association or the change under the tested intervention. Keep a warranted causal claim at the identified scope. | Check assignment, controls, estimand and assumptions. A change after ablation alone need not identify why it occurred. |
| Explanation, transfer or author judgment | Keep the author’s reasoned interpretation. Mark it as such with “we hypothesize”, “may reflect” or the original wording as appropriate. | Name the actual uncertainty. Preserve competing explanations when supplied. Never invent one for balance. |
| Formal proof or counterexample | “Under A, we prove B.” A valid counterexample can refute a universal claim. | Preserve every hypothesis and quantifier. Keep the proved object distinct from the implemented algorithm. |

A proposed extension “could potentially improve recall” can convey genuine uncertainty. On its own the phrase gives no reason to edit. “Might perhaps have improved” attached to a recorded test score needs a closer look. Verify whether the author means the score in hand or the expected gain on new data.

A disclaimer earns space when it changes what readers can infer or is required by the venue. Keep a concrete sampling limitation next to the result. Remove rehearsals of hypothetical criticism, repeated apologies and blanket withdrawals that erase what the authors know. “We did not test transfer” and “transfer failed” describe different records. Retain materially adverse results even when they complicate the abstract.

## Same evidence, different starting points

These examples are fictional. They supply no facts for another draft.

**Observation and explanation.** The table reports 18 errors with the full model and 27 without the parser on the test set. The authors suspect boundary errors but did not label error types.

- Too strong. “Removing the parser proves that boundary errors caused the increase.”
- Too guarded. “The number of test errors might perhaps have risen without the parser.”
- Edited. “On the test set, the full model made 18 errors and the model without the parser made 27. We suspect that boundary errors account for the increase, but we did not label error types.”

**A reversal.** The same evaluation shows that Atlas beat Reed on news and trailed it on dialogue. Only these two corpora were tested.

- Too strong. “Atlas consistently outperforms Reed.”
- Too guarded. “We cannot draw any conclusions about the relative performance of these systems.”
- Edited. “Atlas outperformed Reed on news and scored lower on dialogue.”

**Uncertain direction.** The only evidence is a rate ratio of 0.92 for A relative to B with a 95% CI of 0.76 to 1.11. No equivalence analysis was supplied.

- Too strong. “A reduces the rate.” “The two rates are equivalent” also exceeds the evidence.
- Too guarded. “The study tells us nothing about the rate.”
- Edited. “The estimated rate ratio for A relative to B was 0.92 (95% CI 0.76 to 1.11).”

**Keep a meaningful qualification.** In “In this sample, the association may reflect prior experience”, the first phrase limits the population and the second qualifies an explanation. Keep both. If the author has no explanation, never introduce this one.

## Calibrate against work in the field

When the author supplies comparable papers, choose a passage about the same kind of claim in the same section. Read the relevant table or proof, then the interpretation. Identify where the writer switches from reporting to explaining. Borrow that distinction. Do not import the paper's numbers, scope, mechanism or style quirks. Do not impose a target number of hedges.

The [reading notes](claim-sources.md) pair results and interpretations in seven pre-GPT-4 papers. In the CLI, `--academic` can flag candidate phrases. Only reading the evidence can settle the claim.
