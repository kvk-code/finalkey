# FinalKey

**A small, open evaluation kit for Malayalam–English objective questions with official answer keys.**

FinalKey tests a narrow but reproducible claim: when the same question is presented in Malayalam and English, does an AI model select the officially correct answer in both languages?

This is a **working prototype**, not a comprehensive Malayalam benchmark. Objective questions are the starting format because official keys permit exact scoring without using another AI as judge.

## What is included

- **223 paired Malayalam/English KPSC questions** with official final answers and source paper/question IDs.
- A resumable evaluator for local Ollama models and OpenAI-compatible endpoints.
- Exact A/B/C/D scoring, Wilson confidence intervals, and per-item language-disagreement analysis.
- Raw responses for two completed baselines.
- Eight concrete examples where the local model answered English correctly and Malayalam incorrectly.
- Methodology, provenance, copyright attribution, and explicit limits.

## Current results

- **Local Qwen2.5 3B:** Malayalam **76/223 = 34.1%**; English **116/223 = 52.0%**. It produced **110 strict paired disagreements**: 59 Malayalam-wrong/English-right, 19 reverse, and 32 both-wrong/different.
- **Qwen 3.8 Max:** Malayalam **193/223 = 86.5%**; English **197/223 = 88.3%**. It produced **30 paired disagreements**.

See the [full baseline report](results/baseline.md), [concrete bilingual failures](results/baseline-examples.md), and [methodology](METHODOLOGY.md).

These are translation-paired, single-run results. They do **not** prove temporal drift, general Malayalam competence, or a smallest-sufficient-model verdict.

## Quick start

Requires Python 3.10+; no third-party packages.

```bash
# Validate all 223 questions have two language forms and an official key
python3 finalkey.py validate data/kpsc-paired-sample.json

# Reproduce both baseline reports from retained responses
python3 finalkey.py report data/kpsc-paired-sample.json \
  --responses results/qwen2.5-3b-responses.jsonl results/qwen3.8-max-responses.jsonl \
  --output-prefix results/baseline

# Evaluate a local Ollama model; interrupted runs resume from the JSONL log
python3 finalkey.py evaluate data/kpsc-paired-sample.json \
  --model 'your-model:tag' \
  --base-url http://127.0.0.1:11434 \
  --output results/your-model-responses.jsonl

# Use --limit 2 for a quick smoke test
```

For an OpenAI-compatible endpoint, pass its `/v1` base URL and set `OPENAI_API_KEY` (or another variable named with `--api-key-env`).

## Adding future Kerala PSC papers

Use the schema in `data/kpsc-paired-sample.json`: identical IDs in `ml` and `en`, official `key`, `module`, and full question/options text. Add only accurately verified final-key items, preserve paper/question provenance, and keep fresh holdouts unpublished where possible. See [CUSTOM_RUNS.md](CUSTOM_RUNS.md) for the complete custom-paper workflow and comparability rules.

Broader Malayalam tasks—free-form answers, explanations, stories, dialogue, and speech—need separately published rubrics and human review. They are deliberately outside this starter kit.

## Public purpose

The intended users are Malayalam-speaking students and teachers, Indic AI developers, and small organisations deciding whether a local model is dependable. The kit provides evidence they can inspect and rerun rather than relying on vendor claims or English-only accuracy.

## Maintainer

FinalKey is maintained by **Kiran V K** ([@kvk-code](https://github.com/kvk-code)), Assistant Professor of Computer Science & Engineering at NSS College of Engineering, Palakkad, Kerala.

- [IEEE Computer Society, Computing's Top 30 Early Career Professionals (2024)](https://www.computer.org/publications/tech-news/insider-membership-news/top-30-kiran)
- [Featured in OpenAI Academy, "Professors Teaching with OpenAI" (2025)](https://academy.openai.com/public/videos/kiran-v-k-cst-308-comprehensive-coursework-for-iii-year-computer-science-and-engineering-students-2025-08-20): CST 308 coursework built around a custom GPT, the [KTU Compre Exam Quizzer](https://chatgpt.com/g/g-uSfcaQgJR-ktu-compre-exam-quizzer-for-cse-v2), used by over 1,000 students
- [Merged upstream contributions to openclaw/openclaw](https://github.com/openclaw/openclaw/pulls?q=is%3Apr+author%3Akiranvk-2011+is%3Amerged) (as @kiranvk-2011): agent sessions, model fallback and rate-limit handling
- [LinkedIn](https://in.linkedin.com/in/kiranvk-kvk)

## Provenance and licence

Questions originate from **Kerala Public Service Commission** papers and retain source identifiers. English versions are curated translations from **keralapyq.com**, not official KPSC English papers. Read [DATA_PROVENANCE.md](DATA_PROVENANCE.md) for the KPSC reproduction notice and attribution requirements.

Code is MIT licensed. KPSC source questions are not relicensed under MIT.
