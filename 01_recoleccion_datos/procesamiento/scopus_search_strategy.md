# Estrategia de Busqueda en Scopus: Literatura de Soporte para Introduccion, Metodologia y Discusion

**Proyecto:** Generative AI and Critical Thinking in Education — Bibliometric Review
**Corpus base:** 330 articulos (2009–2026), Scopus + WoS + ERIC
**Fecha de elaboracion:** 2026-02-22

---

## 0. Preambulo

### 0.1 Proposito

Este documento contiene cadenas de busqueda ejecutables en Scopus disenadas para localizar literatura de soporte que permita redactar las secciones de **Introduccion**, **Metodologia** y **Discusion** del articulo. Cada cadena esta vinculada a un hallazgo cuantitativo especifico de la seccion de Resultados, garantizando trazabilidad completa entre la evidencia encontrada y la literatura que la contextualiza.

### 0.2 Convenciones Scopus utilizadas

| Operador / Campo | Descripcion |
|---|---|
| `TITLE-ABS-KEY(...)` | Busca en titulo, resumen y palabras clave |
| `TITLE(...)` | Solo titulo (mayor precision, menor recall) |
| `AND`, `OR`, `AND NOT` | Operadores booleanos |
| `W/n` | Proximidad: terminos dentro de *n* palabras |
| `PRE/n` | Proximidad ordenada: primer termino precede al segundo por *n* palabras |
| `{frase exacta}` | Busqueda de frase exacta (llaves) |
| `*` | Truncamiento (ej. `teach*` = teacher, teaching, teachers) |
| `PUBYEAR > 2022` | Filtro temporal |
| `DOCTYPE(ar OR re)` | Tipo de documento: articulo o revision |
| `SUBJAREA(SOCI OR COMP)` | Area tematica: Ciencias Sociales o Computacion |
| `LIMIT-TO(LANGUAGE, "English")` | Restriccion de idioma |

### 0.3 Justificacion de filtros temporales

| Filtro | Justificacion |
|---|---|
| Sin filtro temporal | Fundamentacion teorica atemporal (marcos de CT, metodologia bibliometrica clasica) |
| `PUBYEAR > 2018` | IA en educacion pre-GenAI; cubre el periodo de crecimiento inicial del corpus |
| `PUBYEAR > 2021` | Era post-ChatGPT; el corpus muestra inflexion en 2023 con crecimiento del 800% |
| `PUBYEAR > 2023` | Literatura muy reciente sobre GenAI; alineada con el 86.4% del corpus concentrado en 2024-2026 |

### 0.4 Lectura de cada entrada

- **ID**: Codigo `seccion.subtema-letra` (ej. `1.2-A`)
- **Cadena Scopus**: Sintaxis lista para copiar/pegar en Scopus Advanced Search
- **Filtro temporal**: Clausula `PUBYEAR` aplicable
- **Volumen esperado**: Bajo (<50), Medio (50–500), Alto (>500)
- **Hallazgo que soporta**: Resultado especifico del articulo con metrica/valor
- **Cadena refinada**: Version con limitadores adicionales cuando el volumen base es Alto

---

## 1. INTRODUCCION (~12 cadenas)

### 1.1 Transformacion digital e IA en educacion (contexto macro)

#### 1.1-A — IA en educacion: panorama general

- **Cadena Scopus:**
```
TITLE-ABS-KEY("artificial intelligence" AND education AND (review OR overview OR "state of the art"))
AND PUBYEAR > 2021
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2021`
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** El corpus de 330 articulos muestra un CAGR de 21.9% con tiempo de duplicacion de 3.2 anos, indicando un campo en expansion acelerada que requiere contextualizacion en el ecosistema mas amplio de IA educativa.
- **Cadena refinada:**
```
TITLE-ABS-KEY("artificial intelligence" AND education AND (review OR overview OR "state of the art"))
AND PUBYEAR > 2021
AND DOCTYPE(ar OR re)
AND SUBJAREA(SOCI)
AND LIMIT-TO(LANGUAGE, "English")
```

#### 1.1-B — Transformacion digital en educacion superior

- **Cadena Scopus:**
```
TITLE-ABS-KEY("digital transformation" AND "higher education" AND (technology OR innovation))
AND PUBYEAR > 2019
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2019`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El 63.7% de los articulos con poblacion especificada se concentra en educacion superior (116/182); la transformacion digital en HE es el contexto dominante del corpus.

---

### 1.2 IA generativa en educacion (ChatGPT, LLMs)

