# -*- coding: utf-8 -*-
"""
Credibility Scoring Module - SysCRED v3.0
============================================
Calculates overall credibility score from multiple weighted signals.

Extracted from verification_system.py to reduce God Object complexity.

(c) Dominique S. Loyer - PhD Thesis Prototype
Citation Key: loyerModelingHybridSystem2025
"""

from typing import Dict, Any, List


class CredibilityScorer:
    """
    Calculates credibility scores using weighted multi-factor analysis.
    
    Factors:
    1. Source Reputation (22%)
    2. Domain Age (8%)
    3. Fact Checks (17%)
    4. Sentiment Neutrality (13%)
    5. Entity Presence (13%)
    6. Text Coherence (12%)
    7. GraphRAG Context (15%)
    8. Linguistic Markers (bonus/penalty)
    """

    def __init__(self, weights: Dict[str, float]):
        """
        Initialize scorer with weights.
        
        Args:
            weights: Dictionary mapping factor names to weights (should sum to ~1.0)
        """
        self.weights = weights

    def calculate_score(
        self,
        rule_results: Dict[str, Any],
        nlp_results: Dict[str, Any]
    ) -> float:
        """
        Calculate overall credibility score based on User-Defined Metrics.
        
        Args:
            rule_results: Results from rule-based analysis
            nlp_results: Results from NLP analysis
            
        Returns:
            Credibility score between 0.0 and 1.0
        """
        score = 0.5  # Start neutral
        adjustments = 0.0
        total_weight_used = 0.0

        # 1. Source Reputation (25%)
        w_rep = self.weights.get('source_reputation', 0.25)
        reputation = rule_results['source_analysis'].get('reputation', 'Unknown')
        if reputation != 'Unknown' and "N/A" not in reputation:
            if reputation == 'High':
                adjustments += w_rep * 1.0
            elif reputation == 'Low':
                adjustments -= w_rep * 1.0
            elif reputation == 'Medium':
                adjustments += w_rep * 0.2
            total_weight_used += w_rep

        # 2. Domain Age (10%)
        w_age = self.weights.get('domain_age', 0.10)
        domain_age = rule_results['source_analysis'].get('domain_age_days')
        if domain_age is not None:
            if domain_age > 730:  # > 2 years
                adjustments += w_age
            elif domain_age < 90:  # < 3 months
                adjustments -= w_age
            total_weight_used += w_age

        # 3. Fact Check (20%)
        w_fc = self.weights.get('fact_check', 0.20)
        fact_checks = rule_results.get('fact_checking', [])
        if fact_checks:
            fc_score = 0
            for fc in fact_checks:
                rating = fc.get('rating', '').lower()
                if rating in ['true', 'verified', 'correct']:
                    fc_score += 1
                elif rating in ['false', 'fake', 'incorrect']:
                    fc_score -= 1

            if fc_score > 0:
                adjustments += w_fc
            elif fc_score < 0:
                adjustments -= w_fc
            total_weight_used += w_fc

        # 4. Sentiment Neutrality (15%)
        w_sent = self.weights.get('sentiment_neutrality', 0.15)
        sentiment = nlp_results.get('sentiment', {})
        if sentiment:
            s_score = sentiment.get('score', 0.5)
            if s_score > 0.9:
                adjustments -= w_sent * 0.5  # Penalty for extremism
            else:
                adjustments += w_sent * 0.2  # Slight boost for moderation
            total_weight_used += w_sent

        # 5. Entity Presence (15%)
        w_ent = self.weights.get('entity_presence', 0.15)
        entities = nlp_results.get('named_entities', [])
        if len(entities) > 0:
            boost = min(1.0, len(entities) * 0.2)
            adjustments += w_ent * boost
            total_weight_used += w_ent

        # 6. Text Coherence (12%)
        w_coh = self.weights.get('coherence', 0.12)
        coherence = nlp_results.get('coherence_score')
        if coherence is not None:
            adjustments += (coherence - 0.5) * w_coh
            total_weight_used += w_coh

        # 7. GraphRAG Context Score (15%)
        w_graph = self.weights.get('graph_context', 0.15)
        graph_context_data = rule_results.get('graph_context_data', {})
        if graph_context_data and graph_context_data.get('confidence', 0) > 0:
            graph_score = graph_context_data.get('combined_score', 0.5)
            confidence = graph_context_data.get('confidence', 0)
            adjustment_factor = (graph_score - 0.5) * w_graph * confidence
            adjustments += adjustment_factor
            total_weight_used += w_graph * confidence

        # 8. Linguistic Markers Analysis (bonus/penalty)
        linguistic = rule_results.get('linguistic_markers', {})
        sensationalism_count = linguistic.get('sensationalism', 0)
        doubt_count = linguistic.get('doubt', 0)
        certainty_count = linguistic.get('certainty', 0)

        if sensationalism_count > 0:
            penalty = min(0.20, sensationalism_count * 0.05)
            adjustments -= penalty

        if certainty_count > 2 and not fact_checks:
            adjustments -= 0.05

        if doubt_count > 0:
            adjustments += min(0.05, doubt_count * 0.02)

        # Final calculation
        final_score = 0.5 + adjustments
        return max(0.0, min(1.0, final_score))

    def get_score_factors(
        self,
        rule_results: Dict[str, Any],
        nlp_results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Get list of factors that influenced the score (For UI display)."""
        factors = []

        # 1. Reputation
        rep = rule_results['source_analysis'].get('reputation')
        if rep and "N/A" not in rep:
            factors.append({
                'factor': 'Source Reputation',
                'value': rep,
                'weight': f"{int(self.weights.get('source_reputation', 0) * 100)}%",
                'impact': '+' if rep == 'High' else ('-' if rep == 'Low' else '0')
            })

        # 2. Fact Checks
        if rule_results.get('fact_checking'):
            factors.append({
                'factor': 'Fact Checks',
                'value': f"{len(rule_results['fact_checking'])} found",
                'weight': f"{int(self.weights.get('fact_check', 0) * 100)}%",
                'impact': 'Variable'
            })

        # 3. Entities
        n_ent = len(nlp_results.get('named_entities', []))
        if n_ent > 0:
            factors.append({
                'factor': 'Entity Presence',
                'value': f"{n_ent} entities",
                'weight': f"{int(self.weights.get('entity_presence', 0) * 100)}%",
                'impact': '+'
            })

        # 4. Sentiment
        sent = nlp_results.get('sentiment', {})
        if sent:
            factors.append({
                'factor': 'Sentiment Neutrality',
                'value': f"{sent.get('label')} ({sent.get('score', 0):.2f})",
                'weight': f"{int(self.weights.get('sentiment_neutrality', 0) * 100)}%",
                'impact': '-' if sent.get('score', 0) > 0.9 else '0'
            })

        # 5. GraphRAG Context
        graph_data = rule_results.get('graph_context_data', {})
        if graph_data.get('confidence', 0) > 0:
            graph_score = graph_data.get('combined_score', 0.5)
            impact = '+' if graph_score > 0.6 else ('-' if graph_score < 0.4 else '0')
            factors.append({
                'factor': 'Graph Context (History)',
                'value': f"Score: {graph_score:.2f}, Confidence: {graph_data.get('confidence', 0):.0%}",
                'weight': f"{int(self.weights.get('graph_context', 0) * 100)}%",
                'impact': impact,
                'history_count': graph_data.get('history_count', 0),
                'similar_count': graph_data.get('similar_count', 0)
            })

        return factors
