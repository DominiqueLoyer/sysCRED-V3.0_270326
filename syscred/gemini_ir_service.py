# -*- coding: utf-8 -*-
"""
Gemini IR Service - Analyse de métriques Information Retrieval
================================================================
Service pour analyser les résultats de recherche avec Gemini 2.5 Flash
et retourner des métriques TREC simulées (relevance, precision, recall, TF-IDF).

(c) Dominique S. Loyer - PhD Thesis Prototype
"""

import json
import time
import requests
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

# Import configuration
try:
    from syscred.config import config
except ImportError:
    # Fallback for direct execution
    from config import config


@dataclass
class TFIDFScore:
    """Représente un terme TF-IDF avec son score."""
    term: str
    score: float


@dataclass
class SiteMetrics:
    """Métriques IR pour un résultat de recherche."""
    relevance_score: float      # 0.0 à 1.0
    precision: float            # 0.0 à 1.0
    recall: float               # 0.0 à 1.0
    authoritativeness: float    # 0.0 à 1.0
    domain_age_years: int       # 1 à 30
    tfidf: List[TFIDFScore]


@dataclass
class SearchResult:
    """Résultat de recherche avec métriques."""
    title: str
    url: str
    snippet: str
    metrics: SiteMetrics


@dataclass
class AnalysisResponse:
    """Réponse complète de l'analyse IR."""
    summary: str
    results: List[SearchResult]