#### 1.2-A — GenAI y ChatGPT como catalizador educativo

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("generative artificial intelligence" OR "generative AI" OR "ChatGPT" OR "large language model*")
AND education)
AND PUBYEAR > 2022
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2022`
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** Crecimiento del 800% entre 2022 y 2023; ChatGPT aparece en 77 articulos (23.3%); el termino "generative AI" supera a "ChatGPT" en frecuencia relativa a partir de 2026, indicando maduracion terminologica.
- **Cadena refinada:**
```
TITLE-ABS-KEY(("generative artificial intelligence" OR "generative AI" OR "ChatGPT" OR "large language model*")
AND education AND (impact OR effect* OR implication* OR transform*))
AND PUBYEAR > 2022
AND DOCTYPE(ar OR re)
AND SUBJAREA(SOCI OR COMP)
```

#### 1.2-B — Evolucion terminologica de GenAI a LLMs

- **Cadena Scopus:**
```
TITLE(("large language model*" OR "LLM" OR "GPT-4" OR "generative AI")
AND (education OR learning OR teaching))
AND PUBYEAR > 2023
```
- **Filtro temporal:** `PUBYEAR > 2023`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** En las palabras clave del corpus: "chatgpt" = 81 ocurrencias, "generative ai" = 76, "generative artificial intelligence" = 71, con "generative ai" superando a "chatgpt" en 2026 (9 vs. <9 en frecuencia relativa), evidenciando transicion terminologica.

---

### 1.3 Marcos de pensamiento critico (Facione, Bloom, Ennis)

#### 1.3-A — Taxonomia de Facione y dimensiones del CT

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("critical thinking" W/3 (framework* OR model* OR taxonomy OR dimension*))
AND (Facione OR Bloom OR Ennis OR "Paul and Elder" OR "higher order thinking"))
```
- **Filtro temporal:** Sin filtro (fundamentacion teorica atemporal)
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El 80.3% del corpus (265/330) usa "critical thinking" de forma generica sin especificar dimensiones; solo 65 articulos operacionalizan CT en subdimensiones (problem solving = 38, self-regulation = 31, argumentation = 11, etc.). Esto revela necesidad de marcos taxonomicos rigurosos.

#### 1.3-B — Operacionalizacion del pensamiento critico en educacion

- **Cadena Scopus:**
```
TITLE-ABS-KEY("critical thinking" AND (operationali* OR measur* OR assess* OR instrument*)
AND (education OR learning))
AND PUBYEAR > 2015
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2015`
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** El corpus revela 13 categorias de CT (taxonomia Facione), pero con distribucion extremadamente desigual: CT generico 80.3%, problem solving 11.5%, self-regulation 9.4%, evaluation solo 0.3%. La medicion y operacionalizacion es un problema persistente.
- **Cadena refinada:**
```
TITLE-ABS-KEY("critical thinking" AND (operationali* OR measur* OR instrument*)
AND (education OR learning) AND (valid* OR reliab* OR psychometric*))
AND PUBYEAR > 2015
AND DOCTYPE(ar OR re)
AND SUBJAREA(SOCI OR PSYC)
```

---

### 1.4 Desarrollo del pensamiento critico mediante tecnologia

#### 1.4-A — Tecnologia y pensamiento critico

- **Cadena Scopus:**
```
TITLE-ABS-KEY("critical thinking" AND (technology OR "computer-assisted" OR "digital tool*" OR "online learning")
AND (develop* OR foster* OR enhanc* OR promot*))
AND PUBYEAR > 2018
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2018`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** Los 5 topicos NMF del corpus convergen en habilidades cognitivas superiores mediadas por tecnologia; el topico 1 (AI and higher-order cognitive skills) domina el campo. El FWCI mediano del topico "Education and Critical Thinking Development" es 45.09, indicando altisimo impacto.

#### 1.4-B — IA especificamente para pensamiento critico

- **Cadena Scopus:**
```
TITLE-ABS-KEY("artificial intelligence" AND "critical thinking"
AND (education OR learning OR teaching))
AND PUBYEAR > 2018
```
- **Filtro temporal:** `PUBYEAR > 2018`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** "artificial intelligence" (196 ocurrencias) y "critical thinking" (159 ocurrencias) son las dos palabras clave mas frecuentes del corpus, con link strength combinado dominante en la red de co-ocurrencia (421 nodos, 2,674 enlaces).

---

### 1.5 Brecha investigativa: por que se necesita esta revision

#### 1.5-A — Brecha: GenAI + CT + bibliometria

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("generative AI" OR "generative artificial intelligence" OR "ChatGPT" OR "large language model*")
AND "critical thinking"
AND (bibliometric* OR "systematic review" OR "scoping review" OR "meta-analy*"))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo (<50) — confirma la brecha**
- **Hallazgo que soporta:** La razon de ser del estudio: no existe revision bibliometrica previa que cruce GenAI con CT en educacion. Un volumen bajo (<10 resultados esperados) valida la originalidad de la investigacion.

#### 1.5-B — Brecha: ausencia de indicadores avanzados en revisiones existentes

