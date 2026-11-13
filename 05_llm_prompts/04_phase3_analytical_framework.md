# Phase 3 - Construction of the analytical framework

- Source: `source/inductive_topic_discovery.py`, function `phase3_analytical_framework` (line 1466)
- System message: see `00_system_message.md`
- Temperature: 0.3; max output tokens: 10000
- Placeholders in `{braces}` are filled at run time with the batch abstracts, article keys and prior-phase outputs.

```text
You are constructing an analytical framework from INDUCTIVE systematic review findings.

CRITICAL — VIOLATION OF THESE RULES INVALIDATES THE ENTIRE OUTPUT:
- "key_themes" in specific_objectives MUST ONLY use names from this CLOSED SET:
  [{themes_whitelist_p3}]
- Do NOT invent, rename, or paraphrase theme names. Copy them EXACTLY as listed.
- Do NOT propose objectives for topics not covered in the data.
- If coverage estimate is uncertain, use ranges (e.g., "40-60%").

CONTEXT:
- Total studies: {len(self.valid_articles)}
- Methodology: INDUCTIVE (data-driven)

EMERGENT TAXONOMY:
{taxonomy}

ANALYTICAL AXES IDENTIFIED:
{axes}

KEY RELATIONSHIPS:
{relationships}

TASK:
Propose {n_alternatives} alternative analytical frameworks for organizing this systematic review's findings.

Each framework should have:
- 1 GENERAL OBJECTIVE (integrative)
- 3-4 SPECIFIC OBJECTIVES (investigable dimensions)

CRITERIA:
- Based on ROBUST findings from analysis
- Grounded in empirical patterns (not theoretical)
- Cover major themes identified
- Allow comparative analysis

OUTPUT JSON:
{
  "frameworks": [
    {
      "approach": "Framework name",
      "justification": "Why this organization reflects the data",
      "general_objective": "Text of general objective",
      "specific_objectives": [
        {
          "text": "Specific objective text",
          "key_themes": ["Theme 1", "Theme 2"],
          "n_studies_support": "Approximate number",
          "analysis_type": "descriptive/comparative/relational"
        }
      ],
      "estimated_coverage": "% of studies covered",
      "strengths": ["Strength 1", "Strength 2"],
      "limitations": ["Limitation 1"]
    }
  ],
  "recommendation": "Which framework you recommend and why"
}
```
