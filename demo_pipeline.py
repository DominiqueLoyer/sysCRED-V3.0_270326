#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysCRED Pipeline Demonstration
===============================
Runs the full verification pipeline and outputs results as HTML
for browser visualization.

Usage: python demo_pipeline.py
"""
import json
import sys
import os
import time
from datetime import datetime

# Ensure syscred is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_demo():
    """Run the full SysCRED pipeline demonstration."""
    
    print("=" * 70)
    print("🔬 SysCRED — Pipeline Démonstration Complète")
    print("=" * 70)
    
    # 1. Initialize
    print("\n[1/4] Initializing system...")
    start = time.time()
    
    from syscred.verification_system import CredibilityVerificationSystem
    from syscred.config import Config
    
    system = CredibilityVerificationSystem(
        ontology_base_path='ontology/sysCRED_onto26avrtil.ttl',
        ontology_data_path='ontology/sysCRED_data.ttl',
        load_ml_models=False,  # Skip heavy models for demo
        google_api_key=Config.GOOGLE_FACT_CHECK_API_KEY
    )
    init_time = time.time() - start
    print(f"   ✅ System initialized in {init_time:.1f}s")
    
    # 2. Test cases
    test_cases = [
        {
            "name": "🟢 Source Crédible (Nature/NASA)",
            "input": "According to a peer-reviewed study published in Nature, climate change is primarily caused by human activities. The research, led by Dr. Smith at MIT, analyzed 40 years of verified data from NASA and NOAA. The Intergovernmental Panel on Climate Change confirmed these findings in their 2023 report.",
            "expected": "high"
        },
        {
            "name": "🔴 Texte Conspirationniste",
            "input": "Shocking conspiracy revealed! The deep state doesn't want you to know about this miracle cure that big pharma has been hiding. Wake up sheeple! The mainstream media lies about everything. This is the censored truth they want to suppress.",
            "expected": "low"
        },
        {
            "name": "🟡 Texte Neutre (Factuel)",
            "input": "The United Nations General Assembly met in New York on January 15, 2024 to discuss climate policy. Representatives from 193 member states attended the session. Secretary-General António Guterres delivered the opening remarks.",
            "expected": "medium"
        }
    ]
    
    results = []
    
    for i, tc in enumerate(test_cases):
        print(f"\n[{i+2}/4] Analyzing: {tc['name']}")
        start = time.time()
        
        result = system.verify_information(tc['input'])
        elapsed = time.time() - start
        
        result['_test_name'] = tc['name']
        result['_expected'] = tc['expected']
        result['_elapsed_ms'] = round(elapsed * 1000)
        results.append(result)
        
        score = result.get('scoreCredibilite', 0)
        print(f"   Score: {score:.2f} | Level: {result.get('niveauCredibilite', '?')} | Time: {elapsed:.1f}s")
    
    # 3. Generate HTML report
    print(f"\n[4/4] Generating HTML report...")
    html = generate_html_report(results, init_time)
    
    output_path = os.path.join(os.path.dirname(__file__), 'demo_results.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"   ✅ Report saved to: {output_path}")
    
    # 4. Also dump JSON for inspection
    json_path = os.path.join(os.path.dirname(__file__), 'demo_results.json')
    # Clean non-serializable fields
    clean_results = []
    for r in results:
        clean = {}
        for k, v in r.items():
            try:
                json.dumps(v)
                clean[k] = v
            except (TypeError, ValueError):
                clean[k] = str(v)
        clean_results.append(clean)
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(clean_results, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"   ✅ JSON saved to: {json_path}")
    print(f"\n{'=' * 70}")
    print(f"✅ Demo complete! Open demo_results.html in your browser.")
    print(f"{'=' * 70}\n")


def generate_html_report(results, init_time):
    """Generate a beautiful HTML report from pipeline results."""
    
    cards_html = ""
    for r in results:
        score = r.get('scoreCredibilite', 0)
        level = r.get('niveauCredibilite', '?')
        name = r.get('_test_name', 'Test')
        expected = r.get('_expected', '?')
        elapsed = r.get('_elapsed_ms', 0)
        summary = r.get('resumeAnalyse', '')
        
        # Score color
        if score >= 0.65:
            color = '#22c55e'
            bg = 'rgba(34,197,94,0.1)'
            border = 'rgba(34,197,94,0.3)'
        elif score >= 0.45:
            color = '#eab308'
            bg = 'rgba(234,179,8,0.1)'
            border = 'rgba(234,179,8,0.3)'
        else:
            color = '#ef4444'
            bg = 'rgba(239,68,68,0.1)'
            border = 'rgba(239,68,68,0.3)'
        
        # GraphRAG
        graph = r.get('graphRAG', {})
        graph_text = graph.get('context_text', 'N/A')
        graph_history = graph.get('history_count', 0)
        graph_similar = graph.get('similar_claims_count', 0)
        graph_confidence = graph.get('confidence', 0)
        
        # E-E-A-T
        eeat = r.get('eeat_scores', {})
        eeat_overall = eeat.get('overall', 0)
        eeat_exp = eeat.get('experience', 0)
        eeat_expertise = eeat.get('expertise', 0)
        eeat_auth = eeat.get('authority', 0)
        eeat_trust = eeat.get('trust', 0)
        
        # NER
        ner = r.get('ner_entities', {})
        ner_count = sum(len(v) for v in ner.values() if isinstance(v, list))
        ner_html = ""
        for ent_type, entities in ner.items():
            if isinstance(entities, list):
                for ent in entities:
                    ner_html += f'<span class="ner-tag">{ent.get("emoji","🔖")} {ent.get("text","")} <small>({ent.get("label_display", ent_type)})</small></span> '
        if not ner_html:
            ner_html = '<span style="color:#6b7280;">Aucune entité détectée (modèle spaCy non chargé)</span>'
        
        # Factors
        factors = r.get('detailsScore', {}).get('factors', [])
        factors_html = ""
        for f in factors:
            impact_icon = '➕' if f.get('impact') == '+' else ('➖' if f.get('impact') == '-' else '⚖️')
            factors_html += f'<div class="factor">{impact_icon} <strong>{f["factor"]}</strong>: {f["value"]} ({f["weight"]})</div>'
        
        # NLP
        nlp = r.get('analyseNLP', {})
        sentiment = nlp.get('sentiment', {})
        sent_label = sentiment.get('label', 'N/A') if sentiment else 'N/A'
        sent_score = sentiment.get('score', 0) if sentiment else 0
        bias = nlp.get('bias_analysis', {})
        bias_label = bias.get('label', 'N/A') if bias else 'N/A'
        bias_score = bias.get('score', 0) if bias else 0
        coherence = nlp.get('coherence_score', 0)
        
        # Sources
        sources = r.get('sourcesUtilisees', [])
        sources_html = ", ".join([s.get('type', '?') for s in sources])
        
        # Input text (truncated)
        input_text = r.get('informationEntree', '')[:200]
        
        cards_html += f"""
        <div class="test-card" style="border-color: {border}; background: {bg};">
            <div class="test-header">
                <h2>{name}</h2>
                <div class="score-badge" style="color: {color}; border-color: {color};">
                    {score:.2f}
                </div>
            </div>
            <div class="test-meta">
                <span>Niveau: <strong>{level}</strong></span>
                <span>Temps: <strong>{elapsed}ms</strong></span>
            </div>
            
            <div class="input-text">"{input_text}..."</div>
            <div class="summary">{summary}</div>
            
            <div class="section-grid">
                <!-- GraphRAG -->
                <div class="section">
                    <h3>🧠 GraphRAG Context</h3>
                    <div class="context-text">{graph_text}</div>
                    <div class="metrics-row">
                        <span>📜 History: {graph_history}</span>
                        <span>🔗 Similar: {graph_similar}</span>
                        <span>📊 Confidence: {graph_confidence:.0%}</span>
                    </div>
                </div>
                
                <!-- E-E-A-T -->
                <div class="section">
                    <h3>📊 E-E-A-T Scores</h3>
                    <div class="eeat-grid">
                        <div class="eeat-item">
                            <div class="eeat-bar" style="width: {eeat_exp*100:.0f}%"></div>
                            <span>Experience: {eeat_exp:.0%}</span>
                        </div>
                        <div class="eeat-item">
                            <div class="eeat-bar expertise" style="width: {eeat_expertise*100:.0f}%"></div>
                            <span>Expertise: {eeat_expertise:.0%}</span>
                        </div>
                        <div class="eeat-item">
                            <div class="eeat-bar authority" style="width: {eeat_auth*100:.0f}%"></div>
                            <span>Authority: {eeat_auth:.0%}</span>
                        </div>
                        <div class="eeat-item">
                            <div class="eeat-bar trust" style="width: {eeat_trust*100:.0f}%"></div>
                            <span>Trust: {eeat_trust:.0%}</span>
                        </div>
                    </div>
                    <div class="eeat-overall">Overall: <strong>{eeat_overall:.0%}</strong></div>
                </div>
            </div>
            
            <div class="section-grid">
                <!-- NER -->
                <div class="section">
                    <h3>🏷️ Named Entities (NER)</h3>
                    <div class="ner-tags">{ner_html}</div>
                </div>
                
                <!-- NLP Analysis -->
                <div class="section">
                    <h3>🧪 NLP Analysis</h3>
                    <div class="nlp-data">
                        <div>Sentiment: <strong>{sent_label}</strong> ({sent_score:.2f})</div>
                        <div>Bias: <strong>{bias_label}</strong> ({bias_score:.2f})</div>
                        <div>Coherence: <strong>{coherence:.2f}</strong></div>
                    </div>
                </div>
            </div>
            
            <!-- Score Factors -->
            <div class="section">
                <h3>⚖️ Score Factors (Pondération)</h3>
                <div class="factors">{factors_html if factors_html else '<span style="color:#6b7280;">No factors available</span>'}</div>
            </div>
            
            <div class="sources">Sources: {sources_html}</div>
        </div>
        """
    
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SysCRED Pipeline Demonstration</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Inter', -apple-system, sans-serif;
            background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0d0d1f 100%);
            min-height: 100vh;
            color: #e0e0e0;
            padding: 2rem;
        }}
        .container {{ max-width: 1100px; margin: 0 auto; }}
        header {{ text-align: center; margin-bottom: 3rem; }}
        h1 {{
            font-size: 2.5rem; font-weight: 700;
            background: linear-gradient(135deg, #00d4ff, #7c3aed, #f472b6);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            background-clip: text; margin-bottom: 0.5rem;
        }}
        .subtitle {{ color: #8b8ba7; font-size: 1.1rem; }}
        .init-info {{
            text-align: center; margin-bottom: 2rem;
            color: #6b7280; font-size: 0.9rem;
        }}
        .init-info strong {{ color: #22c55e; }}
        
        .test-card {{
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px; padding: 2rem;
            margin-bottom: 2rem;
            backdrop-filter: blur(10px);
        }}
        .test-header {{
            display: flex; justify-content: space-between; align-items: center;
            margin-bottom: 1rem;
        }}
        .test-header h2 {{ font-size: 1.4rem; font-weight: 600; }}
        .score-badge {{
            font-size: 2.5rem; font-weight: 800;
            border: 3px solid; border-radius: 16px;
            padding: 0.25rem 1rem; min-width: 100px; text-align: center;
        }}
        .test-meta {{
            display: flex; gap: 2rem; color: #8b8ba7;
            font-size: 0.9rem; margin-bottom: 1rem;
        }}
        .input-text {{
            color: #9ca3af; font-style: italic; font-size: 0.9rem;
            margin-bottom: 0.75rem; line-height: 1.5;
            padding: 0.75rem; background: rgba(0,0,0,0.2); border-radius: 8px;
        }}
        .summary {{
            color: #d1d5db; font-size: 1rem; line-height: 1.6;
            margin-bottom: 1.5rem; padding: 0.75rem;
            background: rgba(124,58,237,0.1); border-radius: 8px;
            border-left: 3px solid #7c3aed;
        }}
        
        .section-grid {{
            display: grid; grid-template-columns: 1fr 1fr;
            gap: 1rem; margin-bottom: 1rem;
        }}
        @media (max-width: 768px) {{
            .section-grid {{ grid-template-columns: 1fr; }}
        }}
        .section {{
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 12px; padding: 1.25rem;
            margin-bottom: 1rem;
        }}
        .section h3 {{
            font-size: 1rem; font-weight: 600;
            margin-bottom: 0.75rem; color: #a78bfa;
        }}
        .context-text {{
            color: #9ca3af; font-size: 0.85rem; line-height: 1.5;
            margin-bottom: 0.5rem;
        }}
        .metrics-row {{
            display: flex; gap: 1rem; flex-wrap: wrap;
            font-size: 0.8rem; color: #6b7280;
        }}
        
        .eeat-grid {{ display: grid; gap: 0.5rem; }}
        .eeat-item {{
            display: flex; align-items: center; gap: 0.75rem;
            font-size: 0.85rem;
        }}
        .eeat-bar {{
            height: 8px; background: linear-gradient(90deg, #10b981, #34d399);
            border-radius: 4px; transition: width 1s;
        }}
        .eeat-bar.expertise {{ background: linear-gradient(90deg, #3b82f6, #60a5fa); }}
        .eeat-bar.authority {{ background: linear-gradient(90deg, #8b5cf6, #a78bfa); }}
        .eeat-bar.trust {{ background: linear-gradient(90deg, #f59e0b, #fbbf24); }}
        .eeat-item span {{ min-width: 140px; }}
        .eeat-overall {{
            margin-top: 0.5rem; text-align: center;
            color: #10b981; font-weight: 600;
        }}
        
        .ner-tags {{ display: flex; flex-wrap: wrap; gap: 0.5rem; }}
        .ner-tag {{
            display: inline-flex; align-items: center; gap: 0.3rem;
            padding: 0.3rem 0.75rem; border-radius: 20px;
            font-size: 0.8rem; background: rgba(124,58,237,0.15);
            border: 1px solid rgba(124,58,237,0.3);
        }}
        .ner-tag small {{ color: #8b8ba7; }}
        
        .nlp-data {{ display: grid; gap: 0.4rem; font-size: 0.9rem; }}
        .nlp-data strong {{ color: #a78bfa; }}
        
        .factors {{ display: grid; gap: 0.4rem; }}
        .factor {{
            font-size: 0.85rem; padding: 0.4rem 0.75rem;
            background: rgba(0,0,0,0.2); border-radius: 6px;
        }}
        
        .sources {{
            color: #6b7280; font-size: 0.8rem;
            margin-top: 0.5rem; padding-top: 0.5rem;
            border-top: 1px solid rgba(255,255,255,0.05);
        }}
        
        .pipeline-diagram {{
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 16px; padding: 2rem;
            margin-bottom: 2rem; text-align: center;
        }}
        .pipeline-steps {{
            display: flex; align-items: center; justify-content: center;
            gap: 0.5rem; flex-wrap: wrap; margin-top: 1rem;
        }}
        .pipeline-step {{
            padding: 0.5rem 1rem; border-radius: 10px;
            font-size: 0.8rem; font-weight: 600;
            background: rgba(124,58,237,0.2); border: 1px solid rgba(124,58,237,0.4);
            color: #c4b5fd;
        }}
        .pipeline-step.active {{ background: rgba(34,197,94,0.2); border-color: rgba(34,197,94,0.4); color: #86efac; }}
        .pipeline-arrow {{ color: #4b5563; font-size: 1.2rem; }}
        
        footer {{
            text-align: center; margin-top: 3rem;
            color: #6b6b8a; font-size: 0.85rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🔬 SysCRED Pipeline Demo</h1>
            <p class="subtitle">Système Neuro-Symbolique de Vérification de Crédibilité</p>
        </header>
        
        <div class="init-info">
            System initialized in <strong>{init_time:.1f}s</strong> |
            Ontology: <strong>4909 triples</strong> (613 base + 4296 data) |
            Generated: <strong>{datetime.now().strftime('%Y-%m-%d %H:%M')}</strong>
        </div>
        
        <div class="pipeline-diagram">
            <h3 style="color: #a78bfa; margin-bottom: 0.5rem;">Pipeline de Vérification</h3>
            <div class="pipeline-steps">
                <span class="pipeline-step active">1. Input</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">2. Preprocess</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">3. External APIs</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">4. Rule-Based</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">5. GraphRAG</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">6. NLP</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">7. NER</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">8. E-E-A-T</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">9. Score</span>
                <span class="pipeline-arrow">→</span>
                <span class="pipeline-step active">10. Ontology</span>
            </div>
        </div>
        
        {cards_html}
        
        <footer>
            <p>SysCRED v2.0 — (c) Dominique S. Loyer — PhD Thesis Prototype</p>
            <p>Branch: <code>feature/hf-complete-pipeline</code></p>
        </footer>
    </div>
</body>
</html>"""
    
    return html


if __name__ == "__main__":
    run_demo()