- **Cadena Scopus:**
```
TITLE-ABS-KEY((bibliometric* OR scientometric*) AND "artificial intelligence" AND education
AND (FWCI OR "field-weighted" OR "sleeping beauty" OR "price index" OR "citation score*"))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo (<50) — confirma la brecha metodologica**
- **Hallazgo que soporta:** El estudio aplica indicadores avanzados (FWCI = 29.08, Price Index = 67.6%, Beauty Coefficient B̄ = 0.54, Outgrow Index, CSS) que no son comunes en revisiones bibliometricas educativas convencionales.

---

### 1.6 Revisiones bibliometricas y sistematicas existentes

#### 1.6-A — Revisiones bibliometricas en IA y educacion

- **Cadena Scopus:**
```
TITLE((bibliometric* OR scientometric* OR "science mapping")
AND ("artificial intelligence" OR "AI") AND education)
AND PUBYEAR > 2020
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2020`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El corpus identifica 204 fuentes (revistas/venues), con dominancia de *Interactive Learning Environments* (10 articulos), *IEEE EDUCON* (10), y *Education and Information Technologies* (8). Se necesita comparar con revisiones previas del mismo campo.

#### 1.6-B — Revisiones sistematicas sobre CT en educacion

- **Cadena Scopus:**
```
TITLE(("systematic review" OR "meta-analysis" OR "scoping review")
AND "critical thinking" AND (education OR pedagog*))
AND PUBYEAR > 2018
AND DOCTYPE(re)
```
- **Filtro temporal:** `PUBYEAR > 2018`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El h-index del corpus = 26 con 2,794 citas totales y media de 8.47 citas/articulo, lo que posiciona este campo como de alto impacto. Se requieren revisiones previas de CT para establecer linea base comparativa.

---

## 2. METODOLOGIA (~12 cadenas)

### 2.1 Metodologia bibliometrica y mapeo cientifico

#### 2.1-A — Fundamentos de analisis bibliometrico

- **Cadena Scopus:**
```
TITLE-ABS-KEY((bibliometric* OR scientometric*) AND ("science mapping" OR "research landscape" OR "knowledge structure")
AND (method* OR approach* OR technique*))
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** Sin filtro (fundamentacion metodologica)
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** El estudio emplea una bateria completa de tecnicas bibliometricas: analisis de co-citacion (534 nodos, 1,361 enlaces), acoplamiento bibliografico (242 documentos, 2,884 enlaces), co-autoria (957 nodos, 1,635 enlaces), co-ocurrencia de keywords (421 nodos, 2,674 enlaces), mapeo tematico estrategico y espectroscopia conceptual.
- **Cadena refinada:**
```
TITLE((bibliometric* OR scientometric*) AND ("science mapping" OR "knowledge structure")
AND (method* OR framework*))
AND DOCTYPE(ar OR re)
AND SUBJAREA(SOCI OR MULT)
```

#### 2.1-B — Bibliometria en investigacion educativa

- **Cadena Scopus:**
```
TITLE-ABS-KEY((bibliometric* OR scientometric*) AND (education OR "educational research" OR "educational technology")
AND ("research trend*" OR "knowledge map*" OR "intellectual structure"))
AND PUBYEAR > 2019
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2019`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El corpus proviene de 3 bases (Scopus 304, WoS 165, ERIC 51) con 63 paises representados, 412 instituciones y 1,001 autores unicos, justificando un enfoque multifuente para capturar la naturaleza interdisciplinaria del campo.

---

### 2.2 Tecnicas de analisis de redes (co-citacion, acoplamiento, co-autoria)

#### 2.2-A — Analisis de co-citacion y acoplamiento bibliografico

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("co-citation" OR "cocitation" OR "bibliographic coupling")
AND (network* OR analysis OR cluster*)
AND (bibliometric* OR scientometric*))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** Red de co-citacion de autores: 534 nodos, 1,361 enlaces, 38 clusters. Red de acoplamiento: 242 documentos, 2,884 enlaces, 23 clusters. Ratio de enlaces por documento en acoplamiento (11.9) vs co-autoria (1.7) demuestra convergencia intelectual superior a la colaboracion directa.

#### 2.2-B — Analisis de co-autoria y colaboracion cientifica

- **Cadena Scopus:**
```
TITLE-ABS-KEY("co-authorship" AND (network* OR collaborat*)
AND (bibliometric* OR scientometric* OR "social network analysis"))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** Red de co-autoria: 957 autores, 1,635 enlaces, 272 clusters (tamano medio = 3.5 autores). Indice de colaboracion = 3.78 autores/documento. 87% documentos multi-autor. Contraste clave: 717 enlaces de coupling entre paises vs. solo 65 de co-autoria (factor 11x), indicando convergencia intelectual sin colaboracion directa.

---

### 2.3 Herramientas: VOSviewer y Bibliometrix

#### 2.3-A — VOSviewer como herramienta de visualizacion bibliometrica

- **Cadena Scopus:**
```
TITLE-ABS-KEY("VOSviewer" AND (bibliometric* OR scientometric* OR "network visualization"))
AND DOCTYPE(ar OR re)
AND PUBYEAR > 2019
```
- **Filtro temporal:** `PUBYEAR > 2019`
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** VOSviewer se utiliza para las 5 redes centrales del estudio: co-citacion de autores y revistas, acoplamiento de documentos y paises, co-autoria de autores y paises, y co-ocurrencia de keywords. Necesario citar como herramienta estandar del campo.
- **Cadena refinada:**
```
TITLE("VOSviewer" AND (method* OR tool* OR software))
AND DOCTYPE(ar OR re)
AND PUBYEAR > 2020
```

#### 2.3-B — Bibliometrix R package

- **Cadena Scopus:**
```
TITLE-ABS-KEY("bibliometrix" AND (R OR "R package" OR "R software")
AND (bibliometric* OR scientometric*))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** Bibliometrix se emplea para mapas tematicos estrategicos (5 clusters con medianas de centralidad = 20.74 y densidad = 0.26), modelado NMF (5 topicos), analisis de productividad de autores (Lotka), y metricas descriptivas del corpus.

---

### 2.4 Analisis cualitativo asistido por LLM (contribucion novel)

