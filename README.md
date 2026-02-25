# bibliometric-genai-ct-edu-2009-2026

## Generative AI and Critical Thinking in Education: A Bibliometric Review (2009-2026)

Data and research materials for a comprehensive bibliometric review examining the intersection of artificial intelligence (including generative AI, intelligent tutoring systems, and large language models) and critical thinking development across educational levels. The corpus of 330 articles was drawn from Scopus, Web of Science, and ERIC (2009-2026) following PRISMA 2020 guidelines, with two-phase screening and dual-reviewer assessment (Cohen's kappa = 0.670). The repository contains raw database exports, deduplication scripts, screening results with inter-rater reliability metrics, the full bibliometric analysis (co-citation, bibliographic coupling, co-authorship, and keyword co-occurrence networks), advanced scientometric indicators (FWCI, CSS, Price Index, Beauty Coefficient), LLM-assisted inductive thematic synthesis with triangulation, and a self-compilable LaTeX manuscript with all referenced figures.

## Estructura del repositorio

```
repositorio/
├── 01_recoleccion_datos/       Exportaciones crudas de bases de datos y dataset consolidado
│   ├── PRISMA_protocol.md       Protocolo PRISMA 2020 con diagrama de flujo Mermaid
│   ├── protocoloScreening*.png  Diagramas de flujo PRISMA (español e inglés)
│   ├── exportaciones_crudas/    Archivos RIS (Scopus, WoS) y NBIB (ERIC)
│   ├── procesamiento/           Script de merge y estrategia de búsqueda
│   └── consolidado/             Dataset principal (330 registros) y resultados preliminares
│
├── 02_screening/               Proceso de cribado con LLM
│   ├── protocolo/              Propuesta de revisión, equipo virtual, ejemplos few-shot
│   └── resultados/             Resultados de fases 1 y 2, consolidado, métricas de fiabilidad
│
├── 03_analisis/                Análisis bibliométrico completo
│   ├── scripts/                Scripts R (bibliometrix, evolución temática)
│   ├── datos_bibliometricos/   CSVs y XLSX de clusters temáticos, cadenas de análisis
│   ├── reportes/               Informes descriptivos, EDA, análisis estratificado
│   ├── redes/                  Redes en formato GEXF, GraphML y HTML interactivo (42 archivos)
│   ├── figuras_completas/      Colección completa de figuras (147 archivos)
│   ├── spectroscopy/           Análisis de espectroscopía de referencias
│   ├── educational_ct/         Análisis de pensamiento crítico por nivel educativo
│   ├── impact_evolution/       Evolución del impacto y métricas avanzadas
│   ├── inductive/              Análisis inductivo (corrida final 061730)
│   ├── triangulation/          Triangulación metodológica
│   ├── quality/                Evaluación de calidad del corpus
│   ├── oa_corpus/              Análisis de acceso abierto
│   ├── sota_analysis/          Análisis de brechas y estado del arte
│   └── interactivo/            Visualizaciones Plotly interactivas
│
└── 04_articulo/                Artículo auto-compilable (formato elsarticle)
    ├── documento_principal_elsarticleSA.tex  Documento LaTeX monolítico
    ├── *.bib                   Bibliografías BibTeX por sección (5 archivos)
    ├── figures/                Figuras principales del manuscrito (10 PNGs)
    ├── mejoraFiguras/          Figuras de redes bibliométricas mejoradas (9 PNGs)
    ├── spectroscopy/           Figuras de espectroscopía (2 PNGs)
    ├── educational_ct/         Figuras de análisis educativo (4 PNGs)
    ├── sustentoAnalisis/       Figuras de sustento metodológico (3 PNGs)
    └── sota_analysis/figures/  Figura de brechas prioritarias (1 PNG)
```

## Requisitos de software

### Para compilar el artículo
- **LaTeX**: distribución TeX Live o MiKTeX con los paquetes:
  - `babel` (spanish), `mathpazo`, `graphicx`, `booktabs`, `tabularx`, `natbib`, `hyperref`, `geometry`, `setspace`, `float`, `microtype`, `amsmath`

### Para reproducir análisis
- **R** (≥ 4.1) con el paquete `bibliometrix`
- **Python** (≥ 3.9) para scripts de merge y screening

## Cómo compilar el artículo

```bash
cd 04_articulo/
pdflatex documento_principal_elsarticleSA.tex
bibtex documento_principal_elsarticleSA
pdflatex documento_principal_elsarticleSA.tex
pdflatex documento_principal_elsarticleSA.tex
```

Se requieren múltiples pasadas de `pdflatex` para resolver referencias cruzadas y la bibliografía.

## Corpus selection (PRISMA 2020)

The full PRISMA protocol with a Mermaid flow diagram is available at [`01_recoleccion_datos/PRISMA_protocol.md`](01_recoleccion_datos/PRISMA_protocol.md). Summary:

```
Scopus (2,556) + WoS (936) + ERIC (741) = 4,233 raw records
  → Deduplication (exact DOI + fuzzy title)         −1,077 duplicates
  → Document type filter                            −79 ineligible
  ─────────────────────────────────────────────────────────
  3,077 unique records screened
  → Phase 1: topical relevance                      −1,241 excluded
  1,836 candidates
  → Phase 2: dual-reviewer title/abstract assessment −1,506 excluded
  ─────────────────────────────────────────────────────────
  330 articles included (194 direct + 136 observation)
```

Inter-rater reliability: Cohen's κ = 0.670, Fleiss' κ = 0.666, agreement = 87.4%.

## Bases de datos consultadas

| Base de datos | Formato | Archivo |
|---------------|---------|---------|
| Scopus        | RIS     | `ccSCOPUS.ris` |
| Web of Science| RIS     | `ccWOS.ris` |
| ERIC          | NBIB    | `ccERIC_01.nbib` – `ccERIC_04.nbib` |

## Notas

- Las 20 figuras del artículo (`04_articulo/`) son un subconjunto de la colección completa en `03_analisis/figuras_completas/`. Esta duplicación intencional permite que el artículo compile sin dependencias externas.
- Los archivos de la corrida inductiva corresponden a la ejecución final (timestamp `061730`). Las corridas anteriores fueron excluidas por estar supersedidas.
- Los formatos propietarios VOSviewer fueron excluidos; los mismos datos están disponibles en GEXF/GraphML en `03_analisis/redes/`.
