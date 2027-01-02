# English copy

The goal is authored, context-specific English. The goal is not to make every text casual, fragmented, or idiomatic.

## Diagnose by function

| Context | Desired behavior | Common AI-flavor risk |
|---|---|---|
| Product UI | Short, actionable, consistent | Polite filler, vague buttons, noun stacks |
| Technical docs | Searchable, reproducible, stable | Unnecessary persuasion, erased terminology |
| Marketing | Specific benefit and proof | Generic transformation claims, fake urgency |
| Research | Precise, sourced, bounded | Inflated significance, vague attribution |
| Executive update | Actor, state, risk, next action | Abstract status language, passive ownership |
| Editorial | Point of view supported by observation | Manufactured insight, rhetorical templates |

## High-impact patterns

### Ceremonial openings

Avoid openings that announce relevance instead of showing it:

- In today's fast-paced landscape
- As technology continues to evolve
- It is important to note that
- Let us explore
- Here is what you need to know

Start with the event, constraint, decision, scene, or evidence.

### Generic transformation language

Words such as `empower`, `unlock`, `seamless`, `cutting-edge`, `robust`, `holistic`, and `revolutionize` are not forbidden. They need an object and evidence.

Before:

> Our cutting-edge platform empowers teams to unlock seamless collaboration.

After:

> Put a decision in the thread. The owner, deadline, and open questions stay attached to it.

### False contrast

Before:

> The problem is not a lack of data. It is a lack of clarity.

After:

> Five dashboards use different definitions of an active account.

Keep a contrast only when both sides are real alternatives that the argument must distinguish.

### Vague authority

Before:

> Studies show that users prefer intuitive experiences.

After with a source:

> In the June usability study, 9 of 12 participants searched before opening a category.

After without a source:

> We are placing search first in this version. The decision still needs usability testing.

### Tricolon habit

A three-item list is useful when the content has three parts. It becomes a tell when every claim arrives in threes. Let the information determine the count.

### Metronomic rhythm

Do not vary sentence length by adding random fragments. Vary the unit of thought. A short sentence can carry a decision. A longer sentence can carry a condition, comparison, or causal chain that would be damaged by splitting.

### Manufactured endings

Avoid ending every section with a slogan, universal lesson, or restated thesis. End on a result, limitation, action, image, quotation, or unresolved tradeoff when appropriate.

### Punctuation and parenthetical discipline

Community audits on X and Threads, alongside empirical studies of LLM writing, show that punctuation habits quickly make English prose feel synthetic:

- **Mid-sentence colons (`:`)**: Avoid using colons as punchy restatement shortcuts (`The problem: nobody checks edge cases.`, `Key finding: latency doubled.`). Write a normal sentence with a verb instead. Keep colons for vertical list lead-ins after a complete sentence, ratios, or formal labels.
- **Prose semicolons (`;`)**: Avoid joining ordinary clauses with semicolons. Split into two sentences with a period, or use `and`, `but`, or `while`. Keep semicolons for multi-author citations `(A, 2020; B, 2021)` and lists whose items contain internal commas.
- **Awkward parentheses `()` and shorthand glosses**: Do not insert compressed key-value glosses such as `(50 = equal)` or `(1 = poor, 5 = excellent)` or stack side-comments inside parentheses. State scales and explanations in plain prose (`where 50 indicates parity`, `on a 1-to-5 scale`). Reserve parentheses for citations, first-use acronyms, exact statistics like `(p < 0.01)`, and table or figure pointers.
- **Em dashes (`—`)**: Avoid using em dashes for dramatic mid-sentence asides in every paragraph. Prefer commas, periods, or cleaner clause order.

### Academic and research papers (pre-GPT-4 conventions)

For ACL, NAACL, EMNLP, ICML, ICLR, NeurIPS, and journal prose, follow pre-2023 scholarly conventions: open directly with the technical problem, use plain verbs (`compute`, `measure`, `train`, `evaluate`), avoid post-2023 excess style words (`delve`, `underscore`, `intricate`, `meticulous`, `pivotal`, `showcase`, `tapestry`), and place evidence-backed limitations in a dedicated Limitations section instead of adding defensive hedges to every sentence. See [references/academic-en.md](academic-en.md) for section-by-section conventions, before/after examples, and a prompting checklist.

## Active voice without dogma

Name the actor when responsibility matters:

- `The team changed the threshold` is clearer than `The threshold was changed`.
- Passive voice is valid when the actor is unknown, irrelevant, or intentionally backgrounded.
- Systems can be grammatical subjects when the system truly performs the action. Do not force a person into every technical sentence.

## Voice without costume

A voice profile should describe structural habits:

- sentence and paragraph distributions
- degree of directness
- preferred evidence types
- use of first person, questions, fragments, asides, and humor
- domain vocabulary
- typical openings and endings
- boundaries and anti-patterns

Do not define voice by a list of signature phrases. Repeated catchphrases turn a voice into a caricature.

## Non-native English

- Non-native English is not defective English.
- Preserve legitimate lexical and rhetorical choices when they are clear and appropriate.
- Do not replace a writer's voice with generic US marketing English to satisfy an AI detector.
- Correct ambiguity, grammar errors that impede meaning, and genre mismatches. Do not erase identity.

## Final checks

- Does every claim have an actor, evidence, or explicit status as judgment?
- Did the revision change facts, certainty, or responsibility?
- Are the opening and ending doing content work?
- Did you remove mid-sentence colons, prose semicolons, em-dash clutter, and awkward `(50 = equal)` parenthetical glosses?
- Do paragraphs differ because their functions differ?
- Is the voice appropriate for this publication and audience?
- Did any local rewrite create a new cliché elsewhere?