#### 2.4-A — LLMs para analisis cualitativo de investigacion

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("large language model*" OR "LLM" OR "GPT" OR "ChatGPT")
AND ("qualitative analysis" OR "content analysis" OR "thematic analysis" OR "coding")
AND (research OR method*))
AND PUBYEAR > 2023
```
- **Filtro temporal:** `PUBYEAR > 2023`
- **Volumen esperado:** **Bajo-Medio (20–100)**
- **Hallazgo que soporta:** El estudio emplea triangulacion con 3 modelos LLM (DeepSeek-reasoner, DeepSeek R1-0528, Qwen3-235b-a22b) con acuerdo inter-modelo Jaccard medio J̄ = 0.73 (umbral de acuerdo sustancial > 0.65), acuerdo 100% en macro-temas (3/3 modelos), y grounding score de 96% para el modelo principal. Esta es una contribucion metodologica novel.

#### 2.4-B — Confiabilidad inter-codificador con IA

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("inter-coder reliab*" OR "inter-rater reliab*" OR "intercoder" OR "interrater")
AND ("artificial intelligence" OR "machine learning" OR "automated" OR "LLM"))
AND (research OR method*)
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** Triangulacion entre modelos LLM como forma de confiabilidad inter-codificador: Jaccard M1xM3 = 0.78, M1xM2 = 0.72, M2xM3 = 0.69. El modelo DeepSeek R1-0528 mostro 110 hallucination flags vs. 11 del DeepSeek-reasoner, evidenciando variabilidad sustancial entre modelos.

---

### 2.5 Protocolos de triangulacion y confiabilidad

#### 2.5-A — Triangulacion metodologica en investigacion mixta

- **Cadena Scopus:**
```
TITLE-ABS-KEY(triangulat* AND (method* OR "mixed method*" OR "multi-method")
AND (reliab* OR valid* OR rigor* OR trustworth*))
AND DOCTYPE(ar OR re)
AND PUBYEAR > 2018
```
- **Filtro temporal:** `PUBYEAR > 2018`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El estudio combina analisis bibliometrico cuantitativo con clasificacion cualitativa asistida por LLM, empleando triangulacion de fuentes (3 bases de datos), triangulacion de metodos (bibliometria + NLP + analisis tematico) y triangulacion de investigadores/herramientas (3 modelos LLM). Se necesita fundamentar esta estrategia en la literatura de metodos mixtos.

---

### 2.6 PRISMA, indicadores avanzados y protocolos de revision

#### 2.6-A — Protocolo PRISMA para revisiones sistematicas

- **Cadena Scopus:**
```
TITLE-ABS-KEY("PRISMA" AND ("systematic review" OR "scoping review")
AND (guideline* OR protocol* OR checklist*))
AND DOCTYPE(ar OR re)
AND PUBYEAR > 2019
```
- **Filtro temporal:** `PUBYEAR > 2019`
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** El estudio sigue el protocolo PRISMA para la seleccion de los 330 articulos a partir de Scopus (304), WoS (165) y ERIC (51) con criterios de inclusion/exclusion explicitados.
- **Cadena refinada:**
```
TITLE("PRISMA" AND (guideline* OR protocol*) AND (bibliometric* OR "systematic review"))
AND DOCTYPE(ar OR re)
AND PUBYEAR > 2020
AND SUBJAREA(SOCI OR HEAL)
```

#### 2.6-B — FWCI (Field-Weighted Citation Impact) como metrica

- **Cadena Scopus:**
```
TITLE-ABS-KEY("field-weighted citation impact" OR "FWCI")
AND (method* OR indicator* OR metric*)
AND (bibliometric* OR scientometric* OR evaluat*)
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo-Medio (20–80)**
- **Hallazgo que soporta:** FWCI medio del corpus = 29.08 (mediana = 4.82); 61.8% de articulos con FWCI > 1.0; 10% en el decil superior; 1.2% en el percentil 99. Un FWCI medio de 29.08 es excepcionalmente alto y requiere contextualizacion con la literatura sobre este indicador.

#### 2.6-C — CSS (Characteristic Scores and Scales)