class GeminiIRService:
    """
    Service d'analyse IR utilisant Gemini 2.5 Flash.

    Ce service simule des résultats de recherche et les évalue
    selon les métriques TREC (relevance, precision, recall) avec
    des proxies TF-IDF et d'autorité.
    """

    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent"

    # Délais pour retry exponentiel
    RETRY_DELAYS = [1000, 2000, 4000, 8000, 16000]  # ms
    MAX_RETRIES = 5

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialiser le service Gemini IR.

        Args:
            api_key: Clé API Gemini (si None, utilise la config)
        """
        self.api_key = api_key or config.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY non configurée. Définissez SYSCRED_GEMINI_API_KEY ou GEMINI_API_KEY.")

    def _fetch_with_retry(self, payload: Dict) -> Dict:
        """
        Effectuer une requête à l'API Gemini avec retry exponentiel.

        Args:
            payload: Payload JSON pour la requête

        Returns:
            Réponse JSON parsée

        Raises:
            Exception: Si toutes les tentatives échouent
        """
        url = f"{self.GEMINI_API_URL}?key={self.api_key}"

        for attempt in range(self.MAX_RETRIES):
            try:
                response = requests.post(
                    url,
                    headers={"Content-Type": "application/json"},
                    json=payload,
                    timeout=30
                )

                if not response.ok:
                    error_text = response.text
                    # Fail fast sur erreurs 4xx (auth, permissions)
                    if 400 <= response.status_code < 500:
                        raise Exception(f"HTTP {response.status_code}: {error_text}")
                    raise Exception(f"HTTP error! status: {response.status_code}")

                return response.json()

            except Exception as e:
                error_msg = str(e)
                # Ne pas retry sur erreurs 4xx
                if "HTTP 4" in error_msg:
                    raise

                if attempt == self.MAX_RETRIES - 1:
                    raise

                # Attendre avant retry
                time.sleep(self.RETRY_DELAYS[attempt] / 1000)

        raise Exception("Nombre maximum de tentatives atteint")

    def _build_system_prompt(self) -> str:
        """Construire le prompt système pour l'analyse IR."""
        return """You are an expert Information Retrieval (IR) evaluator and web credibility analyst.
The user will provide a search query. Simulate 3-4 highly realistic web search results for this query based on your knowledge.
Then, evaluate these results as if you are a TREC system returning IR metrics.

For each result, estimate the following metrics based on the content's apparent quality, your knowledge of the domain, and the query context:
- relevanceScore (0.0 to 1.0)
- precision (0.0 to 1.0)
- recall (0.0 to 1.0)
- authoritativeness (0.0 to 1.0) - How credible is the source?
- domainAgeYears (integer, 1 to 30) - Estimate the age of the domain.
- tfidf (Array of 4 key terms with scores between 0.0 and 1.0)

Provide a brief, analytical summary of the overall search landscape for this query.

Respond ONLY with valid JSON matching the schema."""

    def _build_schema(self) -> Dict:
        """Construire le schéma JSON pour la réponse structurée."""
        return {
            "type": "OBJECT",
            "properties": {
                "summary": {"type": "STRING"},
                "results": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "title": {"type": "STRING"},
                            "url": {"type": "STRING"},
                            "snippet": {"type": "STRING"},
                            "metrics": {
                                "type": "OBJECT",
                                "properties": {
                                    "relevanceScore": {"type": "NUMBER"},
                                    "precision": {"type": "NUMBER"},
                                    "recall": {"type": "NUMBER"},
                                    "authoritativeness": {"type": "NUMBER"},
                                    "domainAgeYears": {"type": "NUMBER"},
                                    "tfidf": {
                                        "type": "ARRAY",
                                        "items": {
                                            "type": "OBJECT",
                                            "properties": {
                                                "term": {"type": "STRING"},
                                                "score": {"type": "NUMBER"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

    def analyze_query(self, query: str) -> AnalysisResponse:
        """
        Analyser une requête de recherche avec Gemini.

        Args:
            query: La requête de recherche à analyser

        Returns:
            AnalysisResponse avec les résultats et métriques

        Raises:
            Exception: Si l'analyse échoue
        """
        payload = {
            "contents": [{"parts": [{"text": f'Query: "{query}"'}]}],
            "systemInstruction": {"parts": [{"text": self._build_system_prompt()}]},
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": self._build_schema(),
            }
        }

        data = self._fetch_with_retry(payload)

        # Extraire la réponse
        response_text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text")

        if not response_text:
            raise Exception("Réponse vide de Gemini")

        # Parser et convertir en objets typés
        raw_response = json.loads(response_text)

        results = []
        for r in raw_response.get("results", []):
            metrics_data = r.get("metrics", {})
            tfidf_scores = [
                TFIDFScore(term=t.get("term", ""), score=t.get("score", 0.0))
                for t in metrics_data.get("tfidf", [])
            ]

            metrics = SiteMetrics(
                relevance_score=metrics_data.get("relevanceScore", 0.0),
                precision=metrics_data.get("precision", 0.0),
                recall=metrics_data.get("recall", 0.0),
                authoritativeness=metrics_data.get("authoritativeness", 0.0),
                domain_age_years=int(metrics_data.get("domainAgeYears", 0)),
                tfidf=tfidf_scores
            )

            results.append(SearchResult(
                title=r.get("title", ""),
                url=r.get("url", ""),
                snippet=r.get("snippet", ""),
                metrics=metrics
            ))

        return AnalysisResponse(
            summary=raw_response.get("summary", ""),
            results=results
        )

    def analyze_query_json(self, query: str) -> Dict[str, Any]:
        """
        Analyser une requête et retourner un dictionnaire JSON.

        Version simplifiée pour l'API Flask.

        Args:
            query: La requête de recherche

        Returns:
            Dictionnaire avec summary et results
        """
        response = self.analyze_query(query)

        return {
            "summary": response.summary,
            "results": [
                {
                    "title": r.title,
                    "url": r.url,
                    "snippet": r.snippet,
                    "metrics": {
                        "relevanceScore": r.metrics.relevance_score,
                        "precision": r.metrics.precision,
                        "recall": r.metrics.recall,
                        "authoritativeness": r.metrics.authoritativeness,
                        "domainAgeYears": r.metrics.domain_age_years,
                        "tfidf": [
                            {"term": t.term, "score": t.score}
                            for t in r.metrics.tfidf
                        ]
                    }
                }
                for r in response.results
            ]
        }


# Instance globale (lazy initialization)
_ir_service_instance: Optional[GeminiIRService] = None


def get_ir_service() -> Optional[GeminiIRService]:
    """
    Obtenir l'instance du service IR (initialisation lazy).

    Returns:
        GeminiIRService ou None si non configuré
    """
    global _ir_service_instance

    if _ir_service_instance is None:
        try:
            _ir_service_instance = GeminiIRService()
            print("[GeminiIRService] Service initialisé avec succès")
        except ValueError as e:
            print(f"[GeminiIRService] Service non disponible: {e}")
            return None

    return _ir_service_instance


# Test
if __name__ == "__main__":
    print("=== Test GeminiIRService ===")

    service = get_ir_service()
    if service:
        test_query = "climate change impact on agriculture"
        print(f"\nRequête: {test_query}")

        try:
            result = service.analyze_query_json(test_query)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Erreur: {e}")
    else:
        print("Service non disponible - GEMINI_API_KEY requise")