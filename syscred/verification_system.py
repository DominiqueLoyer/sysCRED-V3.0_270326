# -*- coding: utf-8 -*-
"""
Verification System Module - SysCRED v3.0
==========================================
Main credibility verification orchestrator.

Refactored from 1,194-line God Object into a thin orchestrator
that delegates to specialized modules:
- core/nlp_pipeline.py    → NLP/ML analysis
- core/scoring.py         → Credibility score calculation
- core/report_generator.py → Report generation
- analysis/rule_engine.py → Rule-based symbolic analysis

(c) Dominique S. Loyer - PhD Thesis Prototype
Citation Key: loyerModelingHybridSystem2025
"""

import re
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse

# Local imports
try:
    from syscred.api_clients import ExternalAPIClients, WebContent, ExternalData
    from syscred.ontology_manager import OntologyManager
    from syscred.seo_analyzer import SEOAnalyzer
    from syscred.graph_rag import GraphRAG
    from syscred.trec_retriever import TRECRetriever, Evidence, RetrievalResult
    from syscred.trec_corpus import get_corpus_as_dict, get_qrels, BUILTIN_QRELS
    from syscred.eval_metrics import EvaluationMetrics
    from syscred import config
    from syscred.core.nlp_pipeline import NLPPipeline
    from syscred.core.scoring import CredibilityScorer
    from syscred.core.report_generator import ReportGenerator
    from syscred.analysis.rule_engine import RuleEngine
except ImportError:
    from api_clients import ExternalAPIClients, WebContent, ExternalData
    from ontology_manager import OntologyManager
    from seo_analyzer import SEOAnalyzer
    from graph_rag import GraphRAG
    from trec_retriever import TRECRetriever, Evidence, RetrievalResult
    from trec_corpus import get_corpus_as_dict, get_qrels, BUILTIN_QRELS
    from eval_metrics import EvaluationMetrics
    import config
    from core.nlp_pipeline import NLPPipeline
    from core.scoring import CredibilityScorer
    from core.report_generator import ReportGenerator
    from analysis.rule_engine import RuleEngine

# Optional NER + E-E-A-T
HAS_NER_EEAT = False
try:
    from syscred.ner_analyzer import NERAnalyzer
    from syscred.eeat_calculator import EEATCalculator, EEATScore
    HAS_NER_EEAT = True
except ImportError:
    try:
        from ner_analyzer import NERAnalyzer
        from eeat_calculator import EEATCalculator, EEATScore
        HAS_NER_EEAT = True
    except ImportError:
        pass