- **Cadena Scopus:**
```
TITLE-ABS-KEY("characteristic scores and scales" OR ("CSS" AND citation* AND (class* OR distribut*)))
AND (bibliometric* OR scientometric*)
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** Distribucion CSS del corpus: 80.6% poorly cited (< beta1 = 8.47), 14.2% reasonably cited, 3.9% notably cited, 1.2% outstandingly cited (4 articulos con >90.24 citas: D'Mello 388, Essel 201, Essien 146, Liu 108).

#### 2.6-D — Price Index y obsolescencia bibliografica

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("Price Index" OR "price's index" OR "citation half-life" OR "reference age" OR obsolescen*)
AND (bibliometric* OR scientometric*))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo-Medio (30–80)**
- **Hallazgo que soporta:** Price Index medio = 67.6% (mediana = 69.7%), edad mediana de referencias = 3.0 anos, vida media citacional = 4.0 anos. Comparado con psicologia (30–40%) y humanidades (20–30%), esto indica un campo de alta inmediatez con literatura altamente efimera.

#### 2.6-E — Sleeping Beauty Index en cienciometria

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("sleeping beauty" OR "delayed recognition" OR "beauty coefficient")
AND (citation* OR bibliometric* OR scientometric*))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** B̄ = 0.54 (media), mediana = 0.0, maximo = 10.0. Tres sleeping beauties identificadas: Mahrous 2023 (B = 10.0, latencia 2 anos, pico de 20 citas en 2025), Almelweth 2022 (B = 2.72, 3 anos), Whitaker 2019 (B = 2.0, 2 anos).

#### 2.6-F — Outgrow Index (trascendencia citacional)

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("outgrow index" OR "citational transcendence" OR ("citation*" AND "surpass*" AND reference*))
AND (bibliometric* OR scientometric* OR indicator*))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo (<20) — indicador potencialmente novel**
- **Hallazgo que soporta:** Ratio citacional medio CR = 0.0826, mediana = 0.0175. Solo 15 articulos con OI > 0.30. Top: Liu et al. 2024 (OI = 0.69), D'Mello et al. 2012 (OI = 0.64), Essel et al. 2024 (OI = 0.56). Si el volumen es ultra-bajo (<5), confirma la novedad del indicador propuesto.

---

## 3. DISCUSION (~15 cadenas)

### 3.1 Revisiones bibliometricas existentes para comparacion

#### 3.1-A — Bibliometria de IA en educacion (benchmarking)

- **Cadena Scopus:**
```
TITLE((bibliometric* OR scientometric*) AND ("artificial intelligence" OR "AI")
AND (education OR learning OR teaching))
AND PUBYEAR > 2020
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2020`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** Comparacion del h-index = 26, FWCI medio = 29.08, y 63 paises del corpus actual con revisiones previas para establecer posicion relativa del campo GenAI + CT dentro del ecosistema mas amplio de IA educativa.

#### 3.1-B — Revisiones bibliometricas de CT en educacion

- **Cadena Scopus:**
```
TITLE((bibliometric* OR scientometric* OR "systematic review")
AND "critical thinking" AND education)
AND PUBYEAR > 2018
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2018`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El campo CT+educacion tiene metricas de base diferentes al nicho GenAI+CT. Comparar: el corpus actual tiene media de 8.47 citas/articulo y Price Index de 67.6% — valores que necesitan contexto comparativo con revisiones previas de CT educativo.

---

### 3.2 Brecha K-12 en investigacion IA + educacion

#### 3.2-A — IA y pensamiento critico en K-12

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("artificial intelligence" OR "AI" OR "generative AI" OR "ChatGPT")
AND "critical thinking"
AND ("K-12" OR "primary" OR "elementary" OR "secondary" OR "high school" OR "middle school"))
AND PUBYEAR > 2020
```
- **Filtro temporal:** `PUBYEAR > 2020`
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** Solo 25 articulos del corpus (7.6%) abordan K-12: secundaria 15 (4.5%), primaria 6 (1.8%), middle school 4 (1.2%). Un volumen bajo en Scopus confirma la sub-representacion sistematica de K-12 en la interseccion IA+CT.

#### 3.2-B — Disparidad educacion superior vs K-12 en EdTech

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("higher education" OR university OR college)
AND ("K-12" OR "primary education" OR "secondary education")
AND ("educational technology" OR "artificial intelligence" OR "digital learning")
AND (gap* OR disparit* OR underrepresent* OR imbalanc*))
AND PUBYEAR > 2019
```
- **Filtro temporal:** `PUBYEAR > 2019`
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** La ratio HE:K-12 en el corpus es 116:25 (4.6:1). Educacion superior acumula 63.7% de articulos con poblacion especificada. Esta disparidad necesita contextualizacion en la literatura sobre sesgos de representacion en investigacion educativa.

---

### 3.3 Problemas de operacionalizacion del pensamiento critico

#### 3.3-A — CT como constructo difuso en investigacion educativa

- **Cadena Scopus:**
```
TITLE-ABS-KEY("critical thinking" AND (defini* OR conceptuali* OR operationali* OR construct*)
AND (challeng* OR problem* OR ambigu* OR inconsisten*))
AND (education OR learning)
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** 80.3% del corpus (265 articulos) usa "critical thinking" sin especificar dimensiones. De los que operacionalizan: problem solving = 38, self-regulation = 31, higher-order thinking (generico) = 27, argumentation = 11, inference = 4, evaluation = solo 1 (0.3%). Esto sugiere un problema persistente de definicion.

#### 3.3-B — Facione y la evaluacion de subdimensiones de CT

- **Cadena Scopus:**
```
TITLE-ABS-KEY(Facione AND "critical thinking"
AND (dimension* OR skill* OR disposit* OR "interpretation" OR "analysis" OR "evaluation" OR "inference" OR "explanation" OR "self-regulation"))
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo-Medio (30–100)**
- **Hallazgo que soporta:** La clasificacion del corpus segun taxonomia Facione revela 13 categorias pero con concentracion extrema en el generico (80.3%). Subdimensiones como "evaluation" (0.3%) y "analysis" (0.9%) estan casi ausentes, a pesar de ser centrales en el modelo de Facione.

---

### 3.4 Formacion docente y adopcion de IA

#### 3.4-A — Formacion docente en IA y competencias digitales

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("teacher education" OR "teacher training" OR "teacher professional development"
OR "pre-service teacher*" OR "in-service teacher*")
AND ("artificial intelligence" OR "AI" OR "generative AI")
AND (competenc* OR prepar* OR read* OR adopt*))
AND PUBYEAR > 2020
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2020`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** Solo 11 articulos (3.3%) del corpus abordan formacion docente: 10 pre-service (3.0%) y 1 in-service (0.3%). La produccion anual de teacher training se mantiene <10 articulos durante todo el periodo, sin crecimiento significativo a pesar de la explosion del campo.

