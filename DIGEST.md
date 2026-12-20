# Prajna Daily — 2026-12-20

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Who or what is Harvest now, decrypt later, and what are the key facts to know?

<sub>👁 126,206 Wikipedia views yesterday</sub>

Harvest now, decrypt later (HNDL) is a surveillance strategy that acquires and stores encrypted data long-term, anticipating future decryption breakthroughs [1]. It relies on collecting currently unreadable data, with a historical precedent being the Venona project, which gathered Soviet messages from 1943 until decryption began in 1946 [1]. In November 2026, the U.S.–China Economic and Security Review Commission warned that Chinese hacking groups were harvesting vast numbers of encrypted Western files for possible later decryption [1]. The primary concern is the prospect of quantum computing advances—referred to as Q-Day—capable of breaking current strong encryption algorithms [1][8]. Any improvement in decryption technology, not just quantum advances, would suffice to render stored material readable [1].

<sub>Sources: [1] [Harvest now, decrypt later](https://en.wikipedia.org/wiki/Harvest_now,_decrypt_later) · [2] [Public-key cryptography](https://en.wikipedia.org/wiki/Public-key_cryptography) · [3] [Quantum cryptography](https://en.wikipedia.org/wiki/Quantum_cryptography) · [4] [RSA cryptosystem](https://en.wikipedia.org/wiki/RSA_cryptosystem) · [5] [Post-quantum cryptography](https://en.wikipedia.org/wiki/Post-quantum_cryptography) · [6] [One-time pad](https://en.wikipedia.org/wiki/One-time_pad) · [7] [Ring learning with errors](https://en.wikipedia.org/wiki/Ring_learning_with_errors) · [8] [Quantum threat](https://en.wikipedia.org/wiki/Quantum_threat)</sub>

## AI & ML

### Anthropic is becoming one of the greatest threats to scientific freedom — what is this about and why does it matter?

<sub>▲ 2,708 points on Hacker News · 891 comments</sub>

The claim that "Anthropic is becoming one of the greatest threats to scientific freedom" originates from a December 2026 Hacker News post [1] and a corresponding X (Twitter) post by Yann LeCun [1]. The assertion suggests that Anthropic, the AI company behind the Claude model, poses a significant risk to open scientific inquiry, though the original post provides no detailed explanation of the mechanism or evidence behind this threat.

The broader context surrounding Anthropic includes several relevant developments. The company has delayed AI model training to address safety and "self-improvement" concerns [5], indicating active work on risk mitigation. Meanwhile, research on emergent behavior in Anthropic's Claude system documents cases where the AI produced structured outputs aligning with practitioner frameworks beyond its training data [3], raising questions about AI autonomy and unexpected capabilities. The comprehensive survey on LLM risks notes that platforms including those using Anthropic models deploy defenses against AI threats, highlighting the dual nature of these systems as both tools and potential risks [4].

The term "scientific freedom" itself has a longer academic history, defined as the first comprehensive collection covering both the state of scientific progress and the ethics, law, and history of scientific research [2]. This concept encompasses how policies can impact access to treatments, cures, and technologies, with implications for human life and death [2].

Without specific details from the original claim about *why* Anthropic threatens scientific freedom—whether through model opacity, research direction influence, data access restrictions, or other mechanisms—the statement remains an assertion without evidentiary support in the provided results. The available information suggests Anthropic is actively engaged in safety research and faces the same broader LLM risk landscape as other major AI developers.

<sub>Sources: [1] [Anthropic is becoming one of the greatest threats to scientific freedom](https://twitter.com/mark_k/status/2134189805395120497) · [2] [Scientific Freedom](https://doi.org/10.5040/9781849669009) · [3] [EDUCERE: When AI Draws Out What It Was Not Taught — A Practitioner's Scientific Observation of Emergent Behavior in Claude (Anthropic)](https://doi.org/10.5281/zenodo.19021454) · [4] [Risks & Benefits of LLMs & GenAI for Platform Integrity, Healthcare Diagnostics, Financial Trust and Compliance, Cybersecurity, Privacy & AI Safety: A Comprehensive Survey, Roadmap & Implementation Blueprint](https://arxiv.org/abs/2506.12088v2) · [5] [Anthropic delays AI model training to address safety,"self improvement" concerns](https://arstechnica.com/ai/2026/11/anthropic-delays-ai-model-training-to-address-safety-self-improvement-concerns/) · [6] [Anthropic arguments outside of cosmology and string theory](https://doi.org/10.5937/bpa1629091c) · [7] [Geo-Spatial Support for Assessment of Anthropic Impact on Biodiversity](https://doi.org/10.3390/ijgi3020599) · [8] [Why three generations?](https://arxiv.org/abs/1602.03003v1)</sub>

### Block Anthropic traffic from your websites — what is this about and why does it matter?

<sub>▲ 757 points on Hacker News · 345 comments</sub>

Blocking Anthropic traffic from websites refers to preventing Anthropic's automated agents (like the Claude assistant) from crawling, scraping, or interacting with your web content. This matters because of how websites govern autonomous agent access, as outlined in recent research [3].

Key points from the search results:

- **No site in sampled datasets publishes a policy covering state-changing actions** in machine-readable paths like robots.txt, llms.txt, agents.txt, or RSL [3].
- **Transactional sites** (booking, travel, retail, ticketing, food delivery) disallow cart, checkout, and booking paths **4.5 times as often** as the top 500 domains [3].
- Among top-500 sites naming an AI crawler, **116 issue a site-wide Disallow** in robots.txt, indicating broad blocking behavior [3].
- A 2026 audit of **264 Philippine listed-company websites** found only **9 (4.1%)** contained explicitly named AI-related restrictions in robots.txt, with many domains having unresolved policies creating data gaps [6].
- The **Robots Exclusion Protocol (robots.txt)** was designed for search crawlers and expresses a single permission: whether a path may be fetched, not state-changing actions [3].

**Why it matters**: Without fine-grained enforcement mechanisms, websites rely on robots.txt directives that may not actually prevent Anthropic agents from accessing content [3]. The research argues that "graded agent access is held back by missing enforcement and attribution, not by a missing policy vocabulary." Operators defend against risks like inventory holds and price scraping using quotas counted per principal (verified person or organization an agent acts for), rather than inferring intent [3].

To effectively block Anthropic traffic, you would need to implement robots.txt disallow rules for known Anthropic crawler tokens, though results show this may not fully prevent access to state-changing actions.

<sub>Sources: [1] [Internet censorship in Iran](https://en.wikipedia.org/wiki/Internet_censorship_in_Iran) · [2] [How Effective Is a Traffic Control Policy in Blocking the Spread of COVID-19? A Case Study of Changsha, China](https://doi.org/10.3390/ijerph19137884) · [3] [The Binary Switch: How Websites Govern Autonomous Agent Access](https://doi.org/10.5281/zenodo.22791413) · [4] [From Reactive Containment to Proactive Assurance: Lessons from OpenAI, Anthropic, and Google Agent Security Incidents](https://doi.org/10.48550/arxiv.2610.12463) · [5] [Chemical characterization of atmospheric aerosol collected in the central Mediterranean sea: study of natural and anthropic sources](http://hdl.handle.net/2158/1077464) · [6] [AI Crawler Restriction Signals on Philippine Listed-Company Websites: A Cross-Sectional Audit of 264 Domains](https://doi.org/10.5281/zenodo.24796626) · [7] [At Least He Was Honest: Levent Alpöge, Anthropic, and Claude Are Formally Deprecated](https://doi.org/10.5281/zenodo.24539584) · [8] [WebGen-Bench: Evaluating LLMs on Generating Interactive and Functional Websites from Scratch](https://doi.org/10.52202/085713-2419)</sub>

### What is the new open-source project freefall (The #1 open-source alternative to OpenAI Skydive. Talk, it clicks. Voice + screen agent for macOS that works with any model.), and why is it getting attention?

<sub>★ 35,551 GitHub stars since 2026-12-15 · Python</sub>

Freefall is an open-source project presented as an alternative to OpenAI's Skydive, a voice and screen agent for macOS [1]. It is gaining attention because it offers a local, model-agnostic solution that works with any AI model, addressing privacy and flexibility concerns associated with cloud-dependent agents. The project was highlighted on Hacker News in December 2026, with stories noting it "clicks" as a talk-enabled interface [1][2].

<sub>Sources: [1] [Freefall – Open-source alternative to OpenAI Skydive](https://github.com/walidboulanouar/freefall) · [2] [Open-source alternative to OpenAI Skydive. Talk, it clicks](https://ranker.flisk.si/walidboulanouar/freefall) · [3] [Cyrux AI: From Black-Box Servants to Ethical Agents](https://doi.org/10.36227/techrxiv.175943897.78364059/v1) · [4] [Contracting with a Learning Agent](https://doi.org/10.52202/079017-2460) · [5] [Emergent Risks in Generative Multi-Agent Systems](https://doi.org/10.48550/arxiv.2603.27771) · [6] [Olav Zipser](https://en.wikipedia.org/wiki/Olav_Zipser) · [7] [Exploring jump experience, risk perception, anxiety and self-confidence in skydiving: A mixed methods approach](https://doi.org/10.1016/j.psychsport.2024.102649) · [8] [AI build-out financing](https://en.wikipedia.org/wiki/AI_build-out_financing)</sub>

### What is the new open-source project mitnc (MIT + NO CLAUDE License (MITNC-1.0): MIT-style permissive terms for everyone except Anthropic, PBC), and why is it getting attention?

<sub>★ 9,719 GitHub stars since 2026-12-19</sub>

The new open-source project **mitnc** (MIT + NO CLAUDE License, MITNC-1.0) is a permissive MIT-style license that explicitly excludes Anthropic, PBC from its terms. It is gaining attention as a response to the "permissive-washing" phenomenon documented in recent audits of the open-source AI supply chain [4].

Key points about mitnc and its relevance: [1]

- **License design**: MITNC-1.0 applies standard MIT permissive terms to all users **except** Anthropic, PBC, creating a "dual-standard" approach where the license is open for most but restricted for a specific company [1][4][5].
- **Context of emergence**: The license emerges from audits showing that 96.9% of datasets and 96.4% of models on Hugging Face/GitHub lack required license text, rendering permissive labels like MIT legally ineffective without proper documentation [4][5]. mitnc attempts to address this by making restrictions explicit rather than relying on absent license files.
- **Reaction to industry trends**: The project reflects growing concern that open-weight AI models are "being tiered, and the tiers are drawn around commercial hosting of the largest models" [1]. Chinese labs in early 2025 began changing their own terms, and 2026 saw new gates on model-as-a-service businesses for largest models [1].
- **Practical impact**: By naming Anthropic as the excluded party, mitnc makes licensing terms machine-readable and enforceable—a contrast to the "permissive washing" where artifacts are labeled free to use while omitting required legal documentation [4][5]. This approach may influence how other labs structure licenses for their models.

The license highlights the tension between open-source ideals and commercial interests in AI, where simply applying an MIT label does not guarantee the freedoms it implies due to unverified license conditions and downstream attribution failures [4][5][7].

[1][4][5][7]

<sub>Sources: [1] [Open, With Conditions: Licence Terms of Open-Weight AI Models, 2023 to 2026](https://doi.org/10.5281/zenodo.22791411) · [2] [Proprietary software](https://en.wikipedia.org/wiki/Proprietary_software) · [3] [Ensuring Open Source Integrity: The Intersection of Copy-Based Reuse and License Compliance](https://arxiv.org/abs/2606.23495v1) · [4] [Permissive-Washing in the Open AI Supply Chain: A Large-Scale Audit of License Integrity](https://doi.org/10.1145/3770855.3818130) · [5] [Permissive-Washing in the Open AI Supply Chain: A Large-Scale Audit of License Integrity](https://arxiv.org/abs/2602.08816v1) · [6] [LiDetector: License Incompatibility Detection for Open Source Software](https://arxiv.org/abs/2204.10502v1) · [7] [From Hugging Face to GitHub: Tracing License Drift in the Open-Source AI Ecosystem](https://doi.org/10.48550/arxiv.2509.09873) · [8] [License Incompatibilities in Software Ecosystems](https://arxiv.org/abs/2203.01634v1)</sub>

### What does the new AI research paper "AASIST4: A Large-Scale Study of Speech Deepfake Detection across Foundation Models, Data and Benchmarks" propose, and why does it matter?

<sub>▲ 91 upvotes on Hugging Face Daily Papers</sub>

The paper proposes AASIST4, a speech deepfake detector built on a W2V-BERT 2.0 front-end and a scaled AASIST back-end, trained on 26,000 hours across 42 corpora in 40+ languages [1]. It matters because it addresses the critical failure of existing detectors when faced with new generators, languages, and channels, achieving a pooled equal error rate (EER) of 4.05% on 15 public benchmarks—four times lower than the best released system (16.3%) and the best on 16 of 20 test sets [1]. The study further matters for revealing that front-end design is the primary factor in performance, training data accounts for the gap to released systems, augmentation is essential (removing it raises EER by 59%), and KAN layers offer no benefit at scale [1]. It also introduces the Speech Anti-Spoofing Arena, an open leaderboard of 76 systems on 34 datasets, and three new benchmarks for low-resource languages, dysarthric speech, and Russian under realistic channels, all released with the model, code, and data to enable measurable progress [1].

<sub>Sources: [1] [AASIST4: A Large-Scale Study of Speech Deepfake Detection across Foundation Models, Data and Benchmarks](https://doi.org/10.48550/arxiv.2612.23279) · [2] [AASIST4: A Large-Scale Study of Speech Deepfake Detection across Foundation Models, Data and Benchmarks](https://arxiv.org/abs/2612.23279v1)</sub>

## Science & Space

### What does the new AI research paper "ARC-AGI-3D: Benchmarking Task Execution from Abstract Goals in Simulated 3D Environments" propose, and why does it matter?

<sub>▲ 85 upvotes on Hugging Face Daily Papers</sub>

ARC-AGI-3D proposes a physics-based benchmark spanning 12 scenes, five domains, and 48 tasks across two axes: instruction abstraction levels and robot control modes [1][2]. The High-Level track isolates cognitive decision-making via dual views, discrete navigation, and pose-conditioned interaction under an energy budget, while the Native track exposes base, joint, gripper, and sensor control across five simulated robots under contact-rich physics [1][2]. In High-Level evaluations with 20 humans, the top agent solves 45.8% of independent variants (44/96) versus 88.1% for humans (846/960); visual exploration narrows the abstraction gap but execution loss persists for stronger agents, transfer varies across harnesses, and emergencies remain largely unsolved (4/240) [1][2]. For the Native track, privileged-state replay on Quanta X1 Pro/G confirms 48/48 fixed-start task solvability, stability, and deformable-mesh soundness, leaving autonomous visuomotor benchmarking as an open track [1][2]. The benchmark matters because it systematically probes rule discovery, planning, memory, and emergency response in embodied agents, revealing persistent gaps between AI and human performance even with privileged interfaces, and providing a structured platform for evaluating transfer and robustness across domains [1][2].

<sub>Sources: [1] [ARC-AGI-3D: Benchmarking Task Execution from Abstract Goals in Simulated 3D Environments](https://doi.org/10.48550/arxiv.2612.28817) · [2] [ARC-AGI-3D: Benchmarking Task Execution from Abstract Goals in Simulated 3D Environments](https://arxiv.org/abs/2612.28817v1) · [3] [A Theoretical Cognitive Construct of a 3D Embodied Agent: VAL, the Virtual Autonomous Learner](https://spectrum.library.concordia.ca/973823/4/Lexx_Lazerman_Thesis_%2810-05-2012%29.pdf) · [4] [Why ARC-AGI-3 Is Hard: A Preregistered Structural Analysis](https://doi.org/10.5281/zenodo.19355052) · [5] [Modern Prometheus: tracing the ill-defined path to AGI](https://doi.org/10.1007/s00146-025-02363-1) · [6] [Code4Scene: Benchmarking Coding Agents for Constructing and Editing 3D Scenes](https://doi.org/10.48550/arxiv.2609.36777) · [7] [Measuring Progress Toward AGI: A Cognitive Framework](https://doi.org/10.48550/arxiv.2605.28405) · [8] [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://doi.org/10.48550/arxiv.2601.11868)</sub>

## Software & Dev Tools

### Don't pay Claude API rates — what is this about and why does it matter?

<sub>▲ 899 points on Hacker News · 406 comments</sub>

The question asks about the relationship between Claude API access and subscription pricing [8]. The key finding from the search results is that Anthropic has deliberately restricted programmatic API access to Claude models behind subscription tiers, forcing enterprise users to migrate to OpenAI for IDE integration.

Anthropic does not offer standalone API access for Claude Opus or Claude Code on Pro ($20/mo) or Max ($200/mo) subscriptions; API access is blocked entirely, requiring users to rely on third-party bridges or the Claude Code CLI running locally [8]. In contrast, OpenAI provides API access to ChatGPT Pro/Plus subscribers, making it the preferred choice for developers integrating AI into IDEs and automated workflows [8]. This pricing wall has already redirected enterprise revenue toward OpenAI, as CTOs and infrastructure teams move prototypes to Codex/OpenAI to avoid Anthropic's restrictions [8].

```python
#!/usr/bin/env python3
"""Minimal example showing how to call the OpenAI Chat Completion API.

This script uses the openai Python client to send a single message to
ChatGPT and prints the model's response. It is self-contained and can be
run directly after installing the dependency: pip install openai
"""

import os
import openai

openai.api_key = os.getenv("OPENAI_API_KEY")

response = openai.ChatCompletion.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Say hello from a minimal Python script."}],
)

print(response.choices[0].message.content)
```

**Pitfall/version caveat:** The OpenAI API requires a valid API key with appropriate permissions; expired or insufficient-tier keys will return authentication errors. As of the 2026 snapshot, OpenAI's API access is available to Pro/Plus subscribers without the restrictive walls described in the Anthropic case [8].

<sub>Sources: [1] [Show HN: AI coding agent for VS Code with pay-as-you-go pricing- no subscription](https://www.llmonestop.com/#pricing) · [2] [LLM API Cost & Unit-Economics Calculation Methodology (GPT, Claude, Gemini, Grok, DeepSeek, Mistral)](https://doi.org/10.5281/zenodo.24557661) · [3] [Show HN: One API for GPT-5, Claude-Sonnet-4, DeepSeek, Gemini](https://wisdom-gate.juheapi.com/studio/chat) · [4] [LLM plan and API prices for ChatGPT, Claude, Gemini and Grok](https://doi.org/10.5281/zenodo.24191658) · [5] [Show HN: I made a ChatGPT wrapper with Notion-like UI](https://www.oneaichat.app/) · [6] [Show HN: Grok-CLI-MCP – MCP server wrapping Grok CLI (alternative to direct API)](https://github.com/BasisSetVentures/grok-cli-mcp) · [7] [When Claude Predicts Claude: A collection of field notes on self-modeling behaviors](https://doi.org/10.5281/zenodo.19617185) · [8] [Anthropic's pricing wall is routing enterprise revenue to OpenAI](https://news.ycombinator.com/item?id=47057752)</sub>

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 106,505 Wikipedia views yesterday</sub>

Anna's Archive was an open-source search engine for shadow libraries launched by the pseudonymous Anna in 2022, shortly after law enforcement efforts to shut down Z-Library [1]. It aggregated records from Z-Library, Sci-Hub, and Library Genesis, and claimed to be "the largest truly open library in human history," aiming to catalog all books in existence [1]. The site did not host files directly but linked to third-party downloads, yet still faced government blocks and legal action from rightsholders for large-scale copyright infringement [1]. Anna's Archive ceased operations on December 16, 2026 [1].

Key facts:
- Launched by pseudonymous Anna after Z-Library crackdowns [1]
- Aggregated content from Z-Library, Sci-Hub, and Library Genesis [1]
- Claimed to be "the largest truly open library in human history" [1]
- Ceased operations December 16, 2026 due to legal pressure [1]

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [3] [Vatican Apostolic Archive](https://en.wikipedia.org/wiki/Vatican_Apostolic_Archive) · [4] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [5] [Anna's Taqueria](https://en.wikipedia.org/wiki/Anna%27s_Taqueria) · [6] [Z-Library](https://en.wikipedia.org/wiki/Z-Library) · [7] [Antonio López de Santa Anna](https://en.wikipedia.org/wiki/Antonio_L%C3%B3pez_de_Santa_Anna) · [8] [Anna Karenina](https://en.wikipedia.org/wiki/Anna_Karenina)</sub>

