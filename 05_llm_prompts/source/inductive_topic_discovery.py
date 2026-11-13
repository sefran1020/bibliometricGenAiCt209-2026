"""
Fase 2e: Descubrimiento Inductivo de Temas desde Abstracts
===========================================================
Analisis inductivo (data-driven) de abstracts para descubrir taxonomias
emergentes sin categorias predefinidas.

PRINCIPIOS METODOLOGICOS:
- Enfoque puramente inductivo: temas emergen de los datos
- Sin categorias ni frameworks predefinidos
- Trazabilidad completa para reproducibilidad
- Cache incremental para recuperacion ante fallos
- Control de alucinaciones con verificacion de evidencia

FASES DEL ANALISIS:
1. Mapeo tematico inductivo (por batches de abstracts)
2. Analisis transversal (relaciones entre temas)
3. Construccion de ejes analiticos

TRAZABILIDAD:
- Cada operacion se registra en log con timestamp
- Checkpoints incrementales por batch
- Configuracion completa guardada para reproducibilidad
- Compatible con materiales complementarios de publicacion

CONTROL DE ALUCINACIONES:
- Verificacion de citas textuales contra abstracts originales
- Grounding score por tema (0-100%)
- Flags de alucinacion cuando evidencia no se verifica
- Reportes de confianza por hallazgo

Basado en metodologia de: analysis-system/src/analisis_v3_inductive.py
Adaptado para integracion con pipeline bibliometrico (articles[])

VERSION: 1.1 (con control de alucinaciones)
"""
from __future__ import annotations

import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("bibliometrico.inductive")

# ---------------------------------------------------------------------------
# Configuracion de directorios
# ---------------------------------------------------------------------------

from config import OUTPUT_DIR

INDUCTIVE_DIR = Path(OUTPUT_DIR) / "inductive"
CACHE_DIR = INDUCTIVE_DIR / ".cache"
LOGS_DIR = INDUCTIVE_DIR / "logs"


def ensure_dirs():
    """Crear directorios necesarios."""
    INDUCTIVE_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(exist_ok=True)
    LOGS_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# Clase principal: InductiveAbstractAnalyzer
# ---------------------------------------------------------------------------

