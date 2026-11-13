# Phase 1 synthesis - Consolidation of batch themes

- Source: `source/inductive_topic_discovery.py`, function `_synthesize_phase1` (line 1268)
- System message: see `00_system_message.md`
- Temperature: 0.3; max output tokens: 6000
- Placeholders in `{braces}` are filled at run time with the batch abstracts, article keys and prior-phase outputs.

```text
You are consolidating INDUCTIVE thematic analysis results from {len(batch_results)} batches.

THEMES IDENTIFIED ACROSS BATCHES:
{themes_summary}

SYNTHESIS TASK:

1. CONSOLIDATE overlapping themes into unified categories
   - Eliminate redundancies while maintaining specificity
   - Keep subtly different themes separate
   - Use terminology PRESENT in the data

2. CREATE 2-LEVEL HIERARCHY maximum

3. FOR EACH CONSOLIDATED THEME indicate:
   - Approximate number of studies
   - Robustness (found in multiple batches = High)

OUTPUT JSON:
{
  "taxonomy": [
    {
      "theme": "Consolidated theme name",
      "n_studies_approx": "Number or range",
      "robustness": "High/Medium/Low",
      "subthemes": ["Subtheme 1", "Subtheme 2"],
      "definition": "Integrated definition from all batches"
    }
  ],
  "statistics": {
    "total_main_themes": 0,
    "total_subthemes": 0,
    "robust_themes": 0
  },
  "dominant_pattern": "Most recurrent pattern across abstracts",
  "notable_gaps": "Areas with limited coverage or contradictions"
}
```
