# Michelin

[English](README.en.md) · [繁體中文](README.md)

`michelin` is a bilingual (`zh-TW` / `en`), cross-modality anti-AI-flavor Agent Skill and zero-dependency CLI toolkit. It diagnoses templated copy or UI design first, preserves facts and constraints while fixing only the failed patterns, and verifies outputs through independent blinded A/B evaluation.

It supports:

- English and Traditional Chinese (Taiwan) copywriting, including technical docs and academic papers
- [English sentence structure](references/copy-en.md) and [Chinese figurative language](references/copy-zh-TW.md) with [sources and examples in Chinese](references/economist-reading.md)
- [18 academic editing checks](references/academic-en.md) cover eleven content checks and seven sentence checks
- Visual and frontend design critique for websites, product UI, dashboards, forms, docs, and slides
- Auditing, targeted rewriting, and redesigning existing drafts
- Building brand voice and design profiles from real samples (`templates/voice-profile.yaml`, `templates/design-brief.yaml`)
- Independent blind A/B validation, non-inferiority quality gates, and targeted revision loops

[Skill instructions](SKILL.md) · [Academic English](references/academic-en.md) · [Scripts](scripts) · [Evals](evals) · [Templates](templates) · [Tests](tests) · [Validation status](VALIDATION.md)

## Why four layers instead of a banned-word list

Generic "humanizers" swap a few cliché words and often damage clarity or alter numbers. Michelin uses four layers:

1. **Lock protected spans** (facts, prices, limits, code, terms, brand rules) before any edit.
2. **Diagnose patterns** across structure, voice, design hierarchy, and localization.
3. **Revise only failed families** instead of rewriting the whole draft into casual prose.
4. **Verify independently** with blinded A/B evaluation plus quality and fidelity gates.

External AI detectors are never ground truth. Success means low origin distinguishability on a matched benchmark **without** losing factual fidelity, clarity, or non-native voice.

## Installation

### Agent Skills CLI (Claude Code, Codex, Cursor, Gemini CLI, OpenCode)

```bash
npx skills add https://github.com/voidful/michelin --skill michelin
```

Or copy this `michelin/` directory into your agent's skills folder:

```text
~/.agents/skills/michelin/
~/.claude/skills/michelin/
~/.codex/skills/michelin/
~/.cursor/skills/michelin/
```

### Claude Desktop / Web chat (no terminal)

Upload [`SKILL.md`](SKILL.md) in **Settings → Capabilities → Skills**, or paste the English quick guide / workflow from [`SKILL.md`](SKILL.md) and [`references/copy-en.md`](references/copy-en.md) into your prompt followed by your draft.

### Verify the package locally

All Python scripts use only the Python 3 standard library (no `pip install`). Run from inside the `michelin/` directory:

```bash
python3 scripts/validate_skill.py
```

To also run the pinned official `skills-ref` validator (requires `uvx` and network access):

```bash
python3 scripts/validate_skill.py --official
```

If you already installed `skills-ref` globally, run it from the **parent directory** of `michelin/`:

```bash
skills-ref validate ./michelin
```

## Prompt examples

```text
Use michelin in audit mode on this English product announcement. List only the top 3 issues with evidence. Do not rewrite yet.
```

```text
Use michelin to revise this release note. Keep the technical tone and preserve `v3.2.0` and `max 500 req/min` verbatim. Remove ceremonial framing and vague claims.
```

```text
Use Michelin to revise this research abstract. Cut generic framing and unsupported praise. Preserve each result with its condition, units, direction, uncertainty and citations. Keep technical terms and clear sentences. List any missing evidence outside the abstract.
```

```text
Use michelin to audit this homepage HTML and screenshot. Point out template defaults first, then redesign hierarchy, components, and copy. Do not default to minimalist style.
```

```text
Use michelin calibrate mode with these 6 real posts to fill templates/voice-profile.yaml. Mark anything that cannot be inferred.
```

## Static lint CLI (`scripts/michelin_lint.py`)

Run from the `michelin/` directory (or call the script by its full path from any repo / CI pipeline):

```bash
# Single file (text output; auto-detects zh-TW, en, or bilingual)
python3 scripts/michelin_lint.py draft.md

# Multiple files or a directory -> JSON report for CI
python3 scripts/michelin_lint.py src/ --format json --output /tmp/ci-lint.json

# Read from stdin
cat draft.md | python3 scripts/michelin_lint.py - --fail-on never

# Check required verbatim strings (use single quotes around $ in bash!)
python3 scripts/michelin_lint.py draft.md \
  --require 'v3.2.0' --require 'max 500 req/min' --require '$29' \
  --output /tmp/lint-report.txt

# Ignore specific rules (or prefix) when overlapping with ESLint / jsx-a11y
python3 scripts/michelin_lint.py src/ --ignore D12.web.alt --ignore D07.web.inter

# List all built-in rule IDs without reading source code
python3 scripts/michelin_lint.py --list-rules
```

