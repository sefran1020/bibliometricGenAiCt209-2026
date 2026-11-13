# Phase 2 - Cross-analysis of relationships between themes

- Source: `source/inductive_topic_discovery.py`, function `phase2_cross_analysis` (line 1343)
- System message: see `00_system_message.md`
- Temperature: 0.3; max output tokens: 8000
- Placeholders in `{braces}` are filled at run time with the batch abstracts, article keys and prior-phase outputs.

```text
You are analyzing relationships between themes from an INDUCTIVE systematic review.

CRITICAL — VIOLATION OF THESE RULES INVALIDATES THE ENTIRE OUTPUT:
- ONLY use theme names from this CLOSED SET — any theme not in this list is INVALID:
  Main themes: [{themes_whitelist}]
  Subthemes: [{subthemes_list}]
- Do NOT invent, rename, or paraphrase theme names. Copy them EXACTLY.
- Only propose relationships EXPLICITLY supported by the taxonomy data below.
- If uncertain about a relationship, mark robustness as "Low".

CONTEXT:
- Total studies: {len(self.valid_articles)}
- Approach: INDUCTIVE (themes emerged from data)

TAXONOMY FROM PHASE 1:
{taxonomy}

CROSS-THEMATIC ANALYSIS TASK:

1. IDENTIFY RELATIONSHIPS between themes:
   - Which themes appear together?
   - Are there causal or associative patterns?
   - What contradictions exist?

2. DISCOVER RECURRING CONFIGURATIONS:
   - Common combinations of themes
   - Patterns across multiple studies

3. IDENTIFY ANALYTICAL AXES for research objectives:
   - What natural groupings emerge?
   - What questions remain unanswered?

OUTPUT JSON:
{
  "key_relationships": [
    {
      "theme_a": "Theme A",
      "theme_b": "Theme B",
      "relationship_type": "association/causation/contradiction/complementary",
      "description": "Description of the relationship",
      "n_studies_support": "Approximate number",
      "robustness": "High/Medium/Low"
    }
  ],
  "recurring_configurations": [
    {
      "description": "Configuration description",
      "components": ["Theme X", "Theme Y"],
      "frequency": "High/Medium/Low"
    }
  ],
  "analytical_axes": [
    {
      "axis": "Name of analytical axis",
      "justification": "Why this axis is important",
      "coverage": "Approximate % of studies",
      "research_potential": "How it could inform research objectives"
    }
  ],
  "gaps_and_contradictions": "Notable gaps or contradictions in the literature"
}
```