class InductiveAbstractAnalyzer:
    """
    Analizador inductivo de abstracts para descubrimiento tematico.

    Metodologia:
    - Fase 1: Mapeo tematico inductivo (batches de abstracts)
    - Fase 2: Analisis transversal (relaciones entre temas)
    - Fase 3: Construccion de ejes analiticos

    Trazabilidad:
    - Log completo de operaciones
    - Cache incremental por batch
    - Checkpoints por fase
    """

    # Configuracion de tokens
    TOKENS_CONTEXTO_EFECTIVO = 40000
    TOKENS_RESPUESTA_MAX = 8000
    TOKENS_PROMPT_OVERHEAD = 1000
    TEMPERATURA = 0.3

    # Modelos razonadores recomendados por proveedor (para fases 2-3)
    _REASONER_DEFAULTS = {
        "DeepSeek": "deepseek-reasoner",
        "OpenAI": "o3-mini",
        "OpenRouter": "deepseek/deepseek-r1-0528:free",
    }

    def __init__(
        self,
        articles: list[dict],
        provider: str = "auto",
        model: str = None,
        reasoning_model: str = None,
        min_abstract_length: int = 50,
        batch_size: int = None,
        use_cache: bool = True,
    ):
        """
        Inicializar analizador inductivo.

        Args:
            articles: Lista de articulos con campo 'abstract'
            provider: Proveedor LLM ('auto', 'deepseek', 'openai', 'openrouter', ...)
            model: Modelo para Fase 1 - extraccion (no razonador recomendado)
            reasoning_model: Modelo para Fases 2-3 - sintesis (razonador recomendado).
                             None = auto-seleccionar razonador del mismo proveedor.
                             "same" = usar el mismo modelo para todo.
            min_abstract_length: Longitud minima de abstract para incluir
            batch_size: Tamano de batch (None = calcular automaticamente)
            use_cache: Usar cache incremental
        """
        ensure_dirs()

        self.articles = articles
        self.min_abstract_length = min_abstract_length
        self.use_cache = use_cache

        # Filtrar articulos con abstracts validos
        self.valid_articles = self._filter_valid_abstracts()

        # Configurar proveedor LLM
        self.provider = None
        self.model = None
        self.base_url = None
        self.api_key_var = None
        self.client = None
        self._sdk = "openai"
        self._configure_provider(provider, model)

        # Modelo razonador para fases 2-3
        if reasoning_model == "same":
            self.reasoning_model = self.model
        elif reasoning_model:
            self.reasoning_model = reasoning_model
        else:
            self.reasoning_model = self._REASONER_DEFAULTS.get(
                self.provider, self.model
            )

        # Inicializar tokenizer
        self.tokenizer = self._init_tokenizer()

        # Calcular batch size
        self.batch_size = batch_size or self._calculate_batch_size()

        # Almacenamiento de resultados
        self.results_phase1 = {}
        self.results_phase2 = {}
        self.results_phase3 = {}

        # Trazabilidad
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.trace_log = {
            'session_id': self.session_id,
            'started_at': datetime.now().isoformat(),
            'config': {
                'total_articles': len(articles),
                'valid_articles': len(self.valid_articles),
                'min_abstract_length': min_abstract_length,
                'batch_size': self.batch_size,
                'provider': self.provider,
                'model_extraction': self.model,
                'model_reasoning': self.reasoning_model,
                'use_cache': use_cache,
            },
            'operations': [],
        }

        logger.info("=" * 60)
        logger.info("INDUCTIVE ABSTRACT ANALYZER v1.1")
        logger.info("=" * 60)
        logger.info(f"  Total articles: {len(articles)}")
        logger.info(f"  Valid abstracts: {len(self.valid_articles)}")
        logger.info(f"  Batch size: {self.batch_size}")
        logger.info(f"  Provider: {self.provider}")
        logger.info(f"  Model (Phase 1 extraction): {self.model}")
        logger.info(f"  Model (Phase 2-3 reasoning): {self.reasoning_model}")
        logger.info(f"  Session ID: {self.session_id}")

    def _filter_valid_abstracts(self) -> list[dict]:
        """Filtrar articulos con abstracts validos e integrar info de calidad."""
        valid = []
        quality_stats = {'high': 0, 'medium': 0, 'low': 0, 'no_quality_data': 0}

        for i, article in enumerate(self.articles):
            abstract = article.get('abstract', '')
            if abstract and abstract != 'nan' and len(str(abstract)) >= self.min_abstract_length:
                # Agregar indice para trazabilidad
                article['_inductive_idx'] = i

                # Integrar información de calidad si existe
                quality = article.get('abstract_quality', {})
                quality_level = quality.get('overall_quality', 'unknown')
                article['_quality_level'] = quality_level
                article['_quality_score'] = quality.get('overall_score', None)
                article['_quality_flags'] = quality.get('quality_flags', [])

                if quality_level in quality_stats:
                    quality_stats[quality_level] += 1
                else:
                    quality_stats['no_quality_data'] += 1

                valid.append(article)

        self._quality_stats = quality_stats
        logger.info(f"  Filtered: {len(valid)}/{len(self.articles)} valid abstracts")
        logger.info(f"  Quality breakdown: {quality_stats}")
        return valid

    def _configure_provider(self, provider: str, model: str = None):
        """
        Configurar proveedor LLM con auto-deteccion.

        Proveedores soportados (agnostico):
        - deepseek: DeepSeek API (incluye deepseek-reasoner)
        - openai: OpenAI API (incluye o1, o3, gpt-4o)
        - openrouter: OpenRouter (acceso a multiples modelos)
        - anthropic: Anthropic Claude (SDK nativo)
        - qwen: Qwen via DashScope (compatible OpenAI)
        - ollama: Modelos locales via Ollama
        - together: Together AI
        - groq: Groq (inferencia rapida)
        - custom: Cualquier API compatible con OpenAI
        """

        # Auto-detectar si no se especifica
        if provider == "auto" or provider is None:
            if os.getenv("DEEPSEEK_API_KEY"):
                provider = "deepseek"
            elif os.getenv("OPENROUTER_API_KEY"):
                provider = "openrouter"
            elif os.getenv("OPENAI_API_KEY"):
                provider = "openai"
            elif os.getenv("ANTHROPIC_API_KEY"):
                provider = "anthropic"
            elif os.getenv("DASHSCOPE_API_KEY") or os.getenv("QWEN_API_KEY"):
                provider = "qwen"
            elif os.getenv("OLLAMA_BASE_URL") or os.getenv("OLLAMA_HOST"):
                provider = "ollama"
            else:
                raise ValueError(
                    "No API key found. Set one of: DEEPSEEK_API_KEY, OPENROUTER_API_KEY, "
                    "OPENAI_API_KEY, ANTHROPIC_API_KEY, DASHSCOPE_API_KEY, or OLLAMA_BASE_URL"
                )

        provider = provider.lower()

        # Configuracion de proveedores conocidos
        PROVIDER_CONFIG = {
            "deepseek": {
                "name": "DeepSeek",
                "api_key_var": "DEEPSEEK_API_KEY",
                "base_url": "https://api.deepseek.com",
                "default_model": "deepseek-reasoner",
                "sdk": "openai",
            },
            "openrouter": {
                "name": "OpenRouter",
                "api_key_var": "OPENROUTER_API_KEY",
                "base_url": "https://openrouter.ai/api/v1",
                "default_model": "qwen/qwen3-235b-a22b-2507",
                "sdk": "openai",
            },
            "openai": {
                "name": "OpenAI",
                "api_key_var": "OPENAI_API_KEY",
                "base_url": None,
                "default_model": "gpt-4o",
                "sdk": "openai",
            },
            "anthropic": {
                "name": "Anthropic",
                "api_key_var": "ANTHROPIC_API_KEY",
                "base_url": None,
                "default_model": "claude-sonnet-4-20250514",
                "sdk": "anthropic",
            },
            "qwen": {
                "name": "Qwen",
                "api_key_var": "DASHSCOPE_API_KEY",
                "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
                "default_model": "qwen-plus",
                "sdk": "openai",
            },
            "ollama": {
                "name": "Ollama",
                "api_key_var": None,
                "base_url": os.getenv("OLLAMA_BASE_URL", os.getenv("OLLAMA_HOST", "http://localhost:11434")) + "/v1",
                "default_model": "llama3.1:8b",
                "sdk": "openai",
            },
            "together": {
                "name": "Together",
                "api_key_var": "TOGETHER_API_KEY",
                "base_url": "https://api.together.xyz/v1",
                "default_model": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
                "sdk": "openai",
            },
            "groq": {
                "name": "Groq",
                "api_key_var": "GROQ_API_KEY",
                "base_url": "https://api.groq.com/openai/v1",
                "default_model": "llama-3.1-70b-versatile",
                "sdk": "openai",
            },
        }

        # Soporte para proveedor personalizado via variables de entorno
        if provider == "custom":
            self.provider = os.getenv("CUSTOM_LLM_PROVIDER_NAME", "Custom")
            self.api_key_var = "CUSTOM_LLM_API_KEY"
            self.base_url = os.getenv("CUSTOM_LLM_BASE_URL")
            self.model = model or os.getenv("CUSTOM_LLM_MODEL", "gpt-4")
            self._sdk = "openai"
            if not self.base_url:
                raise ValueError("CUSTOM_LLM_BASE_URL required for custom provider")

        elif provider in PROVIDER_CONFIG:
            config = PROVIDER_CONFIG[provider]
            self.provider = config["name"]
            self.api_key_var = config["api_key_var"]
            self.base_url = config["base_url"]
            self.model = model or config["default_model"]
            self._sdk = config["sdk"]

        else:
            raise ValueError(
                f"Unsupported provider: {provider}. "
                f"Supported: {list(PROVIDER_CONFIG.keys())} or 'custom'"
            )

        # Qwen permite DASHSCOPE_API_KEY o QWEN_API_KEY
        if provider == "qwen" and not os.getenv("DASHSCOPE_API_KEY"):
            self.api_key_var = "QWEN_API_KEY"

        # Verificar API key (excepto para Ollama que no la requiere)
        api_key = None
        if self.api_key_var:
            api_key = os.getenv(self.api_key_var)
            if not api_key:
                raise ValueError(f"{self.api_key_var} not found in environment")
        elif self.provider != "Ollama":
            raise ValueError(f"API key configuration missing for {self.provider}")

        # Inicializar cliente segun SDK
        if self._sdk == "anthropic":
            self._init_anthropic_client(api_key)
        else:
            self._init_openai_client(api_key)

    def _init_anthropic_client(self, api_key: str):
        """Inicializar cliente nativo de Anthropic."""
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
            logger.debug(f"  Anthropic client initialized (model: {self.model})")
        except ImportError:
            raise ImportError(
                "anthropic package required for Claude: pip install anthropic"
            )

    def _init_openai_client(self, api_key: str = None):
        """Inicializar cliente OpenAI-compatible."""
        try:
            from openai import OpenAI

            client_kwargs = {}

            if api_key:
                client_kwargs["api_key"] = api_key
            elif self.provider == "Ollama":
                client_kwargs["api_key"] = "ollama"

            if self.base_url:
                client_kwargs["base_url"] = self.base_url

            if self.provider == "OpenRouter":
                client_kwargs["default_headers"] = {
                    "HTTP-Referer": "https://github.com/bibliometric-analysis",
                    "X-Title": "Inductive Abstract Analyzer"
                }

            self.client = OpenAI(**client_kwargs)
            logger.debug(f"  OpenAI-compatible client initialized for {self.provider} (model: {self.model})")

        except ImportError:
            raise ImportError("openai package required: pip install openai")

    def _init_tokenizer(self):
        """Inicializar tokenizer para calcular batch size."""
        try:
            import tiktoken
            try:
                return tiktoken.encoding_for_model("gpt-4")
            except Exception:
                return tiktoken.get_encoding("cl100k_base")
        except ImportError:
            logger.warning("tiktoken not installed, using approximate token count")
            return None

    def _count_tokens(self, text: str) -> int:
        """Contar tokens en texto."""
        if self.tokenizer:
            return len(self.tokenizer.encode(text))
        # Aproximacion: ~4 caracteres por token
        return len(text) // 4

    def _calculate_batch_size(self) -> int:
        """Calcular batch size optimo basado en tokens."""
        if not self.valid_articles:
            return 10

        # Muestrear abstracts para estimar tokens
        sample_size = min(20, len(self.valid_articles))
        sample = self.valid_articles[:sample_size]

        tokens_per_abstract = []
        for article in sample:
            abstract = str(article.get('abstract', ''))
            title = str(article.get('title', ''))
            text = f"Title: {title}\nAbstract: {abstract}"
            tokens_per_abstract.append(self._count_tokens(text))

        if not tokens_per_abstract:
            return 10

        # Usar percentil 95 para ser conservador
        import statistics
        avg_tokens = statistics.mean(tokens_per_abstract)

        tokens_available = (
            self.TOKENS_CONTEXTO_EFECTIVO
            - self.TOKENS_PROMPT_OVERHEAD
            - 500  # Margen de seguridad
        )

        batch_size = int(tokens_available / max(avg_tokens, 100))
        batch_size = max(5, min(batch_size, 30))  # Entre 5 y 30

        logger.info(f"  Calculated batch size: {batch_size} (avg {avg_tokens:.0f} tokens/abstract)")
        return batch_size

    # =========================================================================
    # CACHE INCREMENTAL
    # =========================================================================

    def _get_cache_path(self, phase: str, batch_num: int = None) -> Path:
        """Obtener ruta de cache."""
        if batch_num is not None:
            return CACHE_DIR / f"{self.session_id}_phase{phase}_batch{batch_num}.json"
        return CACHE_DIR / f"{self.session_id}_phase{phase}_complete.json"

    def _save_cache(self, phase: str, data: dict, batch_num: int = None):
        """Guardar cache incremental."""
        cache_path = self._get_cache_path(phase, batch_num)
        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump({
                'session_id': self.session_id,
                'phase': phase,
                'batch': batch_num,
                'timestamp': datetime.now().isoformat(),
                'data': data,
            }, f, indent=2, ensure_ascii=False)
        logger.debug(f"  Cache saved: {cache_path.name}")

    def _load_cache(self, phase: str, batch_num: int = None) -> Optional[dict]:
        """Cargar cache si existe."""
        cache_path = self._get_cache_path(phase, batch_num)
        if cache_path.exists():
            with open(cache_path, 'r', encoding='utf-8') as f:
                cached = json.load(f)
                logger.debug(f"  Cache loaded: {cache_path.name}")
                return cached.get('data')
        return None

    # =========================================================================
    # TRAZABILIDAD
    # =========================================================================

    def _log_operation(self, operation: str, details: dict):
        """Registrar operacion para trazabilidad."""
        self.trace_log['operations'].append({
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'details': details,
        })

    # =========================================================================
    # CONTROL DE ALUCINACIONES
    # =========================================================================

    def _normalize_text(self, text: str) -> str:
        """Normalizar texto para comparacion flexible."""
        import re
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _find_quote_in_text(self, quote: str, text: str, threshold: float = 0.75) -> tuple[bool, float, str]:
        """
        Verificar si una cita existe en el texto original.

        Args:
            quote: Cita a verificar
            text: Texto original (abstract)
            threshold: Umbral de similitud (0-1), default 0.75

        Returns:
            tuple: (encontrada, score de similitud, nivel de confianza)
            Niveles de confianza:
                - verified_exact: score >= 0.90
                - verified_approximate: score >= 0.75
                - warning_paraphrase: score >= 0.60
                - hallucination_flag: score < 0.60
        """
        if not quote or not text:
            return False, 0.0, 'hallucination_flag'

        quote_norm = self._normalize_text(quote)
        text_norm = self._normalize_text(text)

        # Busqueda exacta primero
        if quote_norm in text_norm:
            return True, 1.0, 'verified_exact'

        # Busqueda por fragmentos (ventana deslizante)
        quote_words = quote_norm.split()
        if len(quote_words) < 3:
            found = quote_norm in text_norm
            if found:
                return True, 1.0, 'verified_exact'
            return False, 0.0, 'hallucination_flag'

        # Calcular mejor coincidencia con ventana deslizante
        text_words = text_norm.split()
        window_size = len(quote_words)
        best_score = 0.0

        for i in range(len(text_words) - window_size + 1):
            window = text_words[i:i + window_size]
            matches = sum(1 for qw, tw in zip(quote_words, window) if qw == tw)
            score = matches / len(quote_words)
            best_score = max(best_score, score)

        # Verificar n-gramas si ventana no fue suficiente
        if best_score < threshold:
            # Buscar secuencias de 4+ palabras consecutivas
            for n in range(min(6, len(quote_words)), 3, -1):
                for i in range(len(quote_words) - n + 1):
                    ngram = ' '.join(quote_words[i:i + n])
                    if ngram in text_norm:
                        best_score = max(best_score, n / len(quote_words))
                        break

        # Clasificar nivel de confianza
        if best_score >= 0.90:
            confidence = 'verified_exact'
        elif best_score >= 0.75:
            confidence = 'verified_approximate'
        elif best_score >= 0.60:
            confidence = 'warning_paraphrase'
        else:
            confidence = 'hallucination_flag'

        return best_score >= threshold, best_score, confidence

    def _verify_theme_evidence(
        self,
        theme: dict,
        batch_articles: list[dict],
    ) -> dict:
        """
        Verificar evidencia de un tema contra los abstracts originales.

        Args:
            theme: Tema con evidence y articles
            batch_articles: Articulos del batch actual

        Returns:
            dict con verificacion de evidencia
        """
        verification = {
            'theme_name': theme.get('name', 'Unknown'),
            'evidence_verified': [],
            'evidence_unverified': [],
            'articles_verified': [],
            'articles_unverified': [],
            'grounding_score': 0.0,
            'hallucination_flags': [],
        }

        # Crear lookup de articulos por key
        articles_by_key = {}
        for article in batch_articles:
            key = article.get('key', '')
            articles_by_key[key] = article
            # Tambien indexar por variantes del key
            if key:
                articles_by_key[key.lower()] = article
                # Extraer autor+año si es formato AuthorYear
                import re
                match = re.match(r'([a-zA-Z]+)(\d{4})', key)
                if match:
                    articles_by_key[f"{match.group(1).lower()}{match.group(2)}"] = article

        # Concatenar todos los abstracts para busqueda global
        all_text = ' '.join(
            str(a.get('abstract', '')) + ' ' + str(a.get('title', ''))
            for a in batch_articles
        )

        # Verificar cada cita de evidencia
        evidence_list = theme.get('evidence', [])
        if isinstance(evidence_list, str):
            evidence_list = [evidence_list]

        verified_count = 0
        for quote in evidence_list:
            if not quote:
                continue

            found, score, confidence = self._find_quote_in_text(quote, all_text)

            if found:
                verification['evidence_verified'].append({
                    'quote': quote,
                    'score': round(score, 2),
                    'confidence': confidence,
                })
                verified_count += 1
            elif confidence == 'warning_paraphrase':
                # Score entre 0.60 y 0.75: parafraseo detectado, no cuenta como verificado
                verification['evidence_unverified'].append({
                    'quote': quote,
                    'score': round(score, 2),
                    'confidence': confidence,
                })
                verification['hallucination_flags'].append(
                    f"Paraphrase detected (score={score:.2f}), not verbatim: '{quote[:50]}...'"
                )
            else:
                verification['evidence_unverified'].append({
                    'quote': quote,
                    'score': round(score, 2),
                    'confidence': confidence,
                })
                verification['hallucination_flags'].append(
                    f"Quote not found in source texts (score={score:.2f}): '{quote[:50]}...'"
                )

        # Verificar articulos citados
        cited_articles = theme.get('articles', [])
        if isinstance(cited_articles, str):
            cited_articles = [cited_articles]

        for article_key in cited_articles:
            if not article_key:
                continue

            # Buscar articulo por key (flexible)
            found_article = None
            for lookup_key in [article_key, article_key.lower()]:
                if lookup_key in articles_by_key:
                    found_article = articles_by_key[lookup_key]
                    break

            if found_article:
                verification['articles_verified'].append(article_key)
            else:
                verification['articles_unverified'].append(article_key)
                verification['hallucination_flags'].append(
                    f"Article key not found in batch: '{article_key}'"
                )

        # Calcular grounding scores separados
        quote_score = verified_count / len(evidence_list) if evidence_list else 1.0
        article_score = (
            len(verification['articles_verified']) / len(cited_articles)
            if cited_articles else 1.0
        )

        # Score combinado con peso mayor a quotes (son más difíciles de verificar)
        verification['grounding_score'] = round(0.7 * quote_score + 0.3 * article_score, 2)
        verification['quote_grounding'] = round(quote_score, 2)
        verification['article_grounding'] = round(article_score, 2)

        return verification

    def _verify_batch_results(
        self,
        batch_result: dict,
        batch_articles: list[dict],
    ) -> dict:
        """
        Verificar resultados de un batch contra los abstracts originales.

        Args:
            batch_result: Resultado del LLM para el batch
            batch_articles: Articulos del batch

        Returns:
            batch_result con informacion de verificacion agregada
        """
        themes = batch_result.get('themes', [])
        if not themes:
            return batch_result

        verification_results = []
        total_grounding = 0.0
        hallucination_count = 0

        for theme in themes:
            verification = self._verify_theme_evidence(theme, batch_articles)
            verification_results.append(verification)
            total_grounding += verification['grounding_score']
            hallucination_count += len(verification['hallucination_flags'])

            # Agregar verificacion al tema
            theme['_verification'] = {
                'grounding_score': verification['grounding_score'],
                'n_hallucination_flags': len(verification['hallucination_flags']),
                'verified': verification['grounding_score'] >= 0.5,
            }

        # Agregar resumen de verificacion al batch
        batch_result['_hallucination_control'] = {
            'total_themes': len(themes),
            'avg_grounding_score': round(total_grounding / len(themes), 2) if themes else 0.0,
            'total_hallucination_flags': hallucination_count,
            'verification_details': verification_results,
        }

        # Log advertencias
        if hallucination_count > 0:
            logger.warning(
                f"    Hallucination control: {hallucination_count} flags, "
                f"avg grounding: {batch_result['_hallucination_control']['avg_grounding_score']}"
            )

        return batch_result

    def _verify_theme_references(self, result: dict, phase: str) -> dict:
        """
        Verificar que los temas referenciados existan en la taxonomia de Fase 1.

        Args:
            result: Resultado de Fase 2 o 3
            phase: '2' o '3'

        Returns:
            result con informacion de verificacion agregada
        """
        # Obtener temas validos de Fase 1
        taxonomy = self.results_phase1.get('synthesis', {}).get('taxonomy', [])
        valid_themes = set()
        for theme in taxonomy:
            theme_name = theme.get('theme', '').lower().strip()
            if theme_name:
                valid_themes.add(theme_name)
            # Agregar subthemes tambien
            for subtheme in theme.get('subthemes', []):
                if subtheme:
                    valid_themes.add(subtheme.lower().strip())

        invalid_refs = []
        valid_refs = []

        def check_theme_ref(ref: str) -> bool:
            """Verificar si una referencia a tema es valida."""
            if not ref:
                return True  # Vacio es OK
            ref_lower = ref.lower().strip()
            # Busqueda exacta primero
            if ref_lower in valid_themes:
                return True
            # Busqueda parcial (el tema podria estar abreviado)
            for valid_theme in valid_themes:
                if ref_lower in valid_theme or valid_theme in ref_lower:
                    return True
            return False

        # Verificar dependiendo de la fase
        if phase == '2':
            # Verificar relationships
            for rel in result.get('key_relationships', []):
                for key in ['theme_a', 'theme_b']:
                    ref = rel.get(key, '')
                    if check_theme_ref(ref):
                        valid_refs.append(ref)
                    else:
                        invalid_refs.append(f"Relationship: {ref}")

            # Verificar axes
            for axis in result.get('analytical_axes', []):
                axis_name = axis.get('axis', '')
                # Los ejes son construcciones nuevas, no necesitan verificacion exacta

        elif phase == '3':
            # Verificar frameworks
            for fw in result.get('frameworks', []):
                for obj in fw.get('specific_objectives', []):
                    for theme_ref in obj.get('key_themes', []):
                        if check_theme_ref(theme_ref):
                            valid_refs.append(theme_ref)
                        else:
                            invalid_refs.append(f"Framework theme: {theme_ref}")

        # Agregar verificacion al resultado
        result['_theme_reference_check'] = {
            'valid_references': len(valid_refs),
            'invalid_references': len(invalid_refs),
            'invalid_details': invalid_refs[:10],  # Limitar a 10
            'grounded': len(invalid_refs) == 0,
        }

        if invalid_refs:
            logger.warning(
                f"  Phase {phase}: {len(invalid_refs)} theme references not found in taxonomy"
            )

        return result

    def _text_overlap(self, text_a: str, text_b: str) -> float:
        """Calcular overlap de palabras entre dos textos (Jaccard-like)."""
        words_a = set(self._normalize_text(text_a).split())
        words_b = set(self._normalize_text(text_b).split())
        if not words_a or not words_b:
            return 0.0
        intersection = words_a & words_b
        union = words_a | words_b
        return len(intersection) / len(union)

    def _verify_synthesis(self, synthesis: dict, batch_results: list[dict]) -> dict:
        """Verificar síntesis contra datos originales."""
        taxonomy = synthesis.get('taxonomy', [])

        # Recopilar todos los temas originales por batch
        original_themes = []
        for batch in batch_results:
            original_themes.extend(batch.get('themes', []))
        original_names = [t.get('name', '').lower() for t in original_themes]

        verification = []
        for theme in taxonomy:
            theme_name = theme.get('theme', '').lower()
            n_studies = theme.get('n_studies_approx', 0)

            # Verificar que el nombre tiene relación con temas originales
            name_grounded = any(
                self._text_overlap(theme_name, orig) > 0.3
                for orig in original_names
            ) if original_names else False

            # Verificar n_studies no inflado
            # n_studies puede ser int, float, o string con rango como "10-15"
            n_valid = True
            if isinstance(n_studies, (int, float)):
                n_valid = n_studies <= len(self.valid_articles)
            elif isinstance(n_studies, str):
                import re
                numbers = re.findall(r'\d+', str(n_studies))
                if numbers:
                    max_n = max(int(n) for n in numbers)
                    n_valid = max_n <= len(self.valid_articles)

            verification.append({
                'theme': theme.get('theme'),
                'name_grounded': name_grounded,
                'n_studies_valid': n_valid,
            })

        synthesis['_synthesis_verification'] = {
            'themes_verified': sum(1 for v in verification if v['name_grounded']),
            'total_themes': len(taxonomy),
            'n_studies_all_valid': all(v['n_studies_valid'] for v in verification),
            'details': verification,
        }

        n_verified = synthesis['_synthesis_verification']['themes_verified']
        logger.info(
            f"  Synthesis verification: {n_verified}/{len(taxonomy)} theme names grounded, "
            f"n_studies valid: {synthesis['_synthesis_verification']['n_studies_all_valid']}"
        )

        return synthesis

    def _save_trace_log(self):
        """Guardar log de trazabilidad."""
        self.trace_log['completed_at'] = datetime.now().isoformat()
        log_path = LOGS_DIR / f"trace_{self.session_id}.json"
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(self.trace_log, f, indent=2, ensure_ascii=False)
        logger.info(f"  Trace log saved: {log_path}")

    # =========================================================================
    # LLAMADAS LLM
    # =========================================================================

    def _is_reasoning_model(self) -> bool:
        """Detectar si el modelo es de razonamiento (ajusta parametros)."""
        m = self.model.lower()
        return any([
            m.startswith('o1'),
            m.startswith('o3'),
            m.startswith('o4'),
            'reasoner' in m,
            'qwq' in m,
            'qwen3' in m,             # Qwen3 tiene modo thinking
            'thinking' in m,
            'deepthink' in m,
            'r1' in m and 'deepseek' in m,
        ])

    def _is_extended_thinking_claude(self) -> bool:
        """Detectar si el modelo Claude soporta extended thinking."""
        m = self.model.lower()
        return self._sdk == "anthropic" and any([
            'claude-3-7' in m,
            'claude-sonnet-4' in m,
            'claude-opus-4' in m,
        ])

    def _call_llm(self, prompt: str, max_tokens: int = None) -> str:
        """Llamar al LLM con manejo de errores (multi-SDK)."""
        max_tokens = max_tokens or self.TOKENS_RESPUESTA_MAX

        system_msg = (
            "You are an expert in INDUCTIVE qualitative analysis. "
            "You discover themes from data without predefined categories. "
            "Respond ONLY in valid JSON format."
        )

        if self._sdk == "anthropic":
            return self._call_anthropic(prompt, system_msg, max_tokens)
        else:
            return self._call_openai_compat(prompt, system_msg, max_tokens)

    def _call_anthropic(self, prompt: str, system_msg: str, max_tokens: int) -> str:
        """Llamar a la API de Anthropic con SDK nativo."""
        try:
            params = {
                "model": self.model,
                "max_tokens": max_tokens,
                "system": system_msg,
                "messages": [{"role": "user", "content": prompt}],
            }

            # Extended thinking para modelos que lo soportan
            if self._is_extended_thinking_claude():
                params["temperature"] = 1  # requerido por extended thinking
                params["thinking"] = {
                    "type": "enabled",
                    "budget_tokens": min(10000, max_tokens),
                }
            else:
                params["temperature"] = self.TEMPERATURA

            response = self.client.messages.create(**params)

            # Extraer texto de los content blocks
            text_parts = []
            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
            return "\n".join(text_parts)

        except Exception as e:
            raise Exception(f"Anthropic call failed: {str(e)}")

    def _call_openai_compat(self, prompt: str, system_msg: str, max_tokens: int) -> str:
        """Llamar a API compatible con OpenAI."""
        is_reasoning = self._is_reasoning_model()

        try:
            params = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": prompt},
                ],
            }

            if not is_reasoning:
                params["temperature"] = self.TEMPERATURA

            if is_reasoning:
                params["max_completion_tokens"] = max_tokens
            else:
                params["max_tokens"] = max_tokens

            response = self.client.chat.completions.create(**params)
            content = response.choices[0].message.content

            # Algunos modelos razonadores devuelven el razonamiento
            # en reasoning_content; el JSON final esta en content
            return content

        except Exception as e:
            raise Exception(f"LLM call failed ({self.provider}): {str(e)}")

    def _extract_json(self, response: str) -> dict:
        """Extraer JSON de respuesta del LLM."""
        try:
            # Intentar extraer de bloques de codigo
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                json_text = response[start:end].strip()
            elif "```" in response:
                start = response.find("```") + 3
                end = response.find("```", start)
                json_text = response[start:end].strip()
            else:
                json_text = response.strip()

            return json.loads(json_text)

        except json.JSONDecodeError:
            return {'raw_response': response}

    # =========================================================================
    # FASE 1: MAPEO TEMATICO INDUCTIVO
    # =========================================================================

    def phase1_inductive_mapping(self) -> dict:
        """
        Fase 1: Descubrimiento inductivo de temas desde abstracts.

        Procesa abstracts en batches y extrae temas emergentes
        sin categorias predefinidas.
        """
        logger.info("=" * 60)
        logger.info("PHASE 1: Inductive Thematic Mapping")
        logger.info("=" * 60)

        n_batches = (len(self.valid_articles) + self.batch_size - 1) // self.batch_size
        logger.info(f"  Processing {len(self.valid_articles)} abstracts in {n_batches} batches")

        batch_results = []

        for i in range(n_batches):
            start = i * self.batch_size
            end = min((i + 1) * self.batch_size, len(self.valid_articles))
            batch = self.valid_articles[start:end]

            logger.info(f"  Batch {i+1}/{n_batches} (articles {start+1}-{end})...")

            # Verificar cache
            if self.use_cache:
                cached = self._load_cache('1', i+1)
                if cached:
                    batch_results.append(cached)
                    logger.info(f"    Loaded from cache")
                    continue

            # Preparar texto del batch
            batch_text = self._prepare_batch_text(batch)

            # Extraer keys validas de este batch
            batch_keys = [a.get('key', f"Article-{a.get('_inductive_idx', '?')}") for a in batch]

            # Construir prompt inductivo
            prompt = self._build_phase1_prompt(batch_text, i+1, n_batches, valid_keys=batch_keys)

            try:
                response = self._call_llm(prompt)
                result = self._extract_json(response)

                # CONTROL DE ALUCINACIONES: Verificar evidencia
                result = self._verify_batch_results(result, batch)

                batch_results.append(result)

                n_themes = len(result.get('themes', []))
                hallucination_info = result.get('_hallucination_control', {})
                grounding = hallucination_info.get('avg_grounding_score', 0)
                n_flags = hallucination_info.get('total_hallucination_flags', 0)

                logger.info(f"    Found {n_themes} themes (grounding: {grounding:.0%}, flags: {n_flags})")

                # Guardar cache
                self._save_cache('1', result, i+1)

                # Log operacion con info de alucinaciones
                self._log_operation('phase1_batch', {
                    'batch': i+1,
                    'n_articles': len(batch),
                    'n_themes': n_themes,
                    'grounding_score': grounding,
                    'hallucination_flags': n_flags,
                })

            except Exception as e:
                logger.error(f"    Error: {e}")
                self._log_operation('phase1_error', {
                    'batch': i+1,
                    'error': str(e),
                })
                raise

            time.sleep(0.5)  # Rate limiting

        # Sintetizar todos los batches
        logger.info("  Synthesizing batches...")
        synthesis = self._synthesize_phase1(batch_results)

        # Verificar síntesis contra datos originales
        synthesis = self._verify_synthesis(synthesis, batch_results)

        # Calcular estadisticas de control de alucinaciones
        total_grounding = 0.0
        total_flags = 0
        batches_with_control = 0

        for batch_result in batch_results:
            control = batch_result.get('_hallucination_control', {})
            if control:
                total_grounding += control.get('avg_grounding_score', 0)
                total_flags += control.get('total_hallucination_flags', 0)
                batches_with_control += 1

        hallucination_summary = {
            'avg_grounding_score': round(total_grounding / batches_with_control, 2) if batches_with_control else 0,
            'total_hallucination_flags': total_flags,
            'batches_verified': batches_with_control,
            'verification_status': 'verified' if total_flags == 0 else ('warnings' if total_flags < 10 else 'review_needed'),
        }

        self.results_phase1 = {
            'n_batches': n_batches,
            'n_articles': len(self.valid_articles),
            'batch_results': batch_results,
            'synthesis': synthesis,
            'hallucination_control': hallucination_summary,
        }

        # Guardar cache completo
        self._save_cache('1', self.results_phase1)

        self._log_operation('phase1_complete', {
            'n_batches': n_batches,
            'n_themes_final': len(synthesis.get('taxonomy', [])),
            'avg_grounding_score': hallucination_summary['avg_grounding_score'],
            'total_hallucination_flags': total_flags,
        })

        logger.info(f"  Hallucination control: grounding={hallucination_summary['avg_grounding_score']:.0%}, "
                    f"flags={total_flags}, status={hallucination_summary['verification_status']}")

        logger.info("  Phase 1 complete")
        return self.results_phase1

    def _prepare_batch_text(self, batch: list[dict]) -> str:
        """Preparar texto formateado del batch con indicadores de calidad."""
        texts = []
        for article in batch:
            idx = article.get('_inductive_idx', 'N/A')
            title = article.get('title', 'No title')
            abstract = article.get('abstract', '')
            key = article.get('key', f'Article-{idx}')

            # Agregar advertencia de calidad si hay flags
            quality_flags = article.get('_quality_flags', [])
            quality_note = ""
            if quality_flags:
                flags_str = ", ".join(quality_flags)
                quality_note = f"\n[QUALITY NOTE: This abstract has issues: {flags_str}. Extract only what is EXPLICITLY stated.]"

            texts.append(f"[{key}]\nTitle: {title}\nAbstract: {abstract}{quality_note}")
        return "\n\n---\n\n".join(texts)

    def _build_phase1_prompt(self, batch_text: str, batch_num: int, total_batches: int,
                              valid_keys: list[str] = None) -> str:
        """Construir prompt inductivo para Fase 1 con control de alucinaciones."""
        # Lista explicita de keys validas para este batch
        keys_list = ", ".join(valid_keys) if valid_keys else "(see brackets in abstracts)"

        return f"""You are analyzing abstracts from a systematic literature review using INDUCTIVE thematic analysis.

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
{{
  "themes": [
    {{
      "name": "Theme name from data terminology",
      "definition": "Definition based on observed patterns",
      "evidence": ["[Key1] exact quote from abstract", "[Key2] exact quote from abstract"],
      "articles": ["Key1", "Key2"],
      "frequency": "High/Medium/Low",
      "confidence": "high/medium/uncertain",
      "related_concepts": ["Concept A", "Concept B"]
    }}
  ],
  "meta_observations": "Methodological notes, ambiguities, unexpected patterns",
  "grounding_notes": "Any limitations in evidence or uncertain attributions"
}}"""

    def _synthesize_phase1(self, batch_results: list[dict]) -> dict:
        """Sintetizar resultados de todos los batches."""

        # Consolidar todos los temas
        all_themes = []
        for batch in batch_results:
            if 'themes' in batch:
                all_themes.extend(batch['themes'])

        if not all_themes:
            return {'error': 'No themes found'}

        # Preparar resumen para sintesis
        themes_summary = json.dumps(all_themes, indent=2, ensure_ascii=False)[:12000]

        prompt = f"""You are consolidating INDUCTIVE thematic analysis results from {len(batch_results)} batches.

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
{{
  "taxonomy": [
    {{
      "theme": "Consolidated theme name",
      "n_studies_approx": "Number or range",
      "robustness": "High/Medium/Low",
      "subthemes": ["Subtheme 1", "Subtheme 2"],
      "definition": "Integrated definition from all batches"
    }}
  ],
  "statistics": {{
    "total_main_themes": 0,
    "total_subthemes": 0,
    "robust_themes": 0
  }},
  "dominant_pattern": "Most recurrent pattern across abstracts",
  "notable_gaps": "Areas with limited coverage or contradictions"
}}"""

        try:
            response = self._call_llm(prompt, max_tokens=6000)
            return self._extract_json(response)
        except Exception as e:
            logger.error(f"Synthesis error: {e}")
            return {'error': str(e)}

    # =========================================================================
    # FASE 2: ANALISIS TRANSVERSAL
    # =========================================================================

    def phase2_cross_analysis(self) -> dict:
        """
        Fase 2: Analisis transversal de relaciones entre temas.
        """
        logger.info("=" * 60)
        logger.info("PHASE 2: Cross-Thematic Analysis")
        logger.info("=" * 60)

        if not self.results_phase1:
            raise ValueError("Must run phase1 first")

        # Preparar sintesis de Fase 1
        synthesis = self.results_phase1.get('synthesis', {})
        taxonomy_data = synthesis.get('taxonomy', [])
        taxonomy = json.dumps(taxonomy_data, indent=2, ensure_ascii=False)

        # Extraer lista cerrada de nombres de temas validos
        valid_themes = [t.get('theme', '') for t in taxonomy_data if t.get('theme')]
        valid_subthemes = []
        for t in taxonomy_data:
            for st in t.get('subthemes', []):
                if isinstance(st, str):
                    valid_subthemes.append(st)
        themes_whitelist = ", ".join(f'"{t}"' for t in valid_themes)
        subthemes_list = ", ".join(f'"{s}"' for s in valid_subthemes) if valid_subthemes else "(none)"

        prompt = f"""You are analyzing relationships between themes from an INDUCTIVE systematic review.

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
{{
  "key_relationships": [
    {{
      "theme_a": "Theme A",
      "theme_b": "Theme B",
      "relationship_type": "association/causation/contradiction/complementary",
      "description": "Description of the relationship",
      "n_studies_support": "Approximate number",
      "robustness": "High/Medium/Low"
    }}
  ],
  "recurring_configurations": [
    {{
      "description": "Configuration description",
      "components": ["Theme X", "Theme Y"],
      "frequency": "High/Medium/Low"
    }}
  ],
  "analytical_axes": [
    {{
      "axis": "Name of analytical axis",
      "justification": "Why this axis is important",
      "coverage": "Approximate % of studies",
      "research_potential": "How it could inform research objectives"
    }}
  ],
  "gaps_and_contradictions": "Notable gaps or contradictions in the literature"
}}"""

        try:
            response = self._call_llm(prompt, max_tokens=8000)
            self.results_phase2 = self._extract_json(response)

            # Verificar referencias a temas
            self.results_phase2 = self._verify_theme_references(self.results_phase2, '2')

            self._save_cache('2', self.results_phase2)

            ref_check = self.results_phase2.get('_theme_reference_check', {})
            self._log_operation('phase2_complete', {
                'n_relationships': len(self.results_phase2.get('key_relationships', [])),
                'n_axes': len(self.results_phase2.get('analytical_axes', [])),
                'grounded': ref_check.get('grounded', False),
                'invalid_refs': ref_check.get('invalid_references', 0),
            })

            logger.info(f"  Phase 2 complete (grounded: {ref_check.get('grounded', False)})")
            return self.results_phase2

        except Exception as e:
            logger.error(f"Phase 2 error: {e}")
            self._log_operation('phase2_error', {'error': str(e)})
            raise

    # =========================================================================
    # FASE 3: CONSTRUCCION DE EJES ANALITICOS
    # =========================================================================

    def phase3_analytical_framework(self, n_alternatives: int = 3) -> dict:
        """
        Fase 3: Construccion de ejes analiticos para objetivos de investigacion.
        """
        logger.info("=" * 60)
        logger.info("PHASE 3: Analytical Framework Construction")
        logger.info("=" * 60)

        if not self.results_phase2:
            raise ValueError("Must run phase2 first")

        # Preparar contexto
        taxonomy = json.dumps(
            self.results_phase1.get('synthesis', {}).get('taxonomy', []),
            indent=2, ensure_ascii=False
        )[:4000]

        axes = json.dumps(
            self.results_phase2.get('analytical_axes', []),
            indent=2, ensure_ascii=False
        )

        relationships = json.dumps(
            self.results_phase2.get('key_relationships', [])[:5],
            indent=2, ensure_ascii=False
        )

        # Lista cerrada de temas validos
        taxonomy_data = self.results_phase1.get('synthesis', {}).get('taxonomy', [])
        valid_themes_p3 = [t.get('theme', '') for t in taxonomy_data if t.get('theme')]
        themes_whitelist_p3 = ", ".join(f'"{t}"' for t in valid_themes_p3)

        prompt = f"""You are constructing an analytical framework from INDUCTIVE systematic review findings.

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
{{
  "frameworks": [
    {{
      "approach": "Framework name",
      "justification": "Why this organization reflects the data",
      "general_objective": "Text of general objective",
      "specific_objectives": [
        {{
          "text": "Specific objective text",
          "key_themes": ["Theme 1", "Theme 2"],
          "n_studies_support": "Approximate number",
          "analysis_type": "descriptive/comparative/relational"
        }}
      ],
      "estimated_coverage": "% of studies covered",
      "strengths": ["Strength 1", "Strength 2"],
      "limitations": ["Limitation 1"]
    }}
  ],
  "recommendation": "Which framework you recommend and why"
}}"""

        try:
            response = self._call_llm(prompt, max_tokens=10000)
            self.results_phase3 = self._extract_json(response)

            # Verificar referencias a temas
            self.results_phase3 = self._verify_theme_references(self.results_phase3, '3')

            self._save_cache('3', self.results_phase3)

            ref_check = self.results_phase3.get('_theme_reference_check', {})
            self._log_operation('phase3_complete', {
                'n_frameworks': len(self.results_phase3.get('frameworks', [])),
                'grounded': ref_check.get('grounded', False),
                'invalid_refs': ref_check.get('invalid_references', 0),
            })

            logger.info(f"  Phase 3 complete (grounded: {ref_check.get('grounded', False)})")
            return self.results_phase3

        except Exception as e:
            logger.error(f"Phase 3 error: {e}")
            self._log_operation('phase3_error', {'error': str(e)})
            raise

    # =========================================================================
    # EJECUCION COMPLETA Y EXPORTACION
    # =========================================================================

    def run_complete_analysis(self) -> dict:
        """Ejecutar analisis completo (3 fases).

        Fase 1 usa self.model (extraccion, no razonador).
        Fases 2-3 cambian a self.reasoning_model (sintesis).
        """
        # Fase 1: extraccion con modelo fluido
        self.phase1_inductive_mapping()

        # Fases 2-3: cambiar a modelo razonador si es diferente
        if self.reasoning_model != self.model:
            logger.info(f"  Switching to reasoning model: {self.reasoning_model}")
            self._log_operation('model_switch', {
                'from': self.model,
                'to': self.reasoning_model,
                'reason': 'cross-analysis requires deeper reasoning',
            })
            self.model = self.reasoning_model

        self.phase2_cross_analysis()
        self.phase3_analytical_framework()

        # Guardar resultados completos
        self.save_results()
        self._save_trace_log()

        return self.get_results()

    def get_results(self) -> dict:
        """Obtener todos los resultados con estadisticas de control de alucinaciones."""
        # Extraer estadisticas de control de alucinaciones
        hallucination_ctrl = self.results_phase1.get('hallucination_control', {})

        return {
            'session_id': self.session_id,
            'config': self.trace_log['config'],
            'phase1_thematic_mapping': self.results_phase1,
            'phase2_cross_analysis': self.results_phase2,
            'phase3_analytical_framework': self.results_phase3,
            'quality_assurance': {
                'hallucination_control': {
                    'enabled': True,
                    'avg_grounding_score': hallucination_ctrl.get('avg_grounding_score', 0),
                    'total_flags': hallucination_ctrl.get('total_hallucination_flags', 0),
                    'verification_status': hallucination_ctrl.get('verification_status', 'unknown'),
                    'methodology': 'Verbatim quote verification against source abstracts',
                },
                'provider_agnostic': True,
                'supported_providers': ['deepseek', 'openai', 'openrouter'],
            },
        }

    def save_results(self, output_path: Path = None):
        """Guardar resultados completos."""
        if output_path is None:
            output_path = INDUCTIVE_DIR / f"inductive_results_{self.session_id}.json"

        results = self.get_results()
        results['trace_log'] = self.trace_log

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        logger.info(f"  Results saved: {output_path}")

        # Generar reporte markdown
        self._generate_markdown_report()

    def _generate_markdown_report(self):
        """Generar reporte en formato Markdown."""
        report_path = INDUCTIVE_DIR / f"inductive_report_{self.session_id}.md"

        taxonomy = self.results_phase1.get('synthesis', {}).get('taxonomy', [])
        axes = self.results_phase2.get('analytical_axes', [])
        frameworks = self.results_phase3.get('frameworks', [])

        # Obtener info de control de alucinaciones
        hallucination_ctrl = self.results_phase1.get('hallucination_control', {})
        grounding_score = hallucination_ctrl.get('avg_grounding_score', 0)
        n_flags = hallucination_ctrl.get('total_hallucination_flags', 0)
        verification_status = hallucination_ctrl.get('verification_status', 'unknown')

        lines = [
            "# Inductive Thematic Analysis Report",
            "",
            f"**Session ID:** {self.session_id}",
            f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"**Total articles:** {len(self.articles)}",
            f"**Valid abstracts:** {len(self.valid_articles)}",
            f"**Provider:** {self.provider} ({self.model})",
            "",
            "---",
            "",
            "## Methodology",
            "",
            "This analysis used an **inductive approach** where themes emerged from the data",
            "without predefined categories. The analysis followed three phases:",
            "",
            "1. **Phase 1:** Inductive thematic mapping (batch processing)",
            "2. **Phase 2:** Cross-thematic analysis (relationships)",
            "3. **Phase 3:** Analytical framework construction",
            "",
            "### Hallucination Control",
            "",
            "This analysis implements verification of LLM outputs against source texts:",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Grounding Score | **{grounding_score:.0%}** |",
            f"| Hallucination Flags | {n_flags} |",
            f"| Verification Status | {verification_status} |",
            "",
            "- **Grounding Score**: Percentage of evidence verified in source abstracts",
            "- **Hallucination Flags**: Quotes or article keys not found in sources",
            "- **Status**: `verified` (0 flags), `warnings` (<10 flags), `review_needed` (>=10 flags)",
            "",
            "---",
            "",
            "## Phase 1: Emergent Taxonomy",
            "",
        ]

        for theme in taxonomy:
            lines.append(f"### {theme.get('theme', 'Unknown')}")
            lines.append(f"- **Studies:** ~{theme.get('n_studies_approx', 'N/A')}")
            lines.append(f"- **Robustness:** {theme.get('robustness', 'N/A')}")
            # Agregar info de verificacion si existe
            verification = theme.get('_verification', {})
            if verification:
                grounding = verification.get('grounding_score', 0)
                verified_icon = "Verified" if verification.get('verified') else "Review needed"
                lines.append(f"- **Grounding:** {grounding:.0%} ({verified_icon})")
            lines.append(f"- **Definition:** {theme.get('definition', 'N/A')}")
            if theme.get('subthemes'):
                lines.append(f"- **Subthemes:** {', '.join(theme['subthemes'])}")
            lines.append("")

        lines.extend([
            "---",
            "",
            "## Phase 2: Analytical Axes",
            "",
        ])

        for axis in axes:
            lines.append(f"### {axis.get('axis', 'Unknown')}")
            lines.append(f"- **Coverage:** {axis.get('coverage', 'N/A')}")
            lines.append(f"- **Justification:** {axis.get('justification', 'N/A')}")
            lines.append(f"- **Research potential:** {axis.get('research_potential', 'N/A')}")
            lines.append("")

        lines.extend([
            "---",
            "",
            "## Phase 3: Proposed Frameworks",
            "",
        ])

        for i, fw in enumerate(frameworks, 1):
            lines.append(f"### Framework {i}: {fw.get('approach', 'Unknown')}")
            lines.append(f"**Justification:** {fw.get('justification', 'N/A')}")
            lines.append("")
            lines.append(f"**General Objective:** {fw.get('general_objective', 'N/A')}")
            lines.append("")
            lines.append("**Specific Objectives:**")
            for so in fw.get('specific_objectives', []):
                lines.append(f"- {so.get('text', 'N/A')}")
            lines.append("")
            lines.append(f"**Coverage:** {fw.get('estimated_coverage', 'N/A')}")
            lines.append("")

        if self.results_phase3.get('recommendation'):
            lines.extend([
                "---",
                "",
                "## Recommendation",
                "",
                self.results_phase3['recommendation'],
            ])

        lines.extend([
            "",
            "---",
            "",
            "## Traceability",
            "",
            "This analysis is fully traceable. See:",
            f"- Results: `inductive_results_{self.session_id}.json`",
            f"- Trace log: `logs/trace_{self.session_id}.json`",
            f"- Cache: `.cache/{self.session_id}_*`",
        ])

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        logger.info(f"  Report saved: {report_path}")