Key behaviors:

- **Exit codes**: `0` = passed threshold (or `--fail-on never`); `1` = findings matched `--fail-on` (default: `major`); `2` = input, file, or path error.
- **Output confirmation**: When `--output` is passed, the script writes the file and prints a one-line summary to stdout so CI logs never look silent on exit code `1`. If `--format` is omitted (`auto`), a `.json` output path automatically writes JSON.
- **JSON shape & directory scanning**: Single-file runs output `{"file", "counts", "findings", ...}`; multi-file/directory runs output `{"files", "counts", "reports": [...]}`. Directory scans skip `.git`, `__pycache__`, `node_modules`, `dist`, `build`, `.next`, `.venv`, and `venv`.
- **Overwrite protection**: Pointing `--output` at any input file (including symlinks/hardlinks) aborts with exit code `2` before writing.
- **Required strings**: `--require` checks exact case-sensitive strings across the file, places missing `F01.required` items first, and prints a passed/missing summary in both text and JSON reports.
- **Inline suppression & `--ignore`**: Add `michelin-ignore` or `michelin-ignore: D04.web.nested_cards` in a comment on the same or preceding line. Unknown `--ignore` rule names emit a warning on stderr.
- **Report language**: `--lang auto|en|zh-TW` controls report labels (`auto` uses `zh-TW` for `zh-TW`/`bilingual` files and `en` for `en` files; pass `--lang en` for English labels on bilingual docs).
- **Voice/design YAML templates**: `templates/voice-profile.yaml` and `templates/design-brief.yaml` are consumed by AI agents in `calibrate`/`revise`/`create` modes; `michelin_lint.py` does not load YAML config files automatically.

### Editing a paper

Read the introduction up to the proposed solution. Can the reader say who is affected, what each approach misses and which decision remains open in this task? Keep the scope local when other tasks already use the practice. Request missing evidence outside the manuscript.

Include the table or author notes where available. Use the [claim calibration guide](references/claim-calibration.md) to check what is known and where uncertainty begins. The [reading notes](references/claim-sources.md) trace these distinctions to seven pre-GPT-4 papers.

> State the observed comparison directly. Keep reversals and necessary limitations. Distinguish an untested explanation from a recorded result. Remove redundant disclaimers and list evidence gaps outside the draft.

Review `C01.en.gap_scope` against the preceding account of existing approaches. Check `C04.en.time_window` against the actual deadline. `C07.en.participle_tail` also covers trailing “motivating” clauses. These cues cannot establish a gap in the literature. See the [introduction retest](sims/report-2027-01-02-4.md).

`--academic` flags possible overclaims (`C02.en.overclaim`), stacked qualifiers (`C02.en.hedge_stack`) and blanket disclaimers (`C02.en.defensive_scope`). Each needs a reading of the evidence. See the [Sims retest](sims/report-2027-01-02-3.md).

Ordinary text checks include `C07.en.and_chain`, `C09.en.action_stack` and `C11.zh.image_stack`. Inspect changes of subject, scope or certainty. For Chinese imagery, read the scene before deciding what a literal paraphrase would lose. These minor prompts cannot assess literary quality. General punctuation guidance is separate from paper house style.

Directory scans include `.tex`, `.txt`, `.md`, `.markdown`, `.rst` and the web formats listed by `--help`. Pass other UTF-8 files such as `revision.out` directly. Use a complete phrase to guard an ordered change.

```bash
python3 scripts/michelin_lint.py manuscript/ --academic --locale en --alias 'SeqScore' 'sequence score'
python3 scripts/michelin_lint.py revision.out --academic --locale en --require 'from 42 ms to 37 ms'
```

`--academic` adds English text prompts for generic settings, preference comparisons, claim strength, consecutive transitions, three identical sentence openings, repeated “therefore” or “, which”, trailing commentary, nominalizations and em dashes. Assess each in context. Parallel steps and precise passives can be useful.

Repeat `--alias VARIANT CANONICAL` for confirmed variants. It searches text for exact, case-sensitive terms without changing them. Inspect first definitions, figures, units and citations yourself. The linter cannot parse every LaTeX macro, read text embedded in graphics or establish support from the original papers.

Separate checks for `42 ms` and `37 ms` pass even if the endpoints are reversed. Read the result with its metric and comparison groups. The English text rules `C01.en.empty_framing` and `C07.en.empty_summary` flag common phrases. Even with no findings, check whether the first and last sentences add evidence, a necessary transition or a limitation. Keep the statistical noun `leverage` when appropriate. See the [academic guide](references/academic-en.md).

## Blind A/B evaluation (`scripts/blind_eval.py`)

Run a complete smoke test using the bundled templates (outputs go to `/tmp/` so source files stay untouched):