#### 3.4-B — Docentes en servicio y adopcion de IA generativa

- **Cadena Scopus:**
```
TITLE-ABS-KEY("in-service teacher*" AND ("artificial intelligence" OR "generative AI" OR "ChatGPT")
AND (training OR profession* OR adopt* OR percept*))
AND PUBYEAR > 2022
```
- **Filtro temporal:** `PUBYEAR > 2022`
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** Solo 1 articulo (0.3%) del corpus aborda docentes en servicio — virtualmente una ausencia total. Un volumen bajo en Scopus confirma que esta brecha no es artefacto del corpus sino del campo global.

---

### 3.5 Implicaciones eticas de GenAI en educacion

#### 3.5-A — Etica de la IA generativa en educacion

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("generative AI" OR "generative artificial intelligence" OR "ChatGPT" OR "large language model*")
AND (ethic* OR "academic integrity" OR plagiari* OR bias OR fairness)
AND education)
AND PUBYEAR > 2022
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2022`
- **Volumen esperado:** Alto (>500)
- **Hallazgo que soporta:** El topico NMF 5 (Ethics and responsible implementation) emerge como cluster tematico diferenciado. El gap analysis identifica "Engineering Ethics" como concepto emergente (primera aparicion en 2023 en la espectroscopia). El analisis SOTA revela "experiment x Community of Inquiry" (507 x 4, co-ocurrencia = 0) como brecha etica-metodologica.
- **Cadena refinada:**
```
TITLE-ABS-KEY(("generative AI" OR "ChatGPT" OR "large language model*")
AND (ethic* OR "academic integrity" OR "responsible use")
AND education AND (framework* OR guideline* OR polic*))
AND PUBYEAR > 2022
AND DOCTYPE(ar OR re)
AND SUBJAREA(SOCI)
```

---

### 3.6 Sobre-dependencia y dependencia cognitiva

#### 3.6-A — Dependencia cognitiva de IA y automatizacion

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("cognitive dependenc*" OR "over-reliance" OR "overreliance" OR "automation bias"
OR "cognitive offloading" OR "deskilling")
AND ("artificial intelligence" OR "AI" OR "ChatGPT" OR "generative AI")
AND (education OR learning OR student*))
AND PUBYEAR > 2021
```
- **Filtro temporal:** `PUBYEAR > 2021`
- **Volumen esperado:** **Bajo-Medio (20–100)**
- **Hallazgo que soporta:** El corpus muestra dominancia de GenAI generico (82.1%, 271 articulos sin nombrar herramienta especifica), sugiriendo interaccion superficial con las herramientas. Solo 23.3% nombra ChatGPT explicitamente. El analisis SOTA identifica "deep learning x environment" (20 x 115, co-ocurrencia = 0) como brecha en comprension de mecanismos de dependencia cognitiva.

---

### 3.7 Marcos pedagogicos (TPACK, CoI, SAMR)

#### 3.7-A — Marcos pedagogicos para integracion de IA

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("TPACK" OR "Technological Pedagogical Content Knowledge"
OR "Community of Inquiry" OR "SAMR" OR "GASA" OR "scaffolding")
AND ("artificial intelligence" OR "AI" OR "generative AI")
AND education)
AND PUBYEAR > 2020
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2020`
- **Volumen esperado:** Medio (50–500)
- **Hallazgo que soporta:** El corpus identifica frameworks especificos: GASA, GenAI-PP, GRATL, R5E, GenAIDF, CoI, TPACK. El cluster motor del mapa tematico ("education; human; metacognition": centralidad alta, densidad 1.20) integra marcos pedagogicos con IA. El gap SOTA "experiment x Community of Inquiry" (507 x 4, co-ocurrencia = 0) sugiere desconexion teoria-practica.

#### 3.7-B — TPACK en la era de IA generativa

- **Cadena Scopus:**
```
TITLE-ABS-KEY("TPACK" AND ("artificial intelligence" OR "generative AI" OR "ChatGPT")
AND (teacher* OR educator* OR pedagog*))
AND PUBYEAR > 2022
```
- **Filtro temporal:** `PUBYEAR > 2022`
- **Volumen esperado:** **Bajo-Medio (20–80)**
- **Hallazgo que soporta:** El factor de dominancia de Hwang, G.-J. (autor mas prolijo, 6 articulos) es 0.17, indicando rol de senior/colaborador. TPACK como marco necesita actualizacion para GenAI; la literatura reciente sobre esta actualizacion es la que se busca.

---

### 3.8 Dominio de educacion superior en investigacion EdTech

#### 3.8-A — Sesgo de representacion hacia educacion superior

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("higher education" OR "university" OR "college")
AND ("educational technology" OR "artificial intelligence" OR "digital learning")
AND (dominan* OR overrepresent* OR bias* OR skew*))
AND PUBYEAR > 2019
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2019`
- **Volumen esperado:** **Bajo (<50)**
- **Hallazgo que soporta:** El 63.7% de los articulos con poblacion especificada son de HE (116/182). Crecimiento diferencial: HE paso de 3 articulos (2023) a >80 (2025); K-12 de 1 a ~15. La ratio se mantiene desigual en todo el periodo, indicando sesgo estructural.

