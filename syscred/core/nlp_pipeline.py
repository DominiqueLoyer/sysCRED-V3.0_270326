# -*- coding: utf-8 -*-
"""
NLP Pipeline Module - SysCRED v3.0
====================================
Handles all NLP/ML model loading and analysis.

Extracted from verification_system.py to reduce God Object complexity.

(c) Dominique S. Loyer - PhD Thesis Prototype
Citation Key: loyerModelingHybridSystem2025
"""

import re
from typing import Optional, Dict, Any

# Transformers and ML
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import numpy as np
    from lime.lime_text import LimeTextExplainer
    HAS_ML = True
except ImportError:
    HAS_ML = False
    print("Warning: ML libraries not fully installed. Run: pip install transformers torch lime numpy")

try:
    HAS_SBERT = True
except ImportError:
    HAS_SBERT = False
    print("Warning: sentence-transformers not installed. Semantic coherence will use heuristics.")


class NLPPipeline:
    """
    NLP analysis pipeline for credibility verification.
    
    Manages ML model loading and provides:
    - Sentiment analysis with LIME explanations
    - Bias detection (ML or heuristic)
    - Named Entity Recognition
    - Semantic coherence scoring
    """

    def __init__(self, load_models: bool = True):
        """
        Initialize NLP pipeline.
        
        Args:
            load_models: Whether to load ML models (disable for testing)
        """
        self.sentiment_pipeline = None
        self.ner_pipeline = None
        self.bias_tokenizer = None
        self.bias_model = None
        self.coherence_model = None
        self.explainer = None

        if load_models and HAS_ML:
            self._load_ml_models()

    def _load_ml_models(self):
        """Load ML models for NLP analysis."""
        print("[SysCRED] Loading ML models (this may take a moment)...")

        try:
            # Sentiment analysis - modèle ultra-léger
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=-1,
                model_kwargs={"low_cpu_mem_usage": True}
            )
            print("[SysCRED] ✓ Sentiment model loaded (distilbert-base)")
        except Exception as e:
            print(f"[SysCRED] ✗ Sentiment model failed: {e}")

        try:
            # NER pipeline - modèle plus léger
            self.ner_pipeline = pipeline(
                "ner",
                model="dslim/bert-base-NER",
                aggregation_strategy="simple",
                device=-1,
                model_kwargs={"low_cpu_mem_usage": True}
            )
            print("[SysCRED] ✓ NER model loaded (dslim/bert-base-NER)")
        except Exception as e:
            print(f"[SysCRED] ✗ NER model failed: {e}")

        try:
            # Bias detection - modèle plus léger si possible
            bias_model_name = "typeform/distilbert-base-uncased-mnli"
            self.bias_tokenizer = AutoTokenizer.from_pretrained(bias_model_name)
            self.bias_model = AutoModelForSequenceClassification.from_pretrained(bias_model_name)
            print("[SysCRED] ✓ Bias model loaded (distilbert-mnli)")
        except Exception as e:
            print(f"[SysCRED] ✗ Bias model failed: {e}. Using heuristics.")

        try:
            # Semantic Coherence - modèle MiniLM (déjà léger)
            if HAS_SBERT:
                from sentence_transformers import SentenceTransformer
                self.coherence_model = SentenceTransformer('all-MiniLM-L6-v2')
                print("[SysCRED] ✓ Coherence model loaded (SBERT MiniLM)")
        except Exception as e:
            print(f"[SysCRED] ✗ Coherence model failed: {e}")

        try:
            # LIME explainer
            self.explainer = LimeTextExplainer(class_names=['NEGATIVE', 'POSITIVE'])
            print("[SysCRED] ✓ LIME explainer loaded")
        except Exception as e:
            print(f"[SysCRED] ✗ LIME explainer failed: {e}")

    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Perform NLP-based analysis using ML models.
        
        Args:
            text: Preprocessed text to analyze
            
        Returns:
            Dictionary with NLP analysis results
        """
        results = {
            'sentiment': None,
            'sentiment_explanation': None,
            'bias_analysis': {'score': None, 'label': 'Unavailable'},
            'named_entities': [],
            'coherence_score': None
        }

        if not text:
            results['sentiment'] = {'label': 'Neutral', 'score': 0.5}
            return results

        # 1. Sentiment analysis with LIME explanation
        if self.sentiment_pipeline:
            try:
                main_pred = self.sentiment_pipeline(text[:512])[0]
                results['sentiment'] = main_pred

                if self.explainer:
                    def predict_proba(texts):
                        if isinstance(texts, str):
                            texts = [texts]
                        predictions = self.sentiment_pipeline(list(texts))
                        probs = []
                        for pred in predictions:
                            if pred['label'] == 'POSITIVE':
                                probs.append([1 - pred['score'], pred['score']])
                            else:
                                probs.append([pred['score'], 1 - pred['score']])
                        return np.array(probs)

                    explanation = self.explainer.explain_instance(
                        text[:512], predict_proba, num_features=6, num_samples=500
                    )
                    results['sentiment_explanation'] = explanation.as_list()
            except Exception as e:
                print(f"[NLP] Sentiment error: {e}")
                results['sentiment'] = {'label': 'Error', 'score': 0.0}

        # 2. Bias analysis
        results['bias_analysis'] = self._analyze_bias(text)

        # 3. Named Entity Recognition
        if self.ner_pipeline:
            try:
                entities = self.ner_pipeline(text[:512])
                results['named_entities'] = entities
            except Exception as e:
                print(f"[NLP] NER error: {e}")

        # 4. Semantic Coherence
        results['coherence_score'] = self._calculate_coherence(text)

        return results

    def _analyze_bias(self, text: str) -> Dict[str, Any]:
        """Analyze text for bias using ML or heuristics."""
        # Method 1: ML Model
        if self.bias_model and self.bias_tokenizer:
            try:
                import torch
                inputs = self.bias_tokenizer(
                    text[:512], return_tensors="pt",
                    truncation=True, max_length=512, padding=True
                )
                with torch.no_grad():
                    logits = self.bias_model(**inputs).logits
                probs = torch.softmax(logits, dim=1)[0]
                bias_score = probs[1].item()

                label = " biased" if bias_score > 0.5 else "Non-biased"
                return {'score': bias_score, 'label': label, 'method': 'ML (d4data)'}
            except Exception as e:
                print(f"[NLP] ML Bias error: {e}")

        # Method 2: Heuristics
        biased_words = [
            'radical', 'extremist', 'disgraceful', 'shameful', 'corrupt',
            'insane', 'idiot', 'disaster', 'propaganda', 'dictator',
            'puppet', 'regime', 'tyrant', 'treason', 'traitor'
        ]
        text_lower = text.lower()
        count = sum(1 for w in biased_words if w in text_lower)
        score = min(1.0, count * 0.15)
        label = "Potentially Biased" if score > 0.3 else "Neutral"
        return {'score': score, 'label': label, 'method': 'Heuristic'}

    def _calculate_coherence(self, text: str) -> float:
        """Calculate semantic coherence score."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.split()) > 3]

        if len(sentences) < 2:
            return 0.7  # Default to neutral/good for short text

        # Method 1: SBERT Semantic Similarity
        if self.coherence_model and HAS_SBERT:
            try:
                from sentence_transformers import util
                embeddings = self.coherence_model.encode(sentences[:10])
                sims = []
                for i in range(len(embeddings) - 1):
                    sim = util.pytorch_cos_sim(embeddings[i], embeddings[i + 1])
                    sims.append(sim.item())
                return sum(sims) / len(sims) if sims else 0.5
            except Exception as e:
                print(f"[NLP] SBERT error: {e}")

        # Method 2: Heuristic (Sentence Length Variance & Repetition)
        lengths = [len(s.split()) for s in sentences]
        avg_len = sum(lengths) / len(lengths)
        variance = sum((l - avg_len) ** 2 for l in lengths) / len(lengths)

        score = 0.8
        if variance > 100:
            score -= 0.2
        if avg_len < 5:
            score -= 0.2

        return max(0.0, score)
