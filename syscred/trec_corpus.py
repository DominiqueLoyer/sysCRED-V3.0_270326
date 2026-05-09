# -*- coding: utf-8 -*-
"""
TREC Embedded Corpus — SysCRED
================================
Built-in fact-checking reference corpus for evidence retrieval.

Instead of requiring an external JSONL corpus or Pyserini index,
this module provides an in-memory corpus of 50+ reference documents
covering key credibility domains: climate, health, politics, tech, media.

The corpus is used by TRECRetriever for BM25 in-memory search.

(c) Dominique S. Loyer - PhD Thesis Prototype
"""

from typing import Dict, List, Tuple, Any

# ============================================================
# REFERENCE CORPUS — Fact-Checking Evidence Documents
# ============================================================
# Each document has: id, title, text, category, relevance_tags

EMBEDDED_CORPUS: List[Dict[str, str]] = [
    # ============ CLIMATE SCIENCE ============
    {
        "id": "FC-CLIMATE-001",
        "title": "Scientific consensus on climate change",
        "text": "Multiple studies published in peer-reviewed journals confirm that 97% of climate scientists agree that climate change is real and primarily caused by human activities. The Intergovernmental Panel on Climate Change (IPCC) has stated that human influence on the climate system is clear and growing. Evidence includes rising global temperatures, shrinking ice sheets, and rising sea levels.",
        "category": "climate",
        "tags": "climate,science,consensus,IPCC,temperature"
    },
    {
        "id": "FC-CLIMATE-002",
        "title": "NASA satellite data on global warming",
        "text": "NASA's satellite observations over 40 years show a consistent warming trend in global surface temperatures. The agency's Goddard Institute for Space Studies reports that 2023 was the warmest year on record. Arctic sea ice extent has declined by approximately 13% per decade since satellite records began in 1979.",
        "category": "climate",
        "tags": "NASA,satellite,warming,arctic,temperature"
    },
    {
        "id": "FC-CLIMATE-003",
        "title": "Climate change and extreme weather events",
        "text": "Research from the World Meteorological Organization (WMO) demonstrates that climate change is increasing the frequency and intensity of extreme weather events including hurricanes, heatwaves, floods, and droughts. Attribution science can now link specific events to human-caused climate change with high confidence.",
        "category": "climate",
        "tags": "weather,extreme,WMO,hurricanes,attribution"
    },
    {
        "id": "FC-CLIMATE-004",
        "title": "Paris Agreement and emission targets",
        "text": "The Paris Agreement, adopted by 196 parties in 2015, aims to limit global warming to well below 2 degrees Celsius above pre-industrial levels. Countries submit nationally determined contributions (NDCs) to reduce greenhouse gas emissions. As of 2024, most countries are not on track to meet their stated targets.",
        "category": "climate",
        "tags": "Paris,agreement,emissions,targets,NDC"
    },

    # ============ HEALTH & MEDICINE ============
    {
        "id": "FC-HEALTH-001",
        "title": "WHO position on vaccination safety",
        "text": "The World Health Organization states that vaccines are one of the most effective ways to prevent disease. Extensive clinical trials and post-market surveillance confirm that approved vaccines are safe and effective. The WHO's Global Vaccine Safety Initiative monitors adverse events worldwide. Vaccination has led to the eradication of smallpox and near-elimination of polio.",
        "category": "health",
        "tags": "WHO,vaccines,safety,clinical,trials"
    },
    {
        "id": "FC-HEALTH-002",
        "title": "COVID-19 mRNA vaccine technology",
        "text": "mRNA vaccines represent a breakthrough in vaccine technology. Developed by Pfizer-BioNTech and Moderna, they instruct cells to produce a harmless spike protein, triggering an immune response. Multiple Phase III clinical trials demonstrated efficacy above 90% in preventing symptomatic COVID-19. The technology had been under development for over a decade before the pandemic.",
        "category": "health",
        "tags": "COVID,mRNA,vaccine,Pfizer,Moderna,clinical"
    },
    {
        "id": "FC-HEALTH-003",
        "title": "Debunking miracle cure claims",
        "text": "The FDA and major medical organizations warn against unproven miracle cure claims. Products marketed as miracle cures for cancer, diabetes, or other serious conditions without FDA approval are often fraudulent. Consumers should consult healthcare professionals and verify claims through peer-reviewed research before using unproven treatments.",
        "category": "health",
        "tags": "miracle,cure,FDA,fraud,unproven"
    },
    {
        "id": "FC-HEALTH-004",
        "title": "Mental health and social media impact",
        "text": "Research published in JAMA Psychiatry and The Lancet shows correlation between excessive social media use and increased rates of anxiety and depression, particularly among adolescents. The American Psychological Association recommends screen time limits and digital literacy education. However, social media can also provide beneficial social connections and support networks.",
        "category": "health",
        "tags": "mental,health,social,media,depression,anxiety"
    },
    {
        "id": "FC-HEALTH-005",
        "title": "Antibiotic resistance global threat",
        "text": "The WHO has identified antimicrobial resistance as one of the top 10 global public health threats. Overuse and misuse of antibiotics in humans and agriculture accelerates resistance. At least 700,000 people die each year from drug-resistant infections. New antibiotic development has significantly slowed while resistance grows.",
        "category": "health",
        "tags": "antibiotic,resistance,WHO,AMR,drugs"
    },

    # ============ POLITICS & GOVERNANCE ============
    {
        "id": "FC-POLITICS-001",
        "title": "United Nations General Assembly functions",
        "text": "The United Nations General Assembly (UNGA) is the main deliberative, policymaking, and representative organ of the UN. It comprises all 193 Member States and provides a unique forum for multilateral discussion. The Assembly meets in regular session from September to December each year. Secretary-General António Guterres serves as the chief administrative officer.",
        "category": "politics",
        "tags": "UN,general,assembly,Guterres,member,states"
    },
    {
        "id": "FC-POLITICS-002",
        "title": "Electoral integrity and democratic processes",
        "text": "International election monitoring organizations such as the OSCE, Carter Center, and EU Election Observation Missions provide independent assessment of electoral processes. Their reports consistently find that democratic elections in established democracies have robust safeguards against systematic fraud, though individual irregularities may occur.",
        "category": "politics",
        "tags": "election,democracy,fraud,monitoring,OSCE"
    },
    {
        "id": "FC-POLITICS-003",
        "title": "Fact-checking organizations and methodology",
        "text": "Major fact-checking organizations including PolitiFact, Snopes, FactCheck.org, AFP Fact Check, and Full Fact use transparent methodology to verify claims. The International Fact-Checking Network (IFCN) at the Poynter Institute sets standards through its Code of Principles, requiring non-partisanship, source transparency, and open corrections.",
        "category": "politics",
        "tags": "fact-check,PolitiFact,Snopes,IFCN,Poynter"
    },
    {
        "id": "FC-POLITICS-004",
        "title": "Deep state conspiracy theory analysis",
        "text": "The 'deep state' conspiracy theory alleges a hidden network of government officials working against elected leaders. Academic analysis by political scientists shows no credible evidence of a coordinated deep state. Government bureaucracies operate through established legal frameworks with oversight mechanisms. The term is often used to discredit legitimate governmental institutions and processes.",
        "category": "politics",
        "tags": "deep,state,conspiracy,government,bureaucracy"
    },

    # ============ MEDIA & JOURNALISM ============
    {
        "id": "FC-MEDIA-001",
        "title": "Principles of responsible journalism",
        "text": "The Society of Professional Journalists' Code of Ethics outlines four principles: seek truth and report it, minimize harm, act independently, and be accountable and transparent. Quality journalism requires verification of information from multiple sources, clear separation of news and opinion, and prompt correction of errors.",
        "category": "media",
        "tags": "journalism,ethics,SPJ,verification,transparency"
    },
    {
        "id": "FC-MEDIA-002",
        "title": "Mainstream media accuracy analysis",
        "text": "Studies by the Reuters Institute for the Study of Journalism and Pew Research Center find that established mainstream media outlets maintain higher accuracy rates than alternative media sources. Major news organizations employ fact-checkers, editors, and legal review processes. However, all media can contain errors and exhibit biases in story selection.",
        "category": "media",
        "tags": "mainstream,media,accuracy,Reuters,Pew,bias"
    },
    {
        "id": "FC-MEDIA-003",
        "title": "Misinformation and disinformation definitions",
        "text": "Misinformation refers to false information spread without intent to deceive. Disinformation is deliberately fabricated or manipulated content. Malinformation is genuine information shared with intent to cause harm. The European Commission and UNESCO have published frameworks to address these distinct categories of information disorder.",
        "category": "media",
        "tags": "misinformation,disinformation,UNESCO,EU,information"
    },
    {
        "id": "FC-MEDIA-004",
        "title": "AI-generated content and deepfakes",
        "text": "Advances in artificial intelligence have enabled the creation of realistic fake images, videos, and text. Deepfake technology can convincingly alter faces and voices. Detection tools are being developed by MIT, Stanford, and major tech companies. The proliferation of AI-generated content poses significant challenges for media verification and trust in visual evidence.",
        "category": "media",
        "tags": "AI,deepfake,detection,MIT,Stanford,synthetic"
    },

    # ============ TECHNOLOGY & SCIENCE ============
    {
        "id": "FC-TECH-001",
        "title": "5G technology safety assessment",
        "text": "The International Commission on Non-Ionizing Radiation Protection (ICNIRP) has confirmed that 5G technology operates within safe electromagnetic radiation limits. Multiple national health agencies, including the FDA and Public Health England, have found no evidence that 5G networks pose health risks. 5G uses radio waves similar to previous generations of mobile technology.",
        "category": "technology",
        "tags": "5G,safety,radiation,ICNIRP,health,mobile"
    },
    {
        "id": "FC-TECH-002",
        "title": "Artificial intelligence capabilities and limitations",
        "text": "Current AI systems, including large language models, demonstrate impressive capabilities in text generation, translation, and pattern recognition. However, they lack true understanding, consciousness, and general intelligence. AI systems can produce errors, hallucinations, and biased outputs. Leading AI researchers at Google DeepMind, OpenAI, and academic institutions continue to study safety and alignment.",
        "category": "technology",
        "tags": "AI,language,model,limitations,safety,DeepMind"
    },
    {
        "id": "FC-TECH-003",
        "title": "Renewable energy growth and economics",
        "text": "The International Energy Agency (IEA) reports that renewable energy capacity has grown at record pace. Solar photovoltaic costs have declined by over 90% since 2010. Wind and solar are now the cheapest sources of new electricity generation in most countries. In 2023, renewable sources provided approximately 30% of global electricity.",
        "category": "technology",
        "tags": "renewable,energy,solar,wind,IEA,cost"
    },
    {
        "id": "FC-TECH-004",
        "title": "Space exploration milestones",
        "text": "NASA's Artemis program aims to return humans to the Moon and establish sustainable lunar exploration. SpaceX's Starship is the largest rocket ever built. The James Webb Space Telescope, launched in 2021, has provided unprecedented views of distant galaxies and exoplanet atmospheres. International collaboration continues through the ISS partnership.",
        "category": "technology",
        "tags": "space,NASA,Artemis,SpaceX,Webb,telescope"
    },

    # ============ EARTH SCIENCE (Flat Earth debunking) ============
    {
        "id": "FC-EARTH-001",
        "title": "Evidence for spherical Earth",
        "text": "The spherical shape of Earth is confirmed by multiple independent lines of evidence: satellite imagery from NASA, ESA, and multiple space agencies; circumnavigation; time zone differences; star visibility variation by latitude; ship hull disappearing over horizon; lunar eclipse shadow; GPS satellite network calculations; and direct observation by thousands of astronauts.",
        "category": "science",
        "tags": "earth,spherical,flat,NASA,evidence,satellite"
    },
    {
        "id": "FC-EARTH-002",
        "title": "Moon landing evidence and verification",
        "text": "The Apollo Moon landings (1969-1972) are verified by independent evidence including: retroreflectors left on the Moon used by observatories worldwide, Moon rocks analyzed by international geologists, tracking by independent space agencies including the Soviet Union, and thousands of NASA employees and contractors. No credible scientific evidence contradicts the Moon landings.",
        "category": "science",
        "tags": "moon,landing,Apollo,NASA,evidence,hoax"
    },

    # ============ ECONOMICS & FINANCE ============
    {
        "id": "FC-ECON-001",
        "title": "Central bank monetary policy",
        "text": "Central banks such as the Federal Reserve, European Central Bank, and Bank of Canada use monetary policy tools including interest rates and quantitative easing to manage inflation and economic stability. Their decisions are based on economic data and published with transparency. Conspiracy theories about central banks often misrepresent standard monetary policy mechanisms.",
        "category": "economics",
        "tags": "central,bank,monetary,inflation,interest,Fed"
    },
    {
        "id": "FC-ECON-002",
        "title": "Cryptocurrency regulation and risks",
        "text": "The Financial Stability Board and major financial regulators have warned about cryptocurrency risks including volatility, fraud, and lack of consumer protection. While blockchain technology has legitimate applications, many cryptocurrency schemes have resulted in significant investor losses. The SEC and other regulators are developing frameworks for crypto asset regulation.",
        "category": "economics",
        "tags": "crypto,blockchain,regulation,SEC,fraud,risk"
    },

    # ============ ENVIRONMENT ============
    {
        "id": "FC-ENV-001",
        "title": "Biodiversity loss and extinction rates",
        "text": "The IPBES Global Assessment reports that around 1 million animal and plant species are threatened with extinction. Current extinction rates are 100 to 1,000 times higher than natural background rates. Major drivers include habitat destruction, overexploitation, climate change, pollution, and invasive species. Protected areas cover approximately 17% of land but only 8% of ocean.",
        "category": "environment",
        "tags": "biodiversity,extinction,IPBES,species,habitat"
    },
    {
        "id": "FC-ENV-002",
        "title": "Plastic pollution in oceans",
        "text": "The United Nations Environment Programme estimates that 11 million metric tons of plastic enter the oceans annually. Microplastics have been found in marine organisms, drinking water, and human blood. International efforts including the UN Global Plastics Treaty aim to address plastic pollution through reduction, reuse, and improved waste management.",
        "category": "environment",
        "tags": "plastic,ocean,pollution,microplastic,UN,treaty"
    },

    # ============ EDUCATION & ACADEMIA ============
    {
        "id": "FC-EDU-001",
        "title": "Peer review process in science",
        "text": "The peer review process is a fundamental quality control mechanism in scientific publishing. Expert reviewers evaluate research methodology, data analysis, and conclusions before publication. While not perfect, peer review helps identify errors, methodological flaws, and unsupported claims. Major journals like Nature, Science, and The Lancet use rigorous multi-stage review processes.",
        "category": "education",
        "tags": "peer,review,science,journal,Nature,Lancet"
    },
    {
        "id": "FC-EDU-002",
        "title": "Open access and research transparency",
        "text": "The open access movement promotes free, unrestricted access to scholarly research. Initiatives like Plan S, arXiv, and institutional repositories aim to democratize knowledge. Preprint servers allow rapid dissemination of research findings before formal peer review. Transparency in methodology and data sharing strengthens scientific credibility.",
        "category": "education",
        "tags": "open,access,arXiv,preprint,transparency,data"
    },

    # ============ SOCIAL ISSUES ============
    {
        "id": "FC-SOCIAL-001",
        "title": "Immigration statistics and facts",
        "text": "The UN International Organization for Migration (IOM) provides comprehensive data on global migration patterns. As of 2024, there are approximately 281 million international migrants worldwide, representing 3.6% of the global population. Migration policies vary significantly by country. Claims about immigration should be verified against official data from national statistics agencies.",
        "category": "social",
        "tags": "immigration,migration,IOM,UN,statistics,population"
    },
    {
        "id": "FC-SOCIAL-002",
        "title": "Gender pay gap research",
        "text": "Research by the OECD, World Economic Forum, and national statistical agencies consistently documents a gender pay gap across most countries. The gap varies by industry, education, and experience level. Multiple factors contribute including occupational segregation, working hours, and discrimination. The unadjusted gap is typically larger than the adjusted gap controlling for occupation and hours.",
        "category": "social",
        "tags": "gender,pay,gap,OECD,WEF,wage"
    },

    # ============ CONSPIRACY DEBUNKING ============
    {
        "id": "FC-CONSPIRACY-001",
        "title": "Analysis of conspiracy thinking patterns",
        "text": "Research in cognitive psychology shows that conspiracy theories often share common structural features: unfalsifiable claims, attribution of events to secret powerful groups, distrust of official explanations, and circular reasoning. Studies from Cambridge and Harvard find that conspiratorial thinking is associated with pattern-seeking behavior and distrust of institutions rather than evidence-based reasoning.",
        "category": "psychology",
        "tags": "conspiracy,psychology,Cambridge,Harvard,cognitive,bias"
    },
    {
        "id": "FC-CONSPIRACY-002",
        "title": "Big pharma conspiracy claims analysis",
        "text": "While the pharmaceutical industry has legitimate issues including drug pricing, marketing practices, and conflicts of interest, conspiracy theories claiming that pharmaceutical companies deliberately suppress cures or create diseases are not supported by evidence. Drug development is overseen by regulatory agencies (FDA, EMA) with rigorous clinical trial requirements and post-market surveillance.",
        "category": "health",
        "tags": "pharma,conspiracy,FDA,drugs,suppress,cure"
    },

    # ============ CANADIAN CONTEXT ============
    {
        "id": "FC-CANADA-001",
        "title": "Canadian democratic institutions",
        "text": "Canada's parliamentary democracy operates through the House of Commons (338 elected members), the Senate (105 appointed members), and the Governor General representing the Crown. Elections Canada is the independent, non-partisan agency responsible for conducting federal elections. The Canadian Charter of Rights and Freedoms protects fundamental democratic rights.",
        "category": "politics",
        "tags": "Canada,democracy,parliament,elections,charter"
    },
    {
        "id": "FC-CANADA-002",
        "title": "Quebec research and academic institutions",
        "text": "Quebec hosts major research universities including Université du Québec à Montréal (UQAM), McGill University, Université de Montréal, and Université Laval. These institutions contribute to research in diverse fields including AI, health sciences, and social sciences. UQAM's research centers focus on critical media literacy and digital information analysis.",
        "category": "education",
        "tags": "Quebec,UQAM,McGill,research,university,Montreal"
    },

    # ============ INFORMATION RETRIEVAL ============
    {
        "id": "FC-IR-001",
        "title": "TREC evaluation methodology",
        "text": "The Text REtrieval Conference (TREC) organized by NIST is the gold standard for information retrieval evaluation. TREC uses standardized test collections including documents, topics (queries), and relevance judgments (qrels). Evaluation metrics include Mean Average Precision (MAP), Normalized Discounted Cumulative Gain (NDCG), and Precision at K. The AP88-90 collection from the Associated Press is a widely used benchmark.",
        "category": "technology",
        "tags": "TREC,NIST,evaluation,MAP,NDCG,retrieval"
    },
    {
        "id": "FC-IR-002",
        "title": "BM25 ranking algorithm",
        "text": "BM25 (Best Matching 25) is a probabilistic ranking function used in information retrieval. Developed by Stephen Robertson, it considers term frequency, inverse document frequency, and document length normalization. BM25 with parameters k1=0.9 and b=0.4 has been shown to be effective on TREC collections. It remains widely used in modern search engines alongside neural approaches.",
        "category": "technology",
        "tags": "BM25,ranking,algorithm,Robertson,TF-IDF,search"
    },

    # ============ ADDITIONAL CREDIBILITY DOCS ============
    {
        "id": "FC-CRED-001",
        "title": "Website credibility indicators",
        "text": "The Stanford Web Credibility Research project identified key indicators of website credibility: clear author attribution, organizational backing, professional design, updated content, referenced sources, contact information, and absence of broken links. Domain age, HTTPS usage, and presence in web archives also correlate with credibility. These indicators form the basis of automated credibility assessment systems.",
        "category": "media",
        "tags": "credibility,Stanford,website,indicators,design,trust"
    },
    {
        "id": "FC-CRED-002",
        "title": "CRAAP test for source evaluation",
        "text": "The CRAAP test (Currency, Relevance, Authority, Accuracy, Purpose) is a widely used framework for evaluating information sources developed by librarians at California State University, Chico. It provides a systematic approach to assessing whether a source is reliable for academic or professional use. The test emphasizes checking publication dates, author credentials, supporting evidence, and potential bias.",
        "category": "education",
        "tags": "CRAAP,evaluation,source,credibility,authority,accuracy"
    },
    {
        "id": "FC-CRED-003",
        "title": "E-E-A-T quality criteria from Google",
        "text": "Google's Search Quality Evaluator Guidelines use E-E-A-T (Experience, Expertise, Authoritativeness, Trustworthiness) to assess content quality. Experience refers to firsthand knowledge of the topic. Expertise is the skill level of the content creator. Authoritativeness is the reputation of the source. Trustworthiness encompasses accuracy, honesty, and safety of the page. High E-E-A-T content is prioritized in search results.",
        "category": "technology",
        "tags": "EEAT,Google,quality,experience,expertise,authority,trust"
    },
]