# ---------------------------------------------------------------------------
# Funcion de integracion con pipeline
# ---------------------------------------------------------------------------

def run_phase2e_inductive(
    articles: list[dict],
    provider: str = "auto",
    model: str = None,
    reasoning_model: str = None,
    min_abstract_length: int = 50,
    batch_size: int = None,
    use_cache: bool = True,
    skip: bool = False,
) -> tuple[list[dict], dict]:
    """
    Ejecutar Fase 2e: Descubrimiento inductivo de temas.

    Args:
        articles: Lista de articulos con campo 'abstract'
        provider: Proveedor LLM ('auto', 'deepseek', 'openai', 'openrouter', ...)
        model: Modelo para Fase 1 (extraccion, no razonador recomendado)
        reasoning_model: Modelo para Fases 2-3 (razonador). None=auto, "same"=mismo modelo.
        min_abstract_length: Longitud minima de abstract
        batch_size: Tamano de batch (None = automatico)
        use_cache: Usar cache incremental
        skip: Si True, omite el analisis

    Returns:
        tuple: (articles actualizados, resultados del analisis)
    """
    if skip:
        logger.info("Fase 2e (Inductive) skipped by user request")
        return articles, {}

    logger.info("=" * 60)
    logger.info("FASE 2e: Descubrimiento Inductivo de Temas")
    logger.info("=" * 60)

    try:
        analyzer = InductiveAbstractAnalyzer(
            articles=articles,
            provider=provider,
            model=model,
            reasoning_model=reasoning_model,
            min_abstract_length=min_abstract_length,
            batch_size=batch_size,
            use_cache=use_cache,
        )

        results = analyzer.run_complete_analysis()

        # Agregar resumen a cada articulo
        taxonomy = results.get('phase1_thematic_mapping', {}).get('synthesis', {}).get('taxonomy', [])

        for article in articles:
            article['inductive_analysis'] = {
                'session_id': results['session_id'],
                'n_themes_discovered': len(taxonomy),
                'analyzed': article.get('_inductive_idx') is not None,
            }

        logger.info(f"  Discovered {len(taxonomy)} main themes")
        logger.info(f"  Results saved to: {INDUCTIVE_DIR}")

        return articles, results

    except ImportError as e:
        logger.warning(f"Inductive analysis skipped (missing dependency): {e}")
        return articles, {'error': str(e)}
    except Exception as e:
        logger.error(f"Inductive analysis failed: {e}")
        return articles, {'error': str(e)}
