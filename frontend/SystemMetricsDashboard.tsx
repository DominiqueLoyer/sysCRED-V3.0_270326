import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Microscope, Search, Loader2, AlertTriangle, Quote, TrendingUp, BarChart as BarChartIcon } from 'lucide-react';

// --- INTERFACES ---

export interface SearchResult {
  title: string;
  url: string;
  snippet: string;
  metrics: SiteMetrics;
}

export interface SiteMetrics {
  relevanceScore: number; 
  precision: number;     
  recall: number;        
  tfidf: { term: string; score: number }[];
  domainAgeYears: number;
  authoritativeness: number; 
}

export interface AnalysisResponse {
  summary: string;
  results: SearchResult[];
}

// --- SERVICES (Gemini API Integration) ---

const fetchWithRetry = async (url: string, options: any, retries = 5) => {
  const delays = [1000, 2000, 4000, 8000, 16000];
  for (let i = 0; i < retries; i++) {
    try {
      const response = await fetch(url, options);
      if (!response.ok) {
        const errorText = await response.text();
        // Fail fast on 4xx errors (like 401 Unauthorized or 403 Forbidden)
        if (response.status >= 400 && response.status < 500) {
          throw new Error(`HTTP ${response.status}: ${errorText || 'Authentication/Client Error'}`);
        }
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error: any) {
      // Don't retry if it's a 4xx client error
      if (error.message && error.message.includes('HTTP 4')) {
        throw error;
      }
      if (i === retries - 1) throw error;
      await new Promise(resolve => setTimeout(resolve, delays[i]));
    }
  }
};

class GeminiService {
  async searchAndAnalyze(query: string): Promise<AnalysisResponse> {
    const apiKey = ""; // API key is injected by the environment
    const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key=${apiKey}`;

    const systemPrompt = `You are an expert Information Retrieval (IR) evaluator and web credibility analyst. 
    The user will provide a search query. Simulate 3-4 highly realistic web search results for this query based on your knowledge.
    Then, evaluate these results as if you are a TREC system returning IR metrics.
    
    For each result, estimate the following metrics based on the content's apparent quality, your knowledge of the domain, and the query context:
    - relevanceScore (0.0 to 1.0)
    - precision (0.0 to 1.0)
    - recall (0.0 to 1.0)
    - authoritativeness (0.0 to 1.0) - How credible is the source?
    - domainAgeYears (integer, 1 to 30) - Estimate the age of the domain.
    - tfidf (Array of 4 key terms with scores between 0.0 and 1.0)
    
    Provide a brief, analytical summary of the overall search landscape for this query.`;

    const schema = {
      type: "OBJECT",
      properties: {
        summary: { type: "STRING" },
        results: {
          type: "ARRAY",
          items: {
            type: "OBJECT",
            properties: {
              title: { type: "STRING" },
              url: { type: "STRING" },
              snippet: { type: "STRING" },
              metrics: {
                type: "OBJECT",
                properties: {
                  relevanceScore: { type: "NUMBER" },
                  precision: { type: "NUMBER" },
                  recall: { type: "NUMBER" },
                  authoritativeness: { type: "NUMBER" },
                  domainAgeYears: { type: "NUMBER" },
                  tfidf: {
                    type: "ARRAY",
                    items: {
                      type: "OBJECT",
                      properties: {
                        term: { type: "STRING" },
                        score: { type: "NUMBER" }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    };

    const payload = {
      contents: [{ parts: [{ text: `Query: "${query}"` }] }],
      systemInstruction: { parts: [{ text: systemPrompt }] },
      // Removed tools: [{ google_search: {} }] to prevent 401/403 permission issues
      generationConfig: {
        responseMimeType: "application/json",
        responseSchema: schema,
      }
    };

    const data = await fetchWithRetry(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const responseText = data?.candidates?.[0]?.content?.parts?.[0]?.text;
    if (!responseText) {
      throw new Error("No valid response from Gemini");
    }

    return JSON.parse(responseText) as AnalysisResponse;
  }
}

// --- COMPONENTS ---

interface MetricCardProps {
  label: string;
  value: number; // 0-1 for progress bar
  displayValue?: string; // Optional custom string to display (e.g., "12Y")
  suffix?: string; // Optional suffix (defaults to %)
  color?: string;
}

const MetricCard: React.FC<MetricCardProps> = ({ label, value, displayValue, suffix = '%', color }) => {
  const getDisplayColor = () => {
    const l = label.toLowerCase();
    if (l === 'authority') return 'bg-orange-500';
    if (l === 'domain age') return 'bg-emerald-500';
    if (color) return color;
    
    switch (l) {
      case 'relevance': return 'bg-blue-500';
      case 'precision': return 'bg-purple-500';
      case 'recall': return 'bg-pink-500';
      default: return 'bg-blue-600';
    }
  };

  const percentage = Math.min(100, Math.max(0, value * 100));
  const displayColor = getDisplayColor();
  const finalDisplay = displayValue !== undefined ? displayValue : `${(value * 100).toFixed(0)}${suffix}`;
  
  return (
    <div className="flex flex-col gap-1.5 w-full group/metric">
      <div className="flex justify-between items-center text-[10px] font-bold tracking-wider uppercase text-slate-500 group-hover/metric:text-slate-400 transition-colors">
        <span>{label}</span>
        <span className="text-slate-300">{finalDisplay}</span>
      </div>
      <div className="h-1.5 w-full bg-slate-800/50 rounded-full overflow-hidden border border-slate-800">
        <div 
          className={`h-full ${displayColor} transition-all duration-700 ease-out shadow-[0_0_10px_rgba(0,0,0,0.3)]`} 
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};

// ... (Rest of components from user code) ...
