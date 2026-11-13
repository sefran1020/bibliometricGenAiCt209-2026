"""
Motor de Triangulacion LLM para Credibilidad Bibliometrica
============================================================
Ejecuta clasificacion/analisis con dos LLMs independientes y computa
metricas de acuerdo inter-codificador (ICR) para credibilidad publicable.

Fases soportadas:
- Phase 4b: clasificacion de citas (Cohen's Kappa, matrices de confusion)
- Phase 2e: descubrimiento inductivo de temas (Jaccard, match greedy)

VERSION: 1.1 (con trazabilidad completa)
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import CITATION_TYPES, CITATION_PURPOSES, TRIANGULATION_DIR, OUTPUT_DIR

logger = logging.getLogger("bibliometrico.triangulation")

# Directorio de logs para trazabilidad
TRIANGULATION_LOGS_DIR = Path(OUTPUT_DIR) / "triangulation" / "logs"


# ---------------------------------------------------------------------------
# Tabla de equivalencia de modelos para triangulacion valida
# ---------------------------------------------------------------------------
# Tier: nivel de capacidad comparable.  Los modelos dentro del mismo tier
# son considerados "equivalentes" para inter-coder reliability.
# Tier 1 = frontier, Tier 2 = strong, Tier 3 = mid, Tier 4 = small/free

_MODEL_TIERS: dict[str, int] = {
    # --- Tier 1: frontier ---
    "deepseek-reasoner": 1,
    "deepseek/deepseek-r1-0528": 1,
    "deepseek/deepseek-r1-0528:free": 1,
    "deepseek/deepseek-r1": 1,
    "anthropic/claude-sonnet-4-20250514": 1,
    "anthropic/claude-sonnet-4": 1,
    "anthropic/claude-sonnet-4.5": 1,
    "anthropic/claude-opus-4": 1,
    "gpt-4o": 1,
    "openai/gpt-4o": 1,
    "o3-mini": 1,
    "openai/o3-mini": 1,
    "qwen/qwen3-235b-a22b": 1,
    "qwen/qwen3-235b-a22b-2507": 1,
    # --- Tier 2: strong ---
    "deepseek-chat": 2,
    "deepseek/deepseek-chat": 2,
    "deepseek/deepseek-v3-0324": 2,
    "anthropic/claude-3.5-sonnet": 2,
    "anthropic/claude-haiku-3.5": 2,
    "gpt-4o-mini": 2,
    "openai/gpt-4o-mini": 2,
    "qwen/qwen3-30b-a3b": 2,
    "google/gemini-2.5-flash-preview": 2,
    # --- Tier 3: mid ---
    "qwen/qwen3-8b": 3,
    "meta-llama/llama-3.1-70b-instruct": 3,
    "google/gemma-2-27b-it": 3,
    # --- Tier 4: small/free ---
    "meta-llama/llama-3.1-8b-instruct": 4,
    "qwen/qwen3-4b": 4,
}


def _get_model_tier(model: str) -> Optional[int]:
    """Retorna el tier del modelo, o None si no esta en la tabla."""
    return _MODEL_TIERS.get(model)


def _check_model_equivalence(model_a_name: str, model_b_name: str) -> dict:
    """Verifica equivalencia de tier entre dos modelos.

    Returns:
        dict con tier_a, tier_b, equivalent (bool), warning (str o None).
    """
    tier_a = _get_model_tier(model_a_name)
    tier_b = _get_model_tier(model_b_name)

    result = {
        "model_a": model_a_name,
        "model_b": model_b_name,
        "tier_a": tier_a,
        "tier_b": tier_b,
        "equivalent": False,
        "warning": None,
    }

    if tier_a is None or tier_b is None:
        unknown = []
        if tier_a is None:
            unknown.append(model_a_name)
        if tier_b is None:
            unknown.append(model_b_name)
        result["warning"] = (
            f"Model(s) not in equivalence table: {unknown}. "
            f"Cannot verify tier equivalence. Proceeding anyway — "
            f"verify manually that models are comparable."
        )
        return result

    if tier_a == tier_b:
        result["equivalent"] = True
    else:
        result["warning"] = (
            f"Model tier mismatch: {model_a_name} (tier {tier_a}) vs "
            f"{model_b_name} (tier {tier_b}). "
            f"For publishable inter-coder reliability, use models of "
            f"equivalent capability (same tier). Proceeding anyway."
        )

    return result


# ---------------------------------------------------------------------------
# Configuracion de modelos
# ---------------------------------------------------------------------------

@dataclass
class ModelConfig:
    """Configuracion de un modelo LLM para triangulacion."""
    provider: str
    model: str
    label: str = ""
    cache_prefix: str = ""

    def __post_init__(self):
        if not self.label:
            self.label = f"{self.provider}/{self.model}"
        if not self.cache_prefix:
            self.cache_prefix = f"{self.provider}__{self.model}_"


# ---------------------------------------------------------------------------
# Triangulador principal
# ---------------------------------------------------------------------------

class LLMTriangulator:
    """Orquesta ejecucion dual y computo de acuerdo entre dos LLMs."""

    def __init__(
        self,
        model_a: ModelConfig,
        model_b: ModelConfig,
        articles: list[dict],
        article_key: str = None,
        max_citations: int = 30,
    ):
        self.model_a = model_a
        self.model_b = model_b
        self.articles = articles
        self.article_key = article_key
        self.max_citations = max_citations

        TRIANGULATION_DIR.mkdir(parents=True, exist_ok=True)

        # Verificar equivalencia de modelos (ANTES de usarla en trace_log)
        self.equivalence = _check_model_equivalence(model_a.model, model_b.model)

        # Trazabilidad
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.trace_log = {
            'session_id': self.session_id,
            'started_at': datetime.now().isoformat(),
            'config': {
                'model_a': model_a.label,
                'model_b': model_b.label,
                'n_articles': len(articles),
                'article_key': article_key,
                'max_citations': max_citations,
                'model_equivalence': self.equivalence,
            },
            'operations': [],
        }

        logger.info("=" * 60)
        logger.info("LLM TRIANGULATION ENGINE")
        logger.info("=" * 60)
        logger.info(f"  Model A: {model_a.label} (tier {self.equivalence['tier_a'] or '?'})")
        logger.info(f"  Model B: {model_b.label} (tier {self.equivalence['tier_b'] or '?'})")
        if self.equivalence["equivalent"]:
            logger.info(f"  Equivalence: OK (both tier {self.equivalence['tier_a']})")
        elif self.equivalence["warning"]:
            logger.warning(f"  {self.equivalence['warning']}")
        logger.info(f"  Session ID: {self.session_id}")

    def _log_operation(self, operation: str, details: dict):
        """Registrar operacion para trazabilidad."""
        self.trace_log['operations'].append({
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'details': details,
        })

    def save_trace_log(self):
        """Guardar log de trazabilidad unificado a disco."""
        TRIANGULATION_LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.trace_log['completed_at'] = datetime.now().isoformat()
        log_path = TRIANGULATION_LOGS_DIR / f"trace_triangulation_{self.session_id}.json"
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(self.trace_log, f, indent=2, ensure_ascii=False)
        logger.info(f"  Trace log saved: {log_path}")

    # =====================================================================
    # PHASE 4b: Citation Classification Triangulation
    # =====================================================================

    def triangulate_phase4b(self) -> dict:
        """
        Ejecuta clasificacion de citas con ambos modelos y computa acuerdo.

        Returns:
            dict con clasificaciones de ambos modelos y metricas de acuerdo.
        """
        from src.llm_analyzer import LLMAnalyzer

        logger.info("--- Phase 4b Triangulation ---")
        self._log_operation("phase4b_start", {})

        # Seleccionar articulos target
        if self.article_key:
            targets = [a for a in self.articles if a["key"] == self.article_key]
        else:
            targets = [a for a in self.articles if a.get("citation_contexts")]

        if not targets:
            logger.warning("No articles with citation contexts found")
            return {"error": "No citation contexts to triangulate"}

        # Instanciar dos analizadores con cache_prefix distinto
        analyzer_a = LLMAnalyzer(
            provider=self.model_a.provider,
            model=self.model_a.model,
            cache_prefix=self.model_a.cache_prefix,
        )
        analyzer_b = LLMAnalyzer(
            provider=self.model_b.provider,
            model=self.model_b.model,
            cache_prefix=self.model_b.cache_prefix,
        )

        # Verificar que ambos clientes estan disponibles
        if not analyzer_a.llm or not analyzer_a.llm.client:
            return {"error": f"Model A ({self.model_a.label}) client not available"}
        if not analyzer_b.llm or not analyzer_b.llm.client:
            return {"error": f"Model B ({self.model_b.label}) client not available"}

        self._log_operation("analyzers_initialized", {
            "analyzer_a_session": analyzer_a.session_id,
            "analyzer_b_session": analyzer_b.session_id,
        })

        # Clasificar con ambos modelos
        results_a = {}
        results_b = {}

        for article in targets:
            key = article["key"]
            logger.info(f"  [{key}] Classifying with Model A...")
            results_a[key] = analyzer_a.analyze_article_citations(
                article, max_citations=self.max_citations
            )
            logger.info(f"  [{key}] Classifying with Model B...")
            results_b[key] = analyzer_b.analyze_article_citations(
                article, max_citations=self.max_citations
            )

        # Guardar trace logs individuales de cada analyzer
        analyzer_a.save_trace_log()
        analyzer_b.save_trace_log()

        # Capturar session summaries para provenance
        summary_a = analyzer_a.get_session_summary()
        summary_b = analyzer_b.get_session_summary()

        self._log_operation("phase4b_classification_done", {
            "n_articles": len(targets),
            "summary_a": summary_a,
            "summary_b": summary_b,
        })

        # Computar metricas de acuerdo
        agreement = self._compute_citation_agreement(results_a, results_b)

        self._log_operation("phase4b_complete", {
            "total_paired": agreement.get("total_paired", 0),
            "kappa_type": agreement.get("kappa_type", 0),
            "kappa_purpose": agreement.get("kappa_purpose", 0),
        })

        # Provenance dict
        provenance = {
            "model_a": summary_a,
            "model_b": summary_b,
            "triangulation_session_id": self.session_id,
        }

        return {
            "model_a": self.model_a.label,
            "model_b": self.model_b.label,
            "model_equivalence": self.equivalence,
            "n_articles": len(targets),
            "results_a": results_a,
            "results_b": results_b,
            "agreement": agreement,
            "provenance": provenance,
        }

    def _compute_citation_agreement(
        self,
        results_a: dict[str, list[dict]],
        results_b: dict[str, list[dict]],
    ) -> dict:
        """Computa Cohen's Kappa y % acuerdo entre clasificaciones."""
        from sklearn.metrics import cohen_kappa_score, confusion_matrix

        types_a = []
        types_b = []
        purposes_a = []
        purposes_b = []
        both_agree = 0
        total_paired = 0
        disagreements = []

        for key in results_a:
            list_a = results_a.get(key, [])
            list_b = results_b.get(key, [])

            # Parear por indice (mismas citas en mismo orden)
            n_pairs = min(len(list_a), len(list_b))
            for i in range(n_pairs):
                ca = list_a[i]
                cb = list_b[i]

                t_a = ca.get("type", "neutral")
                t_b = cb.get("type", "neutral")
                p_a = ca.get("purpose", "context")
                p_b = cb.get("purpose", "context")

                types_a.append(t_a)
                types_b.append(t_b)
                purposes_a.append(p_a)
                purposes_b.append(p_b)

                total_paired += 1
                if t_a == t_b and p_a == p_b:
                    both_agree += 1
                else:
                    disagreements.append({
                        "article_key": key,
                        "citation_idx": i,
                        "model_a": {"type": t_a, "purpose": p_a},
                        "model_b": {"type": t_b, "purpose": p_b},
                    })

        if total_paired == 0:
            return {"error": "No paired classifications to compare"}

        # Cohen's Kappa para type
        kappa_type = cohen_kappa_score(
            types_a, types_b, labels=CITATION_TYPES
        )
        # Cohen's Kappa para purpose
        kappa_purpose = cohen_kappa_score(
            purposes_a, purposes_b, labels=CITATION_PURPOSES
        )

        # Matrices de confusion
        cm_type = confusion_matrix(
            types_a, types_b, labels=CITATION_TYPES
        ).tolist()
        cm_purpose = confusion_matrix(
            purposes_a, purposes_b, labels=CITATION_PURPOSES
        ).tolist()

        # % acuerdo
        pct_agree_type = sum(
            1 for a, b in zip(types_a, types_b) if a == b
        ) / total_paired
        pct_agree_purpose = sum(
            1 for a, b in zip(purposes_a, purposes_b) if a == b
        ) / total_paired
        pct_agree_both = both_agree / total_paired

        logger.info(f"  Kappa (type): {kappa_type:.3f}")
        logger.info(f"  Kappa (purpose): {kappa_purpose:.3f}")
        logger.info(f"  % Agreement (both): {pct_agree_both:.1%}")

        return {
            "total_paired": total_paired,
            "kappa_type": round(kappa_type, 4),
            "kappa_purpose": round(kappa_purpose, 4),
            "pct_agree_type": round(pct_agree_type, 4),
            "pct_agree_purpose": round(pct_agree_purpose, 4),
            "pct_agree_both": round(pct_agree_both, 4),
            "confusion_matrix_type": {
                "labels": CITATION_TYPES,
                "matrix": cm_type,
            },
            "confusion_matrix_purpose": {
                "labels": CITATION_PURPOSES,
                "matrix": cm_purpose,
            },
            "disagreements": disagreements[:20],  # Limitar ejemplos
            "n_disagreements": len(disagreements),
        }

    # =====================================================================
    # PHASE 2e: Inductive Topic Discovery Triangulation
    # =====================================================================

    def triangulate_phase2e(self) -> dict:
        """
        Ejecuta descubrimiento inductivo con ambos modelos y compara taxonomias.

        Returns:
            dict con taxonomias de ambos modelos y metricas de similitud.
        """
        from src.inductive_topic_discovery import InductiveAbstractAnalyzer

        logger.info("--- Phase 2e Triangulation ---")
        self._log_operation("phase2e_start", {})

        # Instanciar dos analizadores (session_id automatico unico por timestamp)
        import time

        analyzer_a = InductiveAbstractAnalyzer(
            articles=self.articles,
            provider=self.model_a.provider,
            model=self.model_a.model,
            reasoning_model="same",
        )

        # Pequena pausa para asegurar session_id distinto
        time.sleep(1.1)

        analyzer_b = InductiveAbstractAnalyzer(
            articles=self.articles,
            provider=self.model_b.provider,
            model=self.model_b.model,
            reasoning_model="same",
        )

        self._log_operation("phase2e_analyzers_initialized", {
            "session_a": analyzer_a.session_id,
            "session_b": analyzer_b.session_id,
        })

        # Ejecutar analisis completo con ambos
        logger.info(f"  Running Model A ({self.model_a.label})...")
        results_a = analyzer_a.run_complete_analysis()

        logger.info(f"  Running Model B ({self.model_b.label})...")
        results_b = analyzer_b.run_complete_analysis()

        self._log_operation("phase2e_analysis_done", {
            "session_a": results_a.get("session_id", ""),
            "session_b": results_b.get("session_id", ""),
        })

        # Comparar taxonomias
        taxonomy_a = (
            results_a.get("phase1_thematic_mapping", {})
            .get("synthesis", {})
            .get("taxonomy", [])
        )
        taxonomy_b = (
            results_b.get("phase1_thematic_mapping", {})
            .get("synthesis", {})
            .get("taxonomy", [])
        )

        comparison = self._compare_taxonomies(taxonomy_a, taxonomy_b)

        # Comparar grounding scores
        grounding_a = (
            results_a.get("phase1_thematic_mapping", {})
            .get("hallucination_control", {})
            .get("avg_grounding_score", 0)
        )
        grounding_b = (
            results_b.get("phase1_thematic_mapping", {})
            .get("hallucination_control", {})
            .get("avg_grounding_score", 0)
        )

        self._log_operation("phase2e_complete", {
            "n_themes_a": len(taxonomy_a),
            "n_themes_b": len(taxonomy_b),
            "jaccard_names": comparison.get("jaccard_names", 0),
        })

        return {
            "model_a": self.model_a.label,
            "model_b": self.model_b.label,
            "model_equivalence": self.equivalence,
            "session_a": results_a.get("session_id", ""),
            "session_b": results_b.get("session_id", ""),
            "taxonomy_a": taxonomy_a,
            "taxonomy_b": taxonomy_b,
            "comparison": comparison,
            "grounding": {
                "model_a": grounding_a,
                "model_b": grounding_b,
            },
            "results_a_full": results_a,
            "results_b_full": results_b,
        }

    def _normalize_text(self, text: str) -> str:
        """Normalizar texto para comparacion."""
        import re
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _text_jaccard(self, text_a: str, text_b: str) -> float:
        """Calcula Jaccard similarity entre conjuntos de palabras."""
        words_a = set(self._normalize_text(text_a).split())
        words_b = set(self._normalize_text(text_b).split())
        if not words_a or not words_b:
            return 0.0
        intersection = words_a & words_b
        union = words_a | words_b
        return len(intersection) / len(union)

    def _compare_taxonomies(
        self,
        taxonomy_a: list[dict],
        taxonomy_b: list[dict],
    ) -> dict:
        """Compara dos taxonomias con Jaccard y match greedy."""
        if not taxonomy_a or not taxonomy_b:
            return {"error": "One or both taxonomies are empty"}

        # Jaccard global de nombres de temas
        names_a = " ".join(t.get("theme", "") for t in taxonomy_a)
        names_b = " ".join(t.get("theme", "") for t in taxonomy_b)
        global_jaccard_names = self._text_jaccard(names_a, names_b)

        # Jaccard global de definiciones
        defs_a = " ".join(t.get("definition", "") for t in taxonomy_a)
        defs_b = " ".join(t.get("definition", "") for t in taxonomy_b)
        global_jaccard_defs = self._text_jaccard(defs_a, defs_b)

        # Match greedy 1:1 de temas por similitud nombre+definicion
        matches = self._greedy_theme_match(taxonomy_a, taxonomy_b)

        # Overlap de subtemas
        subtopics_a = set()
        for t in taxonomy_a:
            for st in t.get("subthemes", []):
                subtopics_a.add(self._normalize_text(st))

        subtopics_b = set()
        for t in taxonomy_b:
            for st in t.get("subthemes", []):
                subtopics_b.add(self._normalize_text(st))

        subtopic_overlap = 0.0
        if subtopics_a or subtopics_b:
            intersection = subtopics_a & subtopics_b
            union = subtopics_a | subtopics_b
            subtopic_overlap = len(intersection) / len(union) if union else 0.0

        logger.info(f"  Jaccard (names): {global_jaccard_names:.3f}")
        logger.info(f"  Jaccard (definitions): {global_jaccard_defs:.3f}")
        logger.info(f"  Matched themes: {len(matches)}")

        return {
            "n_themes_a": len(taxonomy_a),
            "n_themes_b": len(taxonomy_b),
            "jaccard_names": round(global_jaccard_names, 4),
            "jaccard_definitions": round(global_jaccard_defs, 4),
            "subtopic_overlap": round(subtopic_overlap, 4),
            "greedy_matches": matches,
            "n_matched": len(matches),
        }

    def _greedy_theme_match(
        self,
        taxonomy_a: list[dict],
        taxonomy_b: list[dict],
    ) -> list[dict]:
        """
        Pareamiento greedy 1:1 de temas por similitud combinada
        (nombre + definicion).
        """
        # Computar matriz de similitud
        sim_matrix = []
        for i, ta in enumerate(taxonomy_a):
            for j, tb in enumerate(taxonomy_b):
                name_sim = self._text_jaccard(
                    ta.get("theme", ""), tb.get("theme", "")
                )
                def_sim = self._text_jaccard(
                    ta.get("definition", ""), tb.get("definition", "")
                )
                combined = 0.6 * name_sim + 0.4 * def_sim
                sim_matrix.append((i, j, combined, name_sim, def_sim))

        # Ordenar por similitud descendente
        sim_matrix.sort(key=lambda x: x[2], reverse=True)

        used_a = set()
        used_b = set()
        matches = []

        for i, j, combined, name_sim, def_sim in sim_matrix:
            if i in used_a or j in used_b:
                continue
            if combined < 0.05:  # umbral minimo
                break
            used_a.add(i)
            used_b.add(j)
            matches.append({
                "theme_a": taxonomy_a[i].get("theme", ""),
                "theme_b": taxonomy_b[j].get("theme", ""),
                "similarity_name": round(name_sim, 4),
                "similarity_definition": round(def_sim, 4),
                "similarity_combined": round(combined, 4),
            })

        return matches


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def run_triangulation(
    articles: list[dict],
    primary_provider: str,
    primary_model: str,
    secondary_provider: str,
    secondary_model: str,
    phases: Optional[list[str]] = None,
    article_key: str = None,
    max_citations: int = 30,
) -> dict:
    """
    Entry point para triangulacion LLM.

    Args:
        articles: Lista de articulos enriquecidos
        primary_provider: Proveedor del modelo primario
        primary_model: Modelo primario
        secondary_provider: Proveedor del modelo secundario
        secondary_model: Modelo secundario
        phases: Lista de fases a triangular ["4b", "2e"]. None = todas.
        article_key: Clave de articulo especifico (opcional)
        max_citations: Maximo de citas por articulo (Phase 4b)

    Returns:
        dict con resultados de triangulacion y reportes generados.
    """
    if phases is None:
        phases = ["4b", "2e"]

    model_a = ModelConfig(
        provider=primary_provider,
        model=primary_model,
        label=f"{primary_provider}/{primary_model}",
    )
    model_b = ModelConfig(
        provider=secondary_provider,
        model=secondary_model,
        label=f"{secondary_provider}/{secondary_model}",
    )

    triangulator = LLMTriangulator(
        model_a=model_a,
        model_b=model_b,
        articles=articles,
        article_key=article_key,
        max_citations=max_citations,
    )

    results = {
        "model_a": model_a.label,
        "model_b": model_b.label,
        "triangulation_session_id": triangulator.session_id,
    }

    # Phase 4b
    if "4b" in phases:
        try:
            results["phase_4b"] = triangulator.triangulate_phase4b()
        except Exception as e:
            logger.error(f"Phase 4b triangulation failed: {e}")
            results["phase_4b"] = {"error": str(e)}

    # Phase 2e
    if "2e" in phases:
        try:
            results["phase_2e"] = triangulator.triangulate_phase2e()
        except Exception as e:
            logger.error(f"Phase 2e triangulation failed: {e}")
            results["phase_2e"] = {"error": str(e)}

    # Guardar trace log unificado del triangulador
    triangulator.save_trace_log()

    # Guardar resultados raw completos a disco (backup independiente de reportes)
    raw_path = TRIANGULATION_DIR / f"triangulation_results_{triangulator.session_id}.json"
    try:
        # Excluir results_*_full (muy grandes) del archivo raw
        raw_save = {k: v for k, v in results.items()
                    if not k.endswith("_full")}
        # Limpiar tambien results_*_full dentro de phase_2e si existe
        if "phase_2e" in raw_save and isinstance(raw_save["phase_2e"], dict):
            raw_save["phase_2e"] = {
                k: v for k, v in raw_save["phase_2e"].items()
                if not k.endswith("_full")
            }
        with open(raw_path, "w", encoding="utf-8") as f:
            json.dump(raw_save, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"  Raw results saved: {raw_path}")
    except Exception as e:
        logger.error(f"Failed to save raw results: {e}")

    # Generar reportes (Markdown + JSON metricas)
    try:
        from src.triangulation_report import generate_triangulation_report
        report_files = generate_triangulation_report(results)
        results["report_files"] = report_files
        logger.info(f"  Reports generated: {len(report_files)} files")
    except Exception as e:
        logger.error(f"Report generation failed: {e}", exc_info=True)
        results["report_files"] = {"error": str(e)}

    logger.info("Triangulation complete.")
    return results
