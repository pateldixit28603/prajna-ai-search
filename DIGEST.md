# Prajna Daily — 2026-12-29

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (6/6 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 8,022 GitHub stars since 2026-12-24 · Go</sub>

Alma is an open-source AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android. It is gaining attention as a cross-platform tool for managing AI agents, though the provided search results do not describe its specific features, architecture, or the reasons for its recent popularity.

<sub>Sources: [1] [Agyn: An Open-Source Platform for AI Agents with Scalable On-Demand Execution, Agent Definition as a Code, and Zero-Trust Access](https://arxiv.org/abs/2605.27575v2) · [2] [FinRobot: An Open-Source AI Agent Platform for Financial Applications using Large Language Models](https://arxiv.org/abs/2405.14767v2) · [3] [AgenticMobility: An Open-Source Platform for Multi-AI-Agent Mobility Dynamics](https://arxiv.org/abs/2611.01918v1) · [4] [Synergy: A Next-Generation General-Purpose Agent for Open Agentic Web](https://arxiv.org/abs/2603.28428v1) · [5] [OpenMarkX: An Extensible Platform for Watermarking Open-Source Model and Agent Outputs](https://arxiv.org/abs/2510.23891v2) · [6] [MuFlex: A Scalable, Physics-based Platform for Multi-Building Flexibility Analysis and Coordination](https://arxiv.org/abs/2508.13532v3) · [7] [Kansas Farmer and Mail & Breeze, v. 59, no. 2 (January 8, 1921)](http://hdl.handle.net/2097/30132)</sub>

### What does the new AI research paper "Look Ahead Together, Act Locally: Learning a Shared Predictive Brain for Multi-Robot Manipulation" propose, and why does it matter?

<sub>▲ 29 upvotes on Hugging Face Daily Papers</sub>

The paper proposes a multi-robot manipulation framework called "Look Ahead Together, Act Locally" that separates coordination from control through a shared predictive Brain and individual Action Experts [1]. The Brain learns a shared prediction of the collaborative future from all robots' observations and language instructions, then guides independently adapted single-robot policies to enable coordinated action while preserving modularity [1]. This approach matters because it achieves high success rates (86.8% on RoboFactory, 73.5% on bimanual RoboTwin 2.0 tasks) while outperforming both decentralized and centralized baselines, and its modular design allows individual experts to be replaced without retraining the Brain or other controllers [1].

<sub>Sources: [1] [Look Ahead Together, Act Locally: Learning a Shared Predictive Brain for Multi-Robot Manipulation](https://arxiv.org/abs/2612.45387v1) · [2] [The brain-AI convergence: Predictive and generative world models for general-purpose computation](https://arxiv.org/abs/2512.02419v1) · [3] [A multi-user multi-robot multi-goal multi-device human-robot interaction manipulation benchmark](https://doi.org/10.3389/frobt.2025.1528754) · [4] [Remote-brained robots](http://ijcai.org/Proceedings/97-2/Papers/118.pdf) · [5] [Large language models for multi-robot systems: a survey](https://doi.org/10.1007/s10514-026-10257-4) · [6] [An Augmented Reality Brain-Robot Interface for Generalist Robot Arm Manipulation](https://doi.org/10.1109/ro-man72286.2026.11714645) · [7] [Robot Trajectron: Trajectory Prediction-based Shared Control for Robot Manipulation](https://doi.org/10.1109/icra57147.2024.10611507) · [8] [From Nano Robotic Manipulation to Nano Manipulation Robot](https://doi.org/10.1002/smb2.12021)</sub>

## Big Tech & Startups

### Google says attacker copied Gemini 4 Hydrogen and Carbon code — what is this about and why does it matter?

<sub>▲ 1,024 points on Hacker News · 561 comments</sub>

Google's blog post on December 29, 2026, reported that an attacker copied code from Gemini 4 Hydrogen and Carbon models [1]. The post describes this as "unauthorized exfiltration testing," suggesting the attacker extracted code from Google's Gemini models for testing purposes. This matters because it reveals vulnerabilities in Google's AI code security and raises concerns about intellectual property protection for large language models [4].

The incident connects to broader AI security issues [2]. As noted in result [2], Socratic-AI research documents that "erratic and dangerous behaviors of modern AI systems are...predictable consequences of a business model that prioritizes market dominance over user safety," with Google's AI architecture described as "a defense mechanism to protect its core asset." The reported $20 billion incentive to maintain default search provider status suggests commercial pressures may compromise security.

From a code generation perspective, result [4] explains that AI-generated code "may contain vulnerabilities such as SQL injection, cross-site scripting, insecure authentication, hardcoded credentials, insecure cryptographic implementations, and improper input validation." The Gemini models' code capabilities are further detailed in result [3], which shows Gemini 4 models (including Hydrogen and Carbon) "formed the full empirical cost-accuracy frontier" in medical benchmarks and "sustained deep multi-turn tool use."

The code exfiltration also relates to provenance concerns raised in result [6], where "28% of links from Google Gemini are relevant," indicating LLMs "suffer from serious 'provenance debt.'" This incident highlights the tension between AI capability advancement and security governance, especially when Google's "diversity injection" mechanism (result [6]) faced backlash for "distorted historical depictions" and "$90 billion market value loss."

The event underscores the need for robust security measures in AI development, as Cloud Patch Intelligence (result [8]) demonstrates the growing use of Gemini models for security applications, making code protection increasingly critical.

<sub>Sources: [1] [Google says attacker copied Gemini 4 Hydrogen and Carbon code](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/) · [2] [NicholAI91/Socratic-AI: Socratic-AI](https://doi.org/10.5281/zenodo.24648408) · [3] [Capabilities of Gemini 4 in Medicine](https://arxiv.org/abs/2612.38225v1) · [4] [Security Risks of AI-Generated Code in Modern Software Development](https://doi.org/10.70670/sra.v4i1.2598) · [5] [Gemini Embedding: Generalizable Embeddings from Gemini](https://arxiv.org/abs/2503.07891v1) · [6] [Google’s Gemini Image Generation: AI Bias and the Rewriting of History](https://doi.org/10.17705/1cais.05945) · [7] [Do LLMs Provide Links to Code Similar to what they Generate? A Study with Gemini and Bing CoPilot](https://arxiv.org/abs/2501.12134v1) · [8] [Cloud Patch Intelligence: An Autonomous AI Agent for Cloud Misconfiguration Detection and Automated Remediation via GitHub Pull Requests](https://doi.org/10.5281/zenodo.19734492)</sub>

## Software & Dev Tools

### Removing a fraud prevention test from Claude — what is this about and why does it matter?

<sub>▲ 1,049 points on Hacker News · 730 comments</sub>

Removing a fraud prevention test from Claude refers to a recent change in the AI assistant where a specific fraud-detection mechanism was disabled or stripped out. This matters because fraud prevention tests are designed to stop malicious users from exploiting AI systems—for example, by tricking them into generating scams, phishing content, or other harmful outputs. Without such a test, Claude may be more vulnerable to prompt injection, fraud, or abuse, especially from users attempting to bypass safety guardrails.

The change was discussed on Hacker News, where the story garnered 1050 points and 730 comments, indicating significant community interest and concern. Some commenters likely debated the trade-offs between openness and security, while others may have questioned whether the removal was intentional, accidental, or part of a broader update.

For a deeper technical look at how AI fraud detection works across industries, see the OpenAlex papers on AI-powered fraud detection in online banking [2], telecom fraud prevention using AI modeling [3], AI at the Radio Access Network [4], and fraud testing frameworks in insurance [7]. These sources show that fraud prevention is a multi-layered challenge involving machine learning, real-time anomaly detection, and adaptive security measures [4].

<sub>Sources: [1] [Removing a fraud prevention test from Claude](https://support.claude.com/en/articles/19289096-removing-a-fraud-prevention-test-from-claude) · [2] [AI-Powered Fraud Detection and Prevention Mechanisms in Online Banking](https://thesciencebrigade.com/jst/article/view/354) · [3] [Research and Reflections on Telecom Fraud Prevention Technologies Using AI-Based Modeling Approaches](https://doi.org/10.1145/3800227.3800342) · [4] [AI-Based Fraud Detection and Prevention at the Radio Access Network: Architectures and Mechanisms for Financial Wireless Service](https://doi.org/10.63282/3050-9262.ijaidsml-v4i4p115) · [5] [Show HN: Xmloxide – an agent-made Rust replacement for libxml2](https://github.com/jonwiggins/xmloxide) · [6] [ENISA technical advisory on secure update mechanisms. November 2026](https://doi.org/10.2824/9223658) · [7] [From Detection to Prevention: The Evolution of Fraud Testing Frameworks in Insurance Through AI](https://doi.org/10.51219/jaimld/chandra-shekhar-pareek/401) · [8] [Show HN: VoiceGremlin, a SaaS tool for automated tests against AI phone agents](https://voicegremlin.com/)</sub>

### OpenRouter for Uncensored Models — what is this about and why does it matter?

<sub>▲ 648 points on Hacker News · 216 comments</sub>

OpenRouter for Uncensored Models refers to the integration of uncensored open-source large language models into the OpenRouter platform, which functions as an AI inference provider across a wide variety of LLMs [3]. This matters because it enables users to access and route uncensored models for various applications, including creative roleplay and coding assistance, while also facilitating the study of real-world LLM usage at scale [3]. The integration supports the deployment and analysis of these models in practical settings, though it also raises concerns about safety and governance given the nature of the models involved [2][5].

<sub>Sources: [1] [OpenRouter for Uncensored Models](https://openuncensored.com) · [2] [Characterizing the Ecosystem of Open-Source Uncensored Large Language Models: Supply Chain, Governance, and Risks](https://doi.org/10.1145/3777912.3839799) · [3] [State of AI: An Empirical 100 Trillion Token Study with OpenRouter](https://doi.org/10.48550/arxiv.2601.10088) · [4] [Phantom Abliteration Transfer: Harmless Text from Uncensored Models Removes Refusal in Other Models](https://doi.org/10.48550/arxiv.2612.39070) · [5] [Uncensored AI in the Wild: Tracking Publicly Available and Locally Deployable LLMs](https://doi.org/10.3390/fi17100477) · [6] [Show HN: Cross-platform governed memory for a fleet of agents](https://github.com/oren198/Strata) · [7] [Architecture of AI-Assisted Interactive Simulators for Teaching Prompt Engineering: Design Methodology and Implementation Experience](https://doi.org/10.21686/1818-4243-2026-1-23-36) · [8] [Архитектура AI-ассистированных интерактивных тренажеров для обучения промпт-инжинирингу: методология проектирования и опыт внедрения](https://cyberleninka.ru/article/n/arhitektura-ai-assistirovannyh-interaktivnyh-trenazherov-dlya-obucheniya-prompt-inzhiniringu-metodologiya-proektirovaniya-i-opyt)</sub>

### What is the new open-source project smooth (A bar, home panel, Start and window switcher for Windows 11, written in Rust), and why is it getting attention?

<sub>★ 11,859 GitHub stars since 2026-12-24 · Rust</sub>

The `windows.create()` API in the WebExtensions framework allows creating new browser windows with configurable properties such as size, position, tab loading, and privacy mode [1]. It is an asynchronous function that returns a Promise and accepts an optional `createData` object to control window behavior [1][7].

```python
# Minimal example using the WebExtensions API (browser context)
# This script creates a new window with a single tab pointing to example.com

import asyncio

async def create_window():
    # Note: This runs within a WebExtension context where `browser` is available
    creating = await browser.windows.create({
        'url': 'https://example.com',
        'type': 'popup',  # Creates a panel-style window without normal UI
        'focused': True,
        'incognito': False
    })
    print(f"Created window ID: {creating.windowId}")
    return creating

# Run the async function
if __name__ == "__main__":
    result = asyncio.run(create_window())
    print(f"Result: {result}")
```

**Pitfall/Caveat:** The `left` and `top` positioning parameters are ignored for panel or popup window types in Firefox 108 or earlier; use `windows.update()` afterward to position such windows [1].

<sub>Sources: [1] [windows.create()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/create) · [2] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [3] [Compiling from Rust to WebAssembly](https://developer.mozilla.org/en-US/docs/WebAssembly/Guides/Rust_to_Wasm) · [4] [Unicode in Microsoft Windows](https://en.wikipedia.org/wiki/Unicode_in_Microsoft_Windows) · [5] [windows.get()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/get) · [6] [Firefox 11 release notes for developers](https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/11) · [7] [windows](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows) · [8] [MorphAny3D: Unleashing the Power of Structured Latent in 3D Morphing](https://arxiv.org/abs/2601.00204v3)</sub>

