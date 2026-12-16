# Custom and future paper runs

FinalKey supports additional **objective papers with official final answer keys**. Each paper is a separate versioned evaluation dataset; the original 223-item baseline remains unchanged.

## Workflow

1. **Verify the key.** Use final official answers only. Provisional, deleted or disputed keys require separate versions.
2. **Preserve provenance.** Keep source paper/question IDs, source URL, key version, module, source language and translation provenance.
3. **Create a new paired dataset.** Copy the structure of `data/kpsc-paired-sample.json`: identical IDs in `ml` and `en`, full question/options text, `key` and `module`.
4. **Check exclusions.** Remove figures, missing/non-four-option items, incomparable time-sensitive items and third-party-copyright material.
5. **Validate.** Run `python3 finalkey.py validate NEW_DATA.json`.
6. **Evaluate both languages.** Use a separate response JSONL for each paper/model. Record exact model ID, endpoint type, quantisation, hardware and date.
7. **Report separately.** Generate accuracy, confidence intervals, missing-response counts and paired disagreement categories for that paper.

```bash
python3 finalkey.py evaluate NEW_DATA.json \
  --model 'exact-model-id' \
  --base-url http://127.0.0.1:11434 \
  --output results/NEW_PAPER-MODEL.jsonl

python3 finalkey.py report NEW_DATA.json \
  --responses results/NEW_PAPER-MODEL.jsonl \
  --output-prefix results/NEW_PAPER-report
```

## Comparability rules

- Do not mix new questions into the original baseline report.
- Do not call different accuracy on a different paper “model drift.” Drift requires the same items, model and settings across dated versions.
- Keep fresh papers private where possible to reduce training contamination.
- KPSC attribution is mandatory; curated English translations are not official KPSC English papers.
- Papers without official keys, or with only one language, need additional verification/translation before evaluation.
- Free-form answers require a separate human-reviewed rubric and are not supported by this objective scorer.
