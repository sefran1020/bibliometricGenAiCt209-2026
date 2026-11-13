# bibliometric-genai-ct-edu-2009-2026

## Generative AI and Critical Thinking in Education: A Bibliometric Review (2009-2026)

Data and research materials for a comprehensive bibliometric review examining the intersection of generative artificial intelligence (including large language models) and critical thinking development across educational levels. The retrieval string was intentionally broad and also captured precursor AI-mediated environments such as intelligent tutoring systems; final inclusion required explicit substantive relevance to generative AI or closely related LLM-mediated educational contexts. The corpus of 330 articles was drawn from Scopus, Web of Science, and ERIC (2009-2026) following PRISMA 2020 guidelines, with two-phase screening and dual-reviewer assessment (Cohen's kappa = 0.670). The repository contains raw database exports, deduplication scripts, screening results with inter-rater reliability metrics, the full bibliometric analysis (co-citation, bibliographic coupling, co-authorship, and keyword co-occurrence networks), advanced scientometric indicators (FWCI, CSS, Price Index, Beauty Coefficient), LLM-assisted inductive thematic synthesis with triangulation, and the self-compilable LaTeX source of the initially submitted manuscript (February 2026). The final peer-reviewed version is the one published in *Social Sciences & Humanities Open*.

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
│   ├── inductive/              Análisis inductivo, corrida final 061730 (modelo M3, Qwen3-235b)
│   ├── triangulation/          Registro de ejecución de triangulación (ver su README.md)
│   ├── quality/                Evaluación de calidad del corpus
│   ├── oa_corpus/              Análisis de acceso abierto
│   ├── sota_analysis/          Análisis de brechas y estado del arte
│   └── interactivo/            Visualizaciones Plotly interactivas
│
├── 05_llm_prompts/             Prompts, mensaje de sistema y parámetros de la síntesis
│   │                           temática inductiva y de la triangulación (ver su README)
│   └── source/                 Módulos fuente de los que se extrajeron los prompts
│
├── LICENSE                     MIT (código)
├── LICENSE-DATA.md             CC BY 4.0 (datos, prompts, figuras, documentación)
│
└── 04_articulo/                Versión de envío inicial del artículo (feb. 2026, elsarticle)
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

- `04_articulo/` contiene la versión del manuscrito enviada inicialmente (febrero de 2026). La versión final, revisada por pares, es la publicada en *Social Sciences & Humanities Open*.
- Las 20 figuras del artículo (`04_articulo/`) son un subconjunto de la colección completa en `03_analisis/figuras_completas/`. Esta duplicación intencional permite que el artículo compile sin dependencias externas.
- Los archivos de la corrida inductiva corresponden a la ejecución final (timestamp `061730`). Las corridas anteriores fueron excluidas por estar supersedidas.
- Los formatos propietarios VOSviewer fueron excluidos; los mismos datos están disponibles en GEXF/GraphML en `03_analisis/redes/`.

## LLM prompts and parameters

The structured prompts, system message and generation parameters of the LLM-assisted inductive thematic synthesis and of the inter-model triangulation are documented in [`05_llm_prompts/`](05_llm_prompts/README.md). The prompts used for LLM-assisted screening are in [`02_screening/protocolo/`](02_screening/protocolo/).

## License

- **Code** (`*.py`, `*.R` and other scripts): [MIT License](LICENSE).
- **Data and other materials** (datasets, derived bibliometric data, screening results, networks, reports, figures, codebooks, prompts and documentation): [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-DATA.md).
- Raw database exports contain third-party bibliographic metadata and abstracts that remain subject to the providers' terms; see [`LICENSE-DATA.md`](LICENSE-DATA.md).

## How to cite

Segura-Altamirano, S. F., Vela-Meléndez, L., Rios-Villacorta, M. A., Chiclayo-Padilla, H. J., & Castro-Cárdenas, D. M. (2026). Generative artificial intelligence and critical thinking in education: a bibliometric review with advanced scientometric indicators and multi-model thematic triangulation (2009–2026). *Social Sciences & Humanities Open*.
