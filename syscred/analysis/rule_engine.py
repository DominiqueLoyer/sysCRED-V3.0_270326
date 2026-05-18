# -*- coding: utf-8 -*-
"""
Rule Engine Module - SysCRED v3.0
===================================
Symbolic rule-based analysis for credibility verification.
Extracted from verification_system.py.
(c) Dominique S. Loyer - PhD Thesis Prototype
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass


@dataclass
class ExternalDataView:
    """Lightweight view of external data for rule analysis (decoupled from api_clients)."""
    source_reputation: str = "Unknown"
    domain_age_days: Optional[int] = None
    domain_info_registrar: Optional[str] = None
    domain_info_domain: Optional[str] = None
    domain_info_success: bool = False
    fact_checks: List[Dict[str, str]] = None

    def __post_init__(self):
        if self.fact_checks is None:
            self.fact_checks = []

    @classmethod
    def from_external_data(cls, ext_data) -> 'ExternalDataView':
        """Convert from api_clients.ExternalData to lightweight view."""
        fc_list = []
        for fc in getattr(ext_data, 'fact_checks', []):
            fc_list.append({
                'claim': getattr(fc, 'claim', ''),
                'rating': getattr(fc, 'rating', ''),
                'publisher': getattr(fc, 'publisher', ''),
                'url': getattr(fc, 'url', ''),
            })
        di = getattr(ext_data, 'domain_info', None)
        return cls(
            source_reputation=getattr(ext_data, 'source_reputation', 'Unknown'),
            domain_age_days=getattr(ext_data, 'domain_age_days', None),
            domain_info_registrar=getattr(di, 'registrar', None) if di else None,
            domain_info_domain=getattr(di, 'domain', None) if di else None,
            domain_info_success=getattr(di, 'success', False) if di else False,
            fact_checks=fc_list,
        )


class RuleEngine:
    """
    Performs rule-based analysis using symbolic reasoning.
    Analyzes linguistic markers, source metadata, timeliness,
    and fact-checking results.
    """

    SENSATIONAL_WORDS = [
        'shocking', 'revealed', 'conspiracy', 'amazing', 'secret',
        'breakthrough', 'miracle', 'unbelievable', 'exclusive', 'urgent'
    ]
    CERTAINTY_WORDS = [
        'verified', 'authentic', 'credible', 'proven', 'fact',
        'confirmed', 'official', 'legitimate', 'established'
    ]
    DOUBT_WORDS = [
        'hoax', 'false', 'fake', 'unproven', 'rumor', 'allegedly',
        'claim', 'debunked', 'misleading', 'disputed'
    ]

    def analyze(self, text: str, external_data) -> Dict[str, Any]:
        """
        Perform rule-based analysis.
        
        Args:
            text: Preprocessed text
            external_data: ExternalData (api_clients) or ExternalDataView
        """
        # Convert to lightweight view if needed
        if not isinstance(external_data, ExternalDataView):
            ed = ExternalDataView.from_external_data(external_data)
        else:
            ed = external_data

        results = {
            'linguistic_markers': {},
            'source_analysis': {},
            'timeliness_flags': [],
            'fact_checking': []
        }

        # 1. Linguistic markers
        text_lower = text.lower()
        results['linguistic_markers']['sensationalism'] = sum(
            1 for w in self.SENSATIONAL_WORDS if w in text_lower)
        results['linguistic_markers']['certainty'] = sum(
            1 for w in self.CERTAINTY_WORDS if w in text_lower)
        results['linguistic_markers']['doubt'] = sum(
            1 for w in self.DOUBT_WORDS if w in text_lower)

        # 2. Source analysis
        results['source_analysis']['reputation'] = ed.source_reputation
        results['source_analysis']['domain_age_days'] = ed.domain_age_days
        results['source_analysis']['registrar'] = ed.domain_info_registrar
        results['source_analysis']['domain'] = ed.domain_info_domain

        # 3. Timeliness
        if ed.domain_age_days is not None:
            if ed.domain_age_days < 180:
                results['timeliness_flags'].append('Source domain is relatively new (<6 months)')
            elif ed.domain_age_days < 365:
                results['timeliness_flags'].append('Source domain is less than 1 year old')

        # 4. Fact checking
        for fc in ed.fact_checks:
            results['fact_checking'].append(fc)

        return results