class CredibilityVerificationSystem:
    """
    Système neuro-symbolique de vérification de crédibilité.
    
    Orchestrates:
    - Rule-based symbolic analysis (RuleEngine)
    - NLP/ML analysis (NLPPipeline)
    - Ontology & GraphRAG for traceability
    - TREC evidence retrieval
    - Multi-factor credibility scoring (CredibilityScorer)
    - Structured report generation (ReportGenerator)
    """

    def __init__(
        self,
        google_api_key: Optional[str] = None,
        ontology_base_path: Optional[str] = None,
        ontology_data_path: Optional[str] = None,
        load_ml_models: bool = True
    ):
        print("[SysCRED] Initializing Credibility Verification System v3.0...")

        # API clients
        self.api_clients = ExternalAPIClients(google_api_key=google_api_key)
        print("[SysCRED] API clients initialized")

        # Ontology + GraphRAG
        self.ontology_manager = None
        self.graph_rag = None
        if ontology_base_path or ontology_data_path:
            try:
                self.ontology_manager = OntologyManager(
                    base_ontology_path=ontology_base_path,
                    data_path=ontology_data_path
                )
                self.graph_rag = GraphRAG(self.ontology_manager)
                print("[SysCRED] Ontology manager & GraphRAG initialized")
            except Exception as e:
                print(f"[SysCRED] Ontology manager disabled: {e}")

        # TREC Retriever
        self.trec_retriever = None
        self.eval_metrics = EvaluationMetrics()
        try:
            self.trec_retriever = TRECRetriever(
                index_path=config.Config.TREC_INDEX_PATH,
                corpus_path=config.Config.TREC_CORPUS_PATH,
                use_stemming=True,
                enable_prf=config.Config.ENABLE_PRF,
                prf_top_docs=config.Config.PRF_TOP_DOCS,
                prf_expansion_terms=config.Config.PRF_EXPANSION_TERMS
            )
            if not self.trec_retriever.corpus:
                embedded = get_corpus_as_dict()
                self.trec_retriever.corpus = embedded
                print(f"[SysCRED] TREC: Loaded {len(embedded)} embedded corpus documents")
            print("[SysCRED] TREC Retriever initialized")
        except Exception as e:
            print(f"[SysCRED] TREC Retriever disabled: {e}")

        # Delegated components (NEW in v3.0)
        self.weights = config.Config.SCORE_WEIGHTS
        self.nlp_pipeline = NLPPipeline(load_models=load_ml_models)
        self.scorer = CredibilityScorer(self.weights)
        self.report_gen = ReportGenerator(self.weights)
        self.rule_engine = RuleEngine()

        # NER + E-E-A-T
        self.ner_analyzer = None
        self.eeat_calculator = None
        if HAS_NER_EEAT:
            try:
                self.ner_analyzer = NERAnalyzer()
                self.eeat_calculator = EEATCalculator()
                print("[SysCRED] NER & E-E-A-T initialized")
            except Exception as e:
                print(f"[SysCRED] NER/E-E-A-T init failed: {e}")

        print(f"[SysCRED] Using weights: {self.weights}")
        print("[SysCRED] System ready!")

    # --- Utility methods ---

    @staticmethod
    def is_url(text: str) -> bool:
        """Check if a string is a valid URL."""
        try:
            result = urlparse(text)
            return all([result.scheme, result.netloc])
        except ValueError:
            return False

    @staticmethod
    def preprocess(text: str) -> str:
        """Clean and normalize text for analysis."""
        if not isinstance(text, str):
            return ""
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s\.\?,!]', '', text)
        return text.lower().strip()

    # --- Evidence retrieval (delegates to TREC) ---

    def retrieve_evidence(self, claim: str, k: int = 10, model: str = "bm25"):
        """Retrieve evidence documents for a given claim."""
        if not self.trec_retriever:
            return []
        try:
            result = self.trec_retriever.retrieve_evidence(claim=claim, k=k, model=model)
            evidences = [e.to_dict() for e in result.evidences]
            if self.ontology_manager:
                for e in result.evidences[:3]:
                    self.ontology_manager.add_evidence(
                        evidence_id=e.doc_id, source=e.source or "trec_corpus",
                        content=e.text[:500], score=e.score
                    )
            return evidences
        except Exception as ex:
            print(f"[SysCRED] Evidence retrieval error: {ex}")
            return []

    # --- Main pipeline ---

    def verify_information(self, input_data: str) -> Dict[str, Any]:
        """
        Main pipeline to verify credibility of input data.
        
        Args:
            input_data: URL or text to verify
            
        Returns:
            Complete evaluation report
        """
        if not isinstance(input_data, str) or not input_data.strip():
            return {"error": "L'entrée doit être une chaîne non vide."}

        print(f"\n[SysCRED] === Vérification: {input_data[:100]}... ===")

        # 1. Fetch content
        text_to_analyze, web_content, is_url = self._fetch_content(input_data)

        # 2. Preprocess
        cleaned_text = self.preprocess(text_to_analyze)
        if not cleaned_text and not (is_url and web_content and not web_content.success):
            return {"error": "Le texte est vide après prétraitement."}

        # 3. External data
        fc_query = self._determine_fact_check_query(
            input_data, text_to_analyze, is_url, web_content)
        external_data = self.api_clients.fetch_external_data(input_data, fc_query=fc_query)
        if not is_url:
            external_data.source_reputation = "N/A (User Input)"

        # 4. Rule-based analysis
        rule_results = self.rule_engine.analyze(cleaned_text, external_data)

        # 5. GraphRAG context
        graph_context = self._run_graphrag(rule_results, cleaned_text)

        # 6. NLP analysis (delegated)
        nlp_results = self.nlp_pipeline.analyze(cleaned_text)

        # 6.5 NER
        ner_entities = self._run_ner(text_to_analyze or input_data)

        # 6.6 E-E-A-T
        eeat_scores = self._run_eeat(
            input_data, is_url, cleaned_text, nlp_results,
            rule_results, external_data)

        # 7. TREC evidence + metrics
        evidences, trec_metrics = self._run_trec(cleaned_text or input_data)

        # 8. Score (delegated)
        overall_score = self.scorer.calculate_score(rule_results, nlp_results)
        score_factors = self.scorer.get_score_factors(rule_results, nlp_results)
        print(f"[SysCRED] ✓ Credibility score: {overall_score:.2f}")

        # 9. Report (delegated)
        report = self.report_gen.generate(
            input_data, cleaned_text, rule_results, nlp_results,
            external_data, overall_score, score_factors,
            web_content=web_content, graph_context=graph_context,
            evidences=evidences, is_url=is_url
        )
        report['trec_metrics'] = trec_metrics
        report['ner_entities'] = ner_entities
        report['eeat_scores'] = eeat_scores

        # 10. Save to ontology
        if self.ontology_manager:
            try:
                report_uri = self.ontology_manager.add_evaluation_triplets(report)
                report['ontology_uri'] = report_uri
                self.ontology_manager.save_data()
            except Exception as e:
                print(f"[SysCRED] Ontology save failed: {e}")

        print("[SysCRED] === Vérification terminée ===\n")
        return report

    # --- Private helpers ---

    def _fetch_content(self, input_data):
        """Fetch web content or use raw text."""
        is_url = self.is_url(input_data)
        web_content = None
        text = ""
        if is_url:
            web_content = self.api_clients.fetch_web_content(input_data)
            if web_content.success:
                text = web_content.text_content
            else:
                print(f"[SysCRED] ⚠ Fetch failed: {web_content.error}")
        else:
            text = input_data
        return text, web_content, is_url

    @staticmethod
    def _determine_fact_check_query(input_data, text, is_url, web_content):
        """Pick the best query string for fact checking."""
        if text and len(text) > 10:
            return text[:200]
        if is_url and web_content and web_content.title:
            return web_content.title
        return input_data

    def _run_graphrag(self, rule_results, cleaned_text):
        """Run GraphRAG context retrieval if available."""
        graph_context = ""
        if not self.graph_rag or 'source_analysis' not in rule_results:
            return graph_context
        domain = rule_results['source_analysis'].get('domain', '')
        keywords = [w for w in cleaned_text.split()[:10] if len(w) > 4] if cleaned_text else []
        context = self.graph_rag.get_context(domain, keywords=keywords)
        graph_context = context.get('full_text', '')
        graph_data = self.graph_rag.compute_context_score(domain, keywords=keywords)
        rule_results['graph_context_data'] = graph_data
        return graph_context

    def _run_ner(self, text):
        """Run NER analysis if available."""
        if not self.ner_analyzer or not text:
            return {}
        try:
            entities = self.ner_analyzer.extract_entities(text)
            total = sum(len(v) for v in entities.values() if isinstance(v, list))
            print(f"[SysCRED] NER: {total} entities detected")
            return entities
        except Exception as e:
            print(f"[SysCRED] NER failed: {e}")
            return {}

    def _run_eeat(self, input_data, is_url, cleaned_text, nlp_results,
                  rule_results, external_data):
        """Run E-E-A-T scoring if available."""
        if not self.eeat_calculator:
            return {}
        try:
            url = input_data if is_url else ""
            age_years = None
            if external_data.domain_age_days and external_data.domain_age_days > 0:
                age_years = float(external_data.domain_age_days) / 365.0
            raw = self.eeat_calculator.calculate(
                url=url, text=cleaned_text, nlp_analysis=nlp_results,
                fact_checks=rule_results.get('fact_checking', []),
                domain_age_years=age_years,
                has_https=input_data.startswith("https://") if is_url else False
            )
            scores = raw.to_dict() if hasattr(raw, 'to_dict') else (
                raw if isinstance(raw, dict) else vars(raw))
            print(f"[SysCRED] E-E-A-T score: {scores.get('overall', 'N/A')}")
            return scores
        except Exception as e:
            print(f"[SysCRED] E-E-A-T failed: {e}")
            return {}

    def _run_trec(self, query_text):
        """Run TREC evidence retrieval and metrics."""
        evidences = []
        trec_metrics = {}
        if not self.trec_retriever:
            return evidences, trec_metrics
        try:
            result = self.trec_retriever.retrieve_evidence(
                claim=query_text, k=10, model="bm25")
            evidences = [e.to_dict() for e in result.evidences]
            if evidences:
                print(f"[SysCRED] TREC: {len(evidences)} docs in {result.search_time_ms:.1f}ms")
                run = {"Q1": [(e['doc_id'], e['score']) for e in evidences]}
                matched_qrels = self._match_topic_qrels(query_text)
                if matched_qrels:
                    eval_results = self.eval_metrics.evaluate_run(run, matched_qrels)
                    agg = self.eval_metrics.compute_aggregate(eval_results)
                    trec_metrics = {
                        'precision': agg.get('P_10', agg.get('P_5', 0)),
                        'recall': agg.get('recall_100', 0),
                        'map': agg.get('map', 0),
                        'ndcg': agg.get('ndcg', 0),
                        'mrr': agg.get('recip_rank', 0),
                        'evidence_snippets': evidences[:5],
                        'model': result.model_used,
                        'search_time_ms': round(result.search_time_ms, 1)
                    }
                else:
                    top = evidences[0]['score'] if evidences else 0
                    trec_metrics = {
                        'precision': min(1.0, len([e for e in evidences if e['score'] > top*0.5]) / max(len(evidences),1)),
                        'recall': min(1.0, len(evidences) / 10),
                        'map': sum(e['score'] for e in evidences[:5]) / max(len(evidences[:5]),1),
                        'ndcg': 0, 'mrr': 1.0 if evidences else 0,
                        'tfidf_score': top,
                        'evidence_snippets': evidences[:5],
                        'model': result.model_used,
                        'search_time_ms': round(result.search_time_ms, 1)
                    }
        except Exception as e:
            print(f"[SysCRED] TREC error: {e}")
        return evidences, trec_metrics

    def _match_topic_qrels(self, text: str) -> dict:
        """Match input text to a built-in topic for TREC evaluation."""
        text_lower = text.lower()
        topic_keywords = {
            'climate_change': ['climate', 'warming', 'temperature', 'carbon', 'emission'],
            'vaccine_safety': ['vaccine', 'vaccination', 'immunization', 'mrna'],
            'deep_state': ['deep state', 'conspiracy', 'government', 'hidden'],
            'flat_earth': ['flat earth', 'spherical', 'globe'],
            'miracle_cure': ['miracle', 'cure', 'big pharma', 'suppress'],
            'media_credibility': ['media', 'journalism', 'credibility', 'fake news'],
            'fact_checking': ['fact check', 'verify', 'claim', 'debunk'],
        }
        best_match, best_count = None, 0
        for topic_id, keywords in topic_keywords.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            if count > best_count:
                best_count = count
                best_match = topic_id
        if best_match and best_count >= 1:
            return {"Q1": BUILTIN_QRELS.get(best_match, {})}
        return None


# --- Main / Testing ---
if __name__ == "__main__":
    import json

    print("=" * 60)
    print("SysCRED v3.0 - Système de Vérification de Crédibilité")
    print("(c) Dominique S. Loyer - PhD Thesis Prototype")
    print("=" * 60 + "\n")

    system = CredibilityVerificationSystem(load_ml_models=False)

    test_cases = {
        "Test Texte Simple": "This is a verified and authentic news report.",
        "Test Texte Suspect": "Shocking conspiracy revealed! They don't want you to know!",
    }
    for name, test_input in test_cases.items():
        print(f"\n{'='*50}\nTest: {name}\n{'='*50}")
        result = system.verify_information(test_input)
        if 'error' not in result:
            print(f"\nScore: {result['scoreCredibilite']}")
        else:
            print(f"Erreur: {result['error']}")
