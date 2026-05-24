# -*- coding: utf-8 -*-
"""
SysCRED - Système Neuro-Symbolique de Vérification de Crédibilité
===================================================================

PhD Thesis Prototype - (c) Dominique S. Loyer
Citation Key: loyerModelingHybridSystem2025

Modules:
- api_clients: Web scraping, WHOIS, Fact Check APIs
- ir_engine: BM25, QLD, TF-IDF, PRF (from TREC)
- trec_retriever: Evidence retrieval for fact-checking
- trec_dataset: TREC AP88-90 data loader
- liar_dataset: LIAR benchmark dataset loader
- seo_analyzer: SEO analysis, PageRank estimation
- eval_metrics: MAP, NDCG, P@K, Recall, MRR
- ontology_manager: RDFLib integration
- verification_system: Main credibility pipeline (orchestrator)
- graph_rag: GraphRAG for contextual memory
- core/: NLP pipeline, scoring, report generation (NEW v3.0)
- analysis/: Rule engine, NER, E-E-A-T (NEW v3.0)
- data/: Embedded demo corpus & qrels (NEW v3.0)
"""

__version__ = "3.0.0"
__author__ = "Dominique S. Loyer"
__citation__ = "loyerModelingHybridSystem2025"


def __getattr__(name):
    """Lazy imports to avoid loading heavy dependencies at package import time."""
    _lazy_imports = {
        'CredibilityVerificationSystem': ('syscred.verification_system', 'CredibilityVerificationSystem'),
        'SysCRED': ('syscred.verification_system', 'CredibilityVerificationSystem'),
        'ExternalAPIClients': ('syscred.api_clients', 'ExternalAPIClients'),
        'OntologyManager': ('syscred.knowledge.ontology_manager', 'OntologyManager'),
        'SEOAnalyzer': ('syscred.analysis.seo_analyzer', 'SEOAnalyzer'),
        'IREngine': ('syscred.retrieval.ir_engine', 'IREngine'),
        'EvaluationMetrics': ('syscred.retrieval.eval_metrics', 'EvaluationMetrics'),
        'GraphRAG': ('syscred.knowledge.graph_rag', 'GraphRAG'),
        'TRECRetriever': ('syscred.retrieval.trec_retriever', 'TRECRetriever'),
        'TRECDataset': ('syscred.retrieval.trec_dataset', 'TRECDataset'),
        'TRECTopic': ('syscred.retrieval.trec_dataset', 'TRECTopic'),
        'Evidence': ('syscred.retrieval.trec_retriever', 'Evidence'),
        'RetrievalResult': ('syscred.retrieval.trec_retriever', 'RetrievalResult'),
        'LIARDataset': ('syscred.retrieval.liar_dataset', 'LIARDataset'),
        'LiarStatement': ('syscred.retrieval.liar_dataset', 'LiarStatement'),
        'LiarLabel': ('syscred.retrieval.liar_dataset', 'LiarLabel'),
        # v3.0 modules
        'NLPPipeline': ('syscred.core.nlp_pipeline', 'NLPPipeline'),
        'CredibilityScorer': ('syscred.core.scoring', 'CredibilityScorer'),
        'ReportGenerator': ('syscred.core.report_generator', 'ReportGenerator'),
        'RuleEngine': ('syscred.analysis.rule_engine', 'RuleEngine'),
    }

    if name in _lazy_imports:
        module_path, attr_name = _lazy_imports[name]
        import importlib
        module = importlib.import_module(module_path)
        return getattr(module, attr_name)
    raise AttributeError(f"module 'syscred' has no attribute {name!r}")


__all__ = [
    # Core
    'CredibilityVerificationSystem',
    'SysCRED',
    'ExternalAPIClients',
    'OntologyManager',
    'SEOAnalyzer',
    'IREngine',
    'EvaluationMetrics',
    'GraphRAG',
    # TREC
    'TRECRetriever',
    'TRECDataset',
    'TRECTopic',
    'Evidence',
    'RetrievalResult',
    # LIAR Benchmark
    'LIARDataset',
    'LiarStatement',
    'LiarLabel',
    # v3.0
    'NLPPipeline',
    'CredibilityScorer',
    'ReportGenerator',
    'RuleEngine',
]
