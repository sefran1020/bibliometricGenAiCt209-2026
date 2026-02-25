# PRISMA Corpus Selection Protocol

**Study:** Generative AI and Critical Thinking in Education: A Bibliometric Review (2009-2026)
**Final corpus:** 330 articles
**Search date:** February 2026

---

## PRISMA 2020 Flow Diagram

![PRISMA 2020 flow diagram](protocoloScreeningEn2.png)

*Rendered version. Spanish version also available: [protocoloScreening2.png](protocoloScreening2.png)*

```mermaid
flowchart TD
    %% =====================================================================
    %% IDENTIFICATION
    %% =====================================================================
    subgraph ID["<b>IDENTIFICATION</b>"]
        direction TB
        DB1["Scopus<br/><b>n = 2,556</b>"]
        DB2["Web of Science<br/><b>n = 936</b>"]
        DB3["ERIC<br/><b>n = 741</b>"]
        TOTAL["Records identified<br/>from databases<br/><b>N = 4,233</b>"]
        DB1 --> TOTAL
        DB2 --> TOTAL
        DB3 --> TOTAL
    end

    %% =====================================================================
    %% DEDUPLICATION
    %% =====================================================================
    TOTAL --> DEDUP

    subgraph DEDUP_BOX["<b>DEDUPLICATION AND FILTERING</b>"]
        direction TB
        DEDUP["Two-phase deduplication<br/>Phase 1: Exact DOI matching<br/>Phase 2: Fuzzy title matching<br/>rapidfuzz threshold = 90"]
    end

    DEDUP --> REM_DUP
    DEDUP --> FILTER

    REM_DUP["Duplicate records removed<br/><b>n = 1,077</b><br/><i>594 Scopus+WoS</i><br/><i>156 ERIC+Scopus+WoS</i><br/><i>76 ERIC+Scopus</i><br/><i>18 ERIC+WoS</i><br/><i>233 intra-database</i>"]:::excluded

    FILTER["Unique records<br/><b>n = 3,156</b>"]

    FILTER --> DOCTYPE

    DOCTYPE["Document type filter<br/><i>Removed: non-refereed<br/>conference proceedings,<br/>retracted articles,<br/>letters to the editor</i>"]

    DOCTYPE --> REM_DOC
    DOCTYPE --> SCREENED

    REM_DOC["Ineligible records<br/>by document type<br/><b>n = 79</b>"]:::excluded

    %% =====================================================================
    %% PHASE 1 SCREENING
    %% =====================================================================
    subgraph PH1["<b>PHASE 1 — TOPICAL RELEVANCE SCREENING</b>"]
        direction TB
        SCREENED["Records screened<br/><b>n = 3,077</b>"]
        PH1_CRIT["Phase 1 exclusion criteria:<br/>1. Prior systematic/bibliometric reviews<br/>2. Does not simultaneously address all 3 axes:<br/>&nbsp;&nbsp;&nbsp;AI + critical thinking + educational population"]
        SCREENED --> PH1_CRIT
    end

    PH1_CRIT --> REM_PH1
    PH1_CRIT --> ADVANCED

    REM_PH1["Excluded in Phase 1<br/><b>n = 1,241</b><br/><i>Prior reviews and<br/>out-of-scope records</i>"]:::excluded

    %% =====================================================================
    %% PHASE 2 SCREENING
    %% =====================================================================
    subgraph PH2["<b>PHASE 2 — DUAL-REVIEWER TITLE AND ABSTRACT ASSESSMENT</b>"]
        direction TB
        ADVANCED["Candidates assessed<br/><b>n = 1,836</b>"]
        PH2_PROC["Two independent reviewers<br/>assess topical relevance<br/><br/>Composite score: score_final<br/>Consensus index: confidence"]
        ADVANCED --> PH2_PROC
        PH2_PROC --> PH2_DEC

        PH2_DEC["Decision thresholds:<br/>Included: score >= 0.86, confidence >= 86<br/>Observation: score <= 0.84, confidence 82-84<br/>Excluded: does not meet thresholds"]
    end

    PH2_DEC --> REM_PH2
    PH2_DEC --> FINAL

    REM_PH2["Excluded in Phase 2<br/><b>n = 1,506</b><br/><i>Did not reach<br/>inclusion thresholds</i>"]:::excluded

    %% =====================================================================
    %% INCLUDED
    %% =====================================================================
    subgraph INC["<b>INCLUDED</b>"]
        direction TB
        FINAL["Final corpus<br/><b>N = 330 articles</b>"]
        INC_DIR["Direct inclusion<br/>score >= 0.86<br/><b>n = 194</b>"]
        INC_OBS["Observation<br/>score 0.83-0.84<br/><b>n = 136</b>"]
        FINAL --> INC_DIR
        FINAL --> INC_OBS
    end

    %% =====================================================================
    %% RELIABILITY METRICS BOX
    %% =====================================================================
    PH2_DEC -.->|"Inter-rater<br/>reliability"| REL

    REL["<b>Reliability metrics</b><br/>Cohen kappa = 0.670<br/>Fleiss kappa = 0.666<br/>Agreement = 87.4%<br/><i>Substantial agreement</i>"]:::metrics

    %% =====================================================================
    %% STYLES
    %% =====================================================================
    classDef excluded fill:#ffcccc,stroke:#cc0000,color:#660000
    classDef metrics fill:#e6f3ff,stroke:#0066cc,color:#003366

    style ID fill:#f0f7e6,stroke:#4a7c0f
    style DEDUP_BOX fill:#fff8e6,stroke:#cc9900
    style PH1 fill:#fff0e6,stroke:#cc6600
    style PH2 fill:#ffe6f0,stroke:#cc0066
    style INC fill:#e6ffe6,stroke:#009900
```