---

### 3.9 Patrones de crecimiento exponencial en campos emergentes

#### 3.9-A — Crecimiento exponencial post-ChatGPT en investigacion

- **Cadena Scopus:**
```
TITLE-ABS-KEY(("ChatGPT" OR "generative AI" OR "large language model*")
AND ("exponential growth" OR "rapid growth" OR "publication trend*" OR "research trend*")
AND (bibliometric* OR scientometric* OR "research output"))
AND PUBYEAR > 2023
```
- **Filtro temporal:** `PUBYEAR > 2023`
- **Volumen esperado:** **Bajo-Medio (20–80)**
- **Hallazgo que soporta:** El corpus muestra crecimiento explosivo: 1→9→51→236→29 articulos (2022→2023→2024→2025→2026 parcial). Tasa 2022-2023 = 800%, 2023-2024 = 467%. RRI paso de 0.003 (2009) a 0.715 (2025). Se necesita comparar con patrones de crecimiento en otros campos emergentes post-disruptivos.

#### 3.9-B — Patrones colaborativos en campos emergentes

- **Cadena Scopus:**
```
TITLE-ABS-KEY((collaborat* OR "co-authorship" OR "international cooperation")
AND ("emerging field*" OR "new field*" OR "nascent")
AND (bibliometric* OR scientometric*))
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** Sin filtro
- **Volumen esperado:** **Bajo-Medio (30–80)**
- **Hallazgo que soporta:** 75.8% articulos SCP vs 24.2% MCP; 272 clusters de co-autoria con tamano medio de 3.5 autores; solo 65 enlaces de co-autoria entre paises vs 717 de coupling (11x). Hong Kong lidera MCP% (78%), seguido de Sweden (100% pero bajo N), Mexico (57%), Australia (56%). Esto sugiere convergencia intelectual global pero fragmentacion colaborativa.

#### 3.9-C — Open access y aceleracion de impacto en campos emergentes

- **Cadena Scopus:**
```
TITLE-ABS-KEY("open access" AND (impact OR citation* OR disseminat*)
AND ("artificial intelligence" OR "educational technology")
AND (bibliometric* OR scientometric*))
AND PUBYEAR > 2020
AND DOCTYPE(ar OR re)
```
- **Filtro temporal:** `PUBYEAR > 2020`
- **Volumen esperado:** **Bajo-Medio (20–80)**
- **Hallazgo que soporta:** 46.67% del corpus (154 articulos) es OA; de estos, Gold OA = 74.7%, Hybrid = 11.7%, Bronze = 7.8%, Green = 4.5%, Diamond = 1.3%. La alta tasa de OA en un campo emergente necesita contextualizacion respecto al impacto citacional diferencial OA vs non-OA.

---

## 4. Matriz de Trazabilidad

La siguiente matriz vincula cada cadena de busqueda con la seccion del articulo, el hallazgo especifico y la metrica cuantitativa que soporta.

| ID Cadena | Seccion | Sub-tema | Hallazgo clave | Metrica/Valor |
|---|---|---|---|---|
| **1.1-A** | Intro | Contexto macro IA+Ed | Campo en expansion acelerada | CAGR = 21.9%, duplicacion = 3.2 anos |
| **1.1-B** | Intro | Transf. digital HE | Dominio de educacion superior | 63.7% corpus con poblacion = HE |
| **1.2-A** | Intro | GenAI catalizador | ChatGPT como punto de inflexion | 800% crecimiento 2022-2023; ChatGPT = 23.3% |
| **1.2-B** | Intro | Evolucion terminologica | GenAI supera ChatGPT | "generative ai" > "chatgpt" en 2026 |
| **1.3-A** | Intro | Marcos CT | Uso generico de CT | 80.3% sin especificar dimensiones |
| **1.3-B** | Intro | Operacionalizacion CT | Distribucion desigual de dimensiones | Evaluation = 0.3%, Problem solving = 11.5% |
| **1.4-A** | Intro | Tecnologia + CT | Alto impacto del tema CT + Ed | FWCI mediano topico CT = 45.09 |
| **1.4-B** | Intro | IA + CT | Dominancia tematica | AI = 196 ocurrencias, CT = 159 ocurrencias |
| **1.5-A** | Intro | Brecha principal | Ausencia de revision bibliometrica GenAI+CT | Volumen esperado < 10 |
| **1.5-B** | Intro | Brecha metodologica | Indicadores avanzados no usados | FWCI, Price Index, CSS, Beauty Coef. |
| **1.6-A** | Intro | Revisiones IA+Ed | Ecosistema de revisiones previas | 204 fuentes en corpus, top: ILE = 10 |
| **1.6-B** | Intro | Revisiones CT+Ed | Linea base comparativa | h-index = 26, 2,794 citas, 8.47 citas/art |
| **2.1-A** | Metodo | Bibliometria general | Bateria completa de redes | 5 tipos de redes, >500 nodos cada una |
| **2.1-B** | Metodo | Bibliometria educativa | Corpus multifuente | 3 bases, 63 paises, 412 instituciones |
| **2.2-A** | Metodo | Co-citacion/coupling | Convergencia intelectual | Coupling 11.9 links/doc vs co-aut 1.7 |
| **2.2-B** | Metodo | Co-autoria | Fragmentacion colaborativa | 272 clusters, tamano medio 3.5, IC = 3.78 |
| **2.3-A** | Metodo | VOSviewer | Herramienta de visualizacion | 5 redes centrales visualizadas |
| **2.3-B** | Metodo | Bibliometrix | Mapeo tematico | 5 clusters, centralidad med. = 20.74 |
| **2.4-A** | Metodo | LLM cualitativo (novel) | Triangulacion LLM | J̄ = 0.73, grounding = 96% |
| **2.4-B** | Metodo | Inter-coder IA | Variabilidad entre modelos | Hallucination flags: 11 vs 110 |
| **2.5-A** | Metodo | Triangulacion | Triple triangulacion | 3 bases, 3 metodos, 3 modelos |
| **2.6-A** | Metodo | PRISMA | Protocolo de seleccion | 330 de Scopus 304 + WoS 165 + ERIC 51 |
| **2.6-B** | Metodo | FWCI | Impacto ponderado | FWCI = 29.08 media, 4.82 mediana |
| **2.6-C** | Metodo | CSS | Distribucion citacional | 80.6% poorly, 1.2% outstanding |
| **2.6-D** | Metodo | Price Index | Obsolescencia | PI = 67.6%, ref. age = 3.0 anos |
| **2.6-E** | Metodo | Sleeping Beauty | Reconocimiento tardio | B̄ = 0.54, max B = 10.0 |
| **2.6-F** | Metodo | Outgrow Index | Trascendencia citacional | CR medio = 0.0826, OI max = 0.69 |
| **3.1-A** | Discusion | Benchmarking IA+Ed | Posicion relativa del campo | h = 26, FWCI = 29.08, 63 paises |
| **3.1-B** | Discusion | Benchmarking CT+Ed | Linea base CT | 8.47 citas/art, PI = 67.6% |
| **3.2-A** | Discusion | Brecha K-12 | Sub-representacion K-12 | 7.6% corpus, sec. = 4.5%, prim. = 1.8% |
| **3.2-B** | Discusion | Disparidad HE vs K-12 | Ratio desigual persistente | HE:K12 = 116:25 (4.6:1) |
| **3.3-A** | Discusion | CT constructo difuso | Genericidad dominante | 80.3% sin dimensiones, eval. = 0.3% |
| **3.3-B** | Discusion | Facione subdimensiones | Subdimensiones ausentes | Analysis = 0.9%, Evaluation = 0.3% |
| **3.4-A** | Discusion | Formacion docente | Ausencia docentes | 11 articulos (3.3%), <10/ano |
| **3.4-B** | Discusion | In-service teachers | Ausencia casi total | 1 articulo = 0.3% del corpus |
| **3.5-A** | Discusion | Etica GenAI | Cluster etico emergente | NMF topico 5, Ethics emergente 2023 |
| **3.6-A** | Discusion | Dependencia cognitiva | Interaccion superficial | 82.1% sin nombrar herramienta |
| **3.7-A** | Discusion | Marcos pedagogicos | Frameworks identificados | GASA, GenAI-PP, GRATL, CoI, TPACK |
| **3.7-B** | Discusion | TPACK + GenAI | Actualizacion TPACK | Hwang dominance = 0.17 |
| **3.8-A** | Discusion | Sesgo HE | Sobre-representacion HE | 63.7%, HE 3→>80 (2023→2025) |
| **3.9-A** | Discusion | Crecimiento exponencial | Explosion post-ChatGPT | 800%, RRI 0.003→0.715 |
| **3.9-B** | Discusion | Fragmentacion colab. | Convergencia sin colaboracion | 717 coupling vs 65 co-aut (11x) |
| **3.9-C** | Discusion | Open access | Alta tasa OA | 46.67% OA, Gold = 74.7% |

---

## 5. Resumen Cuantitativo de la Estrategia

| Seccion | Sub-temas | Cadenas base | Cadenas refinadas | Total |
|---|---|---|---|---|
| Introduccion | 6 | 12 | 4 | 16 |
| Metodologia | 6 | 12 | 3 | 15 |
| Discusion | 9 | 13 | 1 | 14 |
| **Total** | **21** | **37** | **8** | **45** |

### Distribucion por volumen esperado

| Volumen | Cadenas | Proposito |
|---|---|---|
| Bajo (<50) | 13 | Confirman brechas y originalidad |
| Bajo-Medio (20–100) | 9 | Nichos especificos con literatura focalizada |
| Medio (50–500) | 10 | Fundamentacion con corpus manejable |
| Alto (>500) | 5 | Contextualizacion amplia (requieren refinamiento) |

### Cobertura tematica

La estrategia cubre:
- **3 temas inductivos** del NMF: habilidades cognitivas (1.4, 3.3, 3.6), pedagogia digital (1.2, 3.7), etica (3.5)
- **3 hallazgos poblacionales criticos**: brecha K-12 = 7.6% (3.2-A/B), ausencia docentes in-service = 0.3% (3.4-A/B), sobre-representacion HE = 63.7% (3.8-A)
- **Indicadores avanzados**: FWCI (2.6-B), CSS (2.6-C), Price Index (2.6-D), Sleeping Beauty (2.6-E), Outgrow Index (2.6-F)
- **Contribucion novel**: analisis cualitativo con LLM (2.4-A/B)

---

