# -*- coding: utf-8 -*-
"""
Report Generator Module - SysCRED v3.0
Generates structured credibility evaluation reports.
Extracted from verification_system.py.
(c) Dominique S. Loyer - PhD Thesis Prototype
"""

import datetime
from typing import Optional, Dict, Any, List


class ReportGenerator:
    """Generates structured evaluation reports."""

    def __init__(self, weights: Dict[str, float]):
        self.weights = weights

    @staticmethod
    def _get_credibility_level(score: float) -> str:
        if score >= 0.75:
            return "\u00c9lev\u00e9e"
        elif score >= 0.55:
            return "Moyenne-\u00c9lev\u00e9e"
        elif score >= 0.45:
            return "Moyenne"
        elif score >= 0.25:
            return "Faible-Moyenne"
        return "Faible"

    def generate(self, input_data, cleaned_text, rule_results, nlp_results,
                 external_data, overall_score, score_factors,
                 web_content=None, graph_context="", evidences=None,
                 is_url=False):
        """Generate the final evaluation report."""
        niveau = self._get_credibility_level(overall_score)

        report = {
            'idRapport': f"report_{int(datetime.datetime.now().timestamp())}",
            'informationEntree': input_data,
            'dateGeneration': datetime.datetime.now().isoformat(),
            'scoreCredibilite': round(overall_score, 2),
            'niveauCredibilite': niveau,
            'resumeAnalyse': "",
            'detailsScore': {
                'base': 0.5, 'weights': self.weights,
                'factors': score_factors
            },
            'sourcesUtilisees': [],
            'reglesAppliquees': rule_results,
            'analyseNLP': {
                'sentiment': nlp_results.get('sentiment'),
                'bias_analysis': nlp_results.get('bias_analysis'),
                'named_entities_count': len(nlp_results.get('named_entities', [])),
                'coherence_score': nlp_results.get('coherence_score'),
                'sentiment_explanation_preview': (nlp_results.get('sentiment_explanation') or [])[:3]
            },
            'graphRAG': {
                'context_text': graph_context,
                'context_score': rule_results.get('graph_context_data', {}).get('combined_score'),
                'confidence': rule_results.get('graph_context_data', {}).get('confidence', 0),
                'has_history': rule_results.get('graph_context_data', {}).get('has_history', False),
                'history_count': rule_results.get('graph_context_data', {}).get('history_count', 0),
                'similar_claims_count': rule_results.get('graph_context_data', {}).get('similar_count', 0)
            },
            'evidences': evidences or [],
            'trec_metrics': {},
            'metadonnees': {}
        }

        if web_content:
            if web_content.success:
                report['metadonnees']['page_title'] = web_content.title
                report['metadonnees']['meta_description'] = web_content.meta_description
                report['metadonnees']['links_count'] = len(web_content.links)
            else:
                report['metadonnees']['warning'] = f"Content scrape failed: {web_content.error}"

        parts = []
        if web_content and not web_content.success:
            parts.append(f"\u26a0\ufe0f ATTENTION: Impossible de lire la page ({web_content.error}).")
        if overall_score > 0.75:
            parts.append("L'analyse sugg\u00e8re une cr\u00e9dibilit\u00e9 \u00c9LEV\u00c9E.")
        elif overall_score > 0.55:
            parts.append("L'analyse sugg\u00e8re une cr\u00e9dibilit\u00e9 MOYENNE \u00e0 \u00c9LEV\u00c9E.")
        elif overall_score > 0.45:
            parts.append("L'analyse sugg\u00e8re une cr\u00e9dibilit\u00e9 MOYENNE.")
        elif overall_score > 0.25:
            parts.append("L'analyse sugg\u00e8re une cr\u00e9dibilit\u00e9 FAIBLE \u00e0 MOYENNE.")
        else:
            parts.append("L'analyse sugg\u00e8re une cr\u00e9dibilit\u00e9 FAIBLE.")
        if external_data.source_reputation != 'Unknown':
            parts.append(f"R\u00e9putation source : {external_data.source_reputation}.")
        if external_data.domain_age_days:
            parts.append(f"\u00c2ge du domaine : {external_data.domain_age_days/365:.1f} ans.")
        if external_data.fact_checks:
            parts.append(f"{len(external_data.fact_checks)} v\u00e9rification(s) trouv\u00e9e(s).")
        report['resumeAnalyse'] = " ".join(parts)

        if is_url:
            report['sourcesUtilisees'].append({'type': 'Primary URL', 'url': input_data})
        report['sourcesUtilisees'].append({
            'type': 'WHOIS Lookup',
            'status': 'Success' if (external_data.domain_info and external_data.domain_info.success) else 'Failed/N/A'
        })
        report['sourcesUtilisees'].append({
            'type': 'Fact Check API', 'results_count': len(external_data.fact_checks)
        })
        if evidences:
            report['sourcesUtilisees'].append({
                'type': 'TREC Evidence Retrieval', 'method': 'BM25/TF-IDF',
                'corpus': 'AP88-90', 'results_count': len(evidences)
            })
        return report