---

## Numerical Detail by Stage

### 1. Identification

| Database | Records | Fields searched | Format |
|---|---|---|---|
| Scopus | 2,556 | TITLE-ABS-KEY | RIS |
| Web of Science | 936 | Topic (TS) | RIS |
| ERIC | 741 | All fields | NBIB (4 files) |
| **Total raw** | **4,233** | | |

**Common search query:**
```
("artificial intelligence" OR "generative AI" OR "intelligent tutoring systems")
AND ("critical thinking" OR "higher order thinking" OR "thinking skills"
     OR "analytical thinking" OR "reflective thinking" OR "metacognition")
AND ("students" OR "learners")
```

**Time span:** No temporal restriction (results span 2009-2026)

### 2. Deduplication (merge_sources.py)

| Phase | Method | Outcome |
|---|---|---|
| Phase 1 | Exact DOI matching | Groups by identical DOI |
| Phase 2 | Fuzzy title matching (rapidfuzz >= 90) with year-blocking and author/journal confirmation | Groups by title similarity |
| Enrichment | Most complete record kept as primary; missing fields filled from secondary sources | Consolidated metadata |

**Cross-database overlap distribution:**

| Source | Unique records |
|---|---|
| Scopus only | 1,669 |
| WoS only | 165 |
| ERIC only | 478 |
| Scopus + WoS | 594 |
| ERIC + Scopus + WoS | 156 |
| ERIC + Scopus | 76 |
| ERIC + WoS | 18 |
| **Total unique** | **3,156** |

**Duplicates removed:** 4,233 - 3,156 = **1,077 records**

### 3. Document Type Filter

79 ineligible records removed (non-refereed conference proceedings, retracted articles, letters to the editor).

**Records advancing to screening:** 3,156 - 79 = **3,077**

### 4. Phase 1 — Topical Relevance Screening

**Exclusion criteria:**
1. Prior systematic or bibliometric reviews
2. Records that do not simultaneously address all three search axes:
   - Artificial intelligence (any form)
   - Critical thinking (or higher-order cognitive skills)
   - Educational population (students/learners)

| Decision | n | % |
|---|---|---|
| PASS | 1,836 | 59.7% |
| EXCLUDE | 1,241 | 40.3% |

### 5. Phase 2 — Dual-Reviewer Title and Abstract Assessment

Two independent reviewers assessed all 1,836 candidates. Each record received:
- **score_final**: composite score integrating both reviewers' assessments
- **confidence**: consensus confidence index

**Decision thresholds:**

| Classification | Criterion | n |
|---|---|---|
| Included | score_final >= 0.8600, confidence >= 86 | 194 |
| Observation | score_final <= 0.8400, confidence 82-84 | 136 |
| Excluded | Does not meet inclusion thresholds | 1,506 |

**Final corpus: 194 + 136 = 330 articles**

### 6. Inter-Rater Reliability Metrics

| Metric | Value | Interpretation |
|---|---|---|
| Cohen's kappa | 0.670 | Substantial agreement |
| Fleiss' kappa | 0.666 | Substantial agreement |
| Percent agreement | 87.4% | High |
| Category kappa (inclusion) | 0.686 | Substantial |
| Category kappa (exclusion) | 0.680 | Substantial |
| Category kappa (uncertain) | 0.065 | Slight (expected for borderline cases) |

**Disagreements:** 232 records with inter-reviewer disagreement, resolved through consensus and arbitration.

---

## Inclusion and Exclusion Criteria

### Inclusion Criteria

| Criterion | Description |
|---|---|
| Population | Students and learners at any educational level (K-12, undergraduate, graduate) |
| Intervention | Any form of AI in educational contexts: ITS, ML, GenAI (ChatGPT, GPT-4, etc.) |
| Outcome | Development, improvement, or strengthening of critical thinking and higher-order cognitive skills |
| Time span | No temporal restriction (results: 2009-2026) |
| Language | No language restriction |
| Document type | Original research articles |

### Exclusion Criteria

| Criterion | Description |
|---|---|
| E1 | Prior systematic reviews, bibliometric reviews, or meta-analyses |
| E2 | Articles not simultaneously addressing AI + critical thinking + educational population |
| E3 | Non-refereed conference proceedings, letters to the editor, retracted articles |
| E4 | Articles with no available abstract |

---

## Supporting Files

| File | Repository location | Description |
|---|---|---|
| Raw exports | `01_recoleccion_datos/exportaciones_crudas/` | 6 original RIS/NBIB files |
| merge_sources.py | `01_recoleccion_datos/procesamiento/` | Deduplication script |
| consolidado_merged.csv | `01_recoleccion_datos/consolidado/` | 3,156 unique records (post-merge) |
| phase1_results.csv | `02_screening/resultados/` | 3,077 records with Phase 1 decision |
| phase2_results.csv | `02_screening/resultados/` | 1,836 records with dual-reviewer assessment |
| consolidado.csv | `02_screening/resultados/` | 330 final corpus articles |
| incluidosLLM.csv | `02_screening/resultados/` | 330 included articles (LLM format) |
| disagreement_report.csv | `02_screening/resultados/` | 232 detailed disagreements |
| reliability_metrics.csv | `02_screening/resultados/` | Inter-rater reliability metrics |
| propuestaRevision.txt | `02_screening/protocolo/` | Review protocol (PICO) |
| equipo_virtual.txt | `02_screening/protocolo/` | Reviewer team configuration |
| few_shot_examples.txt | `02_screening/protocolo/` | Training examples for reviewers |
