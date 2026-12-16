# Methodology and limits

FinalKey currently answers one narrow question:

> When the same official objective question is presented in Malayalam and English, does a model select the officially correct option in both languages?

## Controls

- Identical instruction and deterministic decoding for both language forms.
- Exact A/B/C/D extraction; no LLM judge.
- Official final answer key for every item.
- Per-item disagreement counts in addition to aggregate accuracy.
- Raw responses retained incrementally so interrupted runs resume.
- Source paper/question IDs and curated-translation status retained.
- 95% Wilson confidence intervals for accuracy.

## Model provenance

`richardyoung/qwen2.5-3b-instruct-abliterated:latest` is the exact identifier of a **pre-existing Ollama community build of Qwen2.5 3B Instruct** on the evaluation VPS. Ollama reports architecture `qwen2`, 3.1B parameters and Q4_K_M quantisation. It was already installed for private local tagging work and was reused for this baseline; no new model hosting or download was created for FinalKey. The full namespace is retained in raw results for reproducibility.

## Current limits

- **Objective questions only.** This is not a complete Malayalam audit.
- English questions are curated translations, so differences can include translation and tokenisation effects.
- Existing runs compare languages at one point in time. They do **not** demonstrate model drift over time.
- Two models do not establish a smallest-sufficient-model verdict.
- No claim is made that KPSC performance generalises to Malayalam conversation, writing, speech, or every factual task.

## Future extensions

1. Add future final-key KPSC papers as fresh, versioned evaluation items.
2. Run additional open-weight models and size tiers on the same paired set.
3. Repeat identical runs across dated model versions or quantisations before making drift claims.
4. Add free-form Malayalam tasks only with separately published rubrics and human review; do not stretch objective accuracy into a general language claim.
5. Invite Malayalam-speaking students, teachers and evaluation maintainers to review whether the reports answer real model-selection questions.