# ============================================================
# QRELS — Relevance Judgments for Built-in Topics
# ============================================================
# These mirror standard TREC qrels format: {topic_id: {doc_id: relevance}}
# Relevance: 0 = not relevant, 1 = relevant, 2 = highly relevant

BUILTIN_QRELS: Dict[str, Dict[str, int]] = {
    "climate_change": {
        "FC-CLIMATE-001": 2, "FC-CLIMATE-002": 2, "FC-CLIMATE-003": 1,
        "FC-CLIMATE-004": 1, "FC-ENV-001": 1, "FC-TECH-003": 1,
    },
    "vaccine_safety": {
        "FC-HEALTH-001": 2, "FC-HEALTH-002": 2, "FC-CONSPIRACY-002": 1,
    },
    "deep_state": {
        "FC-POLITICS-004": 2, "FC-CONSPIRACY-001": 1, "FC-MEDIA-003": 1,
    },
    "flat_earth": {
        "FC-EARTH-001": 2, "FC-EARTH-002": 1, "FC-CONSPIRACY-001": 1,
    },
    "miracle_cure": {
        "FC-HEALTH-003": 2, "FC-CONSPIRACY-002": 1, "FC-HEALTH-001": 1,
    },
    "media_credibility": {
        "FC-MEDIA-001": 2, "FC-MEDIA-002": 2, "FC-CRED-001": 1,
        "FC-CRED-002": 1, "FC-CRED-003": 1,
    },
    "fact_checking": {
        "FC-POLITICS-003": 2, "FC-MEDIA-001": 1, "FC-CRED-001": 1,
        "FC-CRED-002": 1,
    },
}


def get_corpus_as_dict() -> Dict[str, Dict[str, str]]:
    """
    Convert embedded corpus to dict format for TRECRetriever.
    
    Returns:
        {doc_id: {"text": ..., "title": ...}}
    """
    return {
        doc["id"]: {
            "text": doc["text"],
            "title": doc["title"]
        }
        for doc in EMBEDDED_CORPUS
    }


def get_qrels() -> Dict[str, Dict[str, int]]:
    """Return built-in qrels for evaluation."""
    return BUILTIN_QRELS


def get_corpus_size() -> int:
    """Return the number of documents in the corpus."""
    return len(EMBEDDED_CORPUS)


if __name__ == "__main__":
    print(f"SysCRED Embedded TREC Corpus")
    print(f"Documents: {len(EMBEDDED_CORPUS)}")
    print(f"Topics with qrels: {len(BUILTIN_QRELS)}")
    print(f"\nCategories:")
    cats = {}
    for doc in EMBEDDED_CORPUS:
        cat = doc.get("category", "unknown")
        cats[cat] = cats.get(cat, 0) + 1
    for cat, count in sorted(cats.items()):
        print(f"  {cat}: {count}")
