# Triangulation folder — contents and scope

**These files are not the source of the triangulation metrics reported in the
manuscript.**

| File | Content |
|---|---|
| `triangulation_results_20260219_061730.json` | Automated two-model comparison attempted at the end of the Qwen3-235b-a22b run (session `20260219_061730`) against `anthropic/claude-sonnet-4-20250514` via OpenRouter |
| `triangulation_metrics.json` | Metrics file from that same attempt |
| `triangulation_report.md` | Report generated from that same attempt |

The secondary-model call in that attempt failed (OpenRouter returned
"not a valid model ID"), so these files contain no comparison metrics. They are
kept as part of the execution record. The provider account identifier that
appeared in the error message has been redacted.

## Triangulation reported in the manuscript

The manuscript (Sections 2.6 and 3.5) reports triangulation across three
models run with the same prompts (`05_llm_prompts/`):

| Model | Grounding score | Flags |
|---|---|---|
| M1 DeepSeek-reasoner | 96 % | 11 |
| M2 DeepSeek R1-0528 | 55 % | 110 |
| M3 Qwen3-235b-a22b | 53 % | 105 |

Mean subtopic Jaccard J = 0.73 (J(M1,M3) = 0.78; J(M1,M2) = 0.72;
J(M2,M3) = 0.69).

The complete M3 run (themes, cross-analysis, analytical frameworks and
per-batch grounding trace) is archived in
`03_analisis/inductive/inductive_results_20260219_061730.json`
(see its `quality_assurance` block: grounding 0.53, 105 flags).
