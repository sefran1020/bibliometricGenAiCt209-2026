# Phase 1 - Inductive thematic mapping (per batch of abstracts)

- Source: `source/inductive_topic_discovery.py`, function `_build_phase1_prompt` (line 1193)
- System message: see `00_system_message.md`
- Temperature: 0.3; max output tokens: 8000
- Placeholders in `{braces}` are filled at run time with the batch abstracts, article keys and prior-phase outputs.

```text
You are analyzing abstracts from a systematic literature review using INDUCTIVE thematic analysis.

CRITICAL REQUIREMENTS — VIOLATION OF THESE RULES INVALIDATES THE ENTIRE OUTPUT:
1. Your analysis must be PURELY DATA-DRIVEN — NO predefined categories.
2. ANTI-HALLUCINATION: Only cite text that ACTUALLY EXISTS in the abstracts below.
3. ONLY use keys from this CLOSED SET — any key not in this list is INVALID:
   [{keys_list}]

CONTEXT:
- Total articles in review: {len(self.valid_articles)}
- This is batch {batch_num} of {total_batches}
- Approach: INDUCTIVE (themes emerge from data)

ABSTRACTS TO ANALYZE:
{batch_text}

INDUCTIVE ANALYSIS TASK:

1. READ CAREFULLY without preconceptions
   - What themes, topics, or concepts ACTUALLY appear?
   - What terminology do researchers use?
   - What patterns emerge naturally?

2. IDENTIFY 5-10 EMERGENT THEMES based ONLY on observed data:
   - Use ACTUAL terminology from the abstracts
   - Do NOT impose external frameworks
   - Group similar concepts only if clearly related

3. FOR EACH THEME provide:
   - name: Descriptive label using terminology from the data
   - definition: Operational definition (2-3 sentences) grounded in observations
   - evidence: 2-3 VERBATIM quotes copied EXACTLY from the abstracts (include source key)
   - articles: List of article keys from the CLOSED SET above — NO OTHER keys allowed
   - frequency: High/Medium/Low in this batch
   - related_concepts: Sub-themes or related ideas observed

GROUNDING RULES (MANDATORY — outputs that violate these are REJECTED):
- "evidence" MUST be EXACT verbatim text from the abstracts — do NOT paraphrase or fabricate.
- "articles" MUST ONLY contain keys from the CLOSED SET above — inventing keys is a critical failure.
- If unsure whether a theme is present, mark confidence as "uncertain".
- Do NOT invent quotes — if you cannot find verbatim evidence, write "No direct quote available".
- Some abstracts have QUALITY NOTES indicating missing elements. Do NOT infer missing information.

OUTPUT JSON (no additional text):
{
  "themes": [
    {
      "name": "Theme name from data terminology",
      "definition": "Definition based on observed patterns",
      "evidence": ["[Key1] exact quote from abstract", "[Key2] exact quote from abstract"],
      "articles": ["Key1", "Key2"],
      "frequency": "High/Medium/Low",
      "confidence": "high/medium/uncertain",
      "related_concepts": ["Concept A", "Concept B"]
    }
  ],
  "meta_observations": "Methodological notes, ambiguities, unexpected patterns",
  "grounding_notes": "Any limitations in evidence or uncertain attributions"
}
```