```bash
# 1. Randomize A/B slots into anonymized tasks and a secret key (--seed is optional)
python3 scripts/blind_eval.py prepare \
  --input evals/benchmark.template.jsonl \
  --tasks /tmp/tasks.jsonl \
  --key /tmp/key.jsonl \
  --seed 42

# 2. Score judgments and generate a Markdown report (add --lang zh-TW for Traditional Chinese)
python3 scripts/blind_eval.py score \
  --key /tmp/key.jsonl \
  --judgments evals/judgments.template.jsonl \
  --output /tmp/report.md \
  --pilot
```

For real evaluations:

1. Replace the placeholder records with matched pairs (same brief, audience, modality, length) and licensed human references not taken from this repo.
2. Give `/tmp/tasks.jsonl` and [`templates/validator-prompt.en.md`](templates/validator-prompt.en.md) (or [`templates/validator-prompt.md`](templates/validator-prompt.md) for `zh-TW`) to independent validators who never saw the generation prompt or `key.jsonl`. For non-technical human reviewers using Excel or Google Sheets, export and re-import a UTF-8 CSV sheet instead of hand-editing JSONL:
   ```bash
   python3 scripts/blind_eval.py export-csv --tasks /tmp/tasks.jsonl --output /tmp/judgments.csv --judges alice,bob,carol
   python3 scripts/blind_eval.py import-csv --input /tmp/judgments.csv --output /tmp/judgments.jsonl
   ```
3. Pilot mode (`--pilot`) requires at least **3 unique judge IDs**, **3 judgments**, and **1 pair**; full benchmark mode requires at least **20 pairs**, **20 judgments**, and **2 unique judge IDs**.
4. If sample/judge counts are not reached yet while quality and origin gates pass, the report marks `**Status: INCOMPLETE**` (instead of telling you to rewrite a passing draft).

See [`evals/README.md`](evals/README.md) and [`references/taxonomy.md`](references/taxonomy.md) for schemas, failure family codes (`C01–C12`, `D01–D12`, `F01`), and gate definitions.

## Packaging a deterministic release

```bash
python3 scripts/package_skill.py --output-dir dist
```

This refreshes `MANIFEST.json` (using today's date unless `--date YYYY-MM-DD` is given), builds a deterministic `michelin-<version>.zip`, re-verifies every entry against `MANIFEST.json`, and writes a `.sha256` checksum file. Because packaging updates `MANIFEST.json`, run it on a clean working tree (or a copy if you only want a dry run).

## Repository layout

```text
michelin/
├── SKILL.md
├── README.md                    # Traditional Chinese guide
├── README.en.md                 # English guide
├── VALIDATION.md                # Current verification status and limits
├── CHANGELOG.md
├── MANIFEST.json                # SHA-256 manifest of all skill payload files
├── LICENSE
├── references/
│   ├── taxonomy.md              # Failure family codes (English quick table + zh-TW details)
│   ├── copy-en.md               # English copy guidelines & examples
│   ├── economist-reading.md     # Source limits and bilingual examples (zh-TW)
│   ├── academic-en.md           # Content checks and sentence editing for academic papers
│   ├── claim-calibration.md     # Observations, inferences and scope
│   ├── claim-sources.md         # Annotated source passages and evidence limits
│   ├── copy-zh-TW.md            # Taiwan Traditional Chinese guidelines
│   ├── design.md                # Anti-slop UI/frontend guidelines
│   ├── voice-and-brief.md       # Voice & design profile calibration
│   ├── validation.md            # Blind evaluation protocol
│   ├── examples.md              # Before/after copy & design examples
│   └── research-notes.md        # Community sources & trade-offs
├── scripts/
│   ├── michelin_lint.py         # Static copy & web linter
│   ├── blind_eval.py            # Blind A/B prepare & score CLI
│   ├── validate_skill.py        # Source, test, and manifest validator
│   └── package_skill.py         # Deterministic release packager
├── templates/
│   ├── validator-prompt.en.md   # English blind validator prompt
│   ├── validator-prompt.md      # Traditional Chinese blind validator prompt
│   ├── voice-profile.yaml       # Annotated brand voice template
│   └── design-brief.yaml        # Annotated design brief template
├── evals/
│   ├── evals.json               # Skill behavior evaluation cases
│   ├── benchmark.schema.json
│   ├── judgment.schema.json
│   ├── benchmark.template.jsonl
│   ├── judgments.template.jsonl
│   ├── run-manifest.template.json
│   └── README.md
└── tests/
```

## Limitations & Disclaimer

- "Human-sounding" is never one fixed style; rules must be calibrated to audience, medium, and brief.
- Blind evaluation only shows low distinguishability under the tested benchmark and validators—never proof of authorship.
- Visual craft, photography, illustration, and complex motion still require human art direction and real-device inspection.
- `michelin` is an independent MIT-licensed project with no affiliation with Michelin Group or the Michelin Guide.
