# LLM prompts and parameters — inductive thematic synthesis and triangulation

This folder documents the structured prompts, system message and generation
parameters used in the LLM-assisted inductive thematic synthesis (manuscript,
Section 2.6) and in the inter-model triangulation, which applies the same
prompts to independent models.

The prompt texts were extracted verbatim and programmatically (Python `ast`)
from the pipeline source code; nothing was retyped. The two source modules are
included in `source/` for full traceability.

| File | Pipeline step | Max output tokens |
|---|---|---|
| `00_system_message.md` | System message used in every call | — |
| `01_phase1_inductive_batch_mapping.md` | Phase 1: inductive thematic mapping per batch of abstracts, with closed set of article keys and verbatim-evidence (grounding) rules | 8000 |
| `02_phase1_synthesis_consolidation.md` | Phase 1 synthesis: consolidation of themes across batches | 6000 |
| `03_phase2_cross_analysis.md` | Phase 2: cross-analysis of relationships between themes | 8000 |
| `04_phase3_analytical_framework.md` | Phase 3: construction of analytical frameworks | 10000 |

Placeholders in `{braces}` are filled at run time with the batch abstracts,
the article keys of the batch and the outputs of earlier phases.

## Generation parameters

| Parameter | Value | Source |
|---|---|---|
| Temperature | 0.3 | `TEMPERATURA` in `source/inductive_topic_discovery.py` |
| Effective context budget per batch | 40 000 tokens | `TOKENS_CONTEXTO_EFECTIVO` |
| Batch size | 30 abstracts (11 batches, 330 articles) | run configuration and trace log in `03_analisis/inductive/inductive_results_20260219_061730.json` |
| Minimum abstract length | 50 characters | run configuration |
| Provider / model of the stored run | OpenRouter, `qwen/qwen3-235b-a22b` (extraction and reasoning) | run configuration |
| Hallucination control | Each quoted evidence string is checked against the source abstracts (verbatim / paraphrase / not found) and each cited key against the batch's closed key set; grounding score = 0.7 × quote grounding + 0.3 × article grounding | `_verify_theme_evidence` method in `source/inductive_topic_discovery.py`; per-batch scores in the run trace log |
| Manual verification threshold | Claims below 70 % grounding flagged for manual verification against source abstracts | manuscript, Section 2.6 |

Triangulation (`source/llm_triangulation.py`) runs the same phases with
independent models (Model A / Model B) and compares the resulting taxonomies
pairwise. The three models reported in the manuscript (Section 3.5) are
DeepSeek-reasoner (M1), DeepSeek R1-0528 (M2) and Qwen3-235b-a22b (M3); all
three were run with the prompts in this folder. The stored run in
`03_analisis/inductive/` is the Qwen3-235b-a22b (M3) run — grounding 53 %,
105 flags, as reported in the manuscript. See `03_analisis/triangulation/README.md`.

## Provenance

| Source module | MD5 | Last modified |
|---|---|---|
| `source/inductive_topic_discovery.py` | `3c9acb5a25394343086621ecaa85588f` | 2026-02-18 22:43 |
| `source/llm_triangulation.py` | `e5e065e56f03560181e9f1cd7a175498` | 2026-02-19 05:51 |

Both versions predate the stored final run (session `20260219_061730`,
started 2026-02-19 06:17). Exact regeneration of LLM outputs may vary with
model versions and provider-side changes, as noted in the manuscript.

The prompts used for LLM-assisted screening are in
`02_screening/protocolo/` (`propuestaRevision.txt`, `equipo_virtual.txt`,
`few_shot_examples.txt`).

License: prompts and documentation CC BY 4.0 (`../LICENSE-DATA.md`); source
code MIT (`../LICENSE`).
