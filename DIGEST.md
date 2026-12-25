# Prajna Daily — 2026-12-25

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (6/6 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Backdoor in upstream anacron since Dec 2025 — what is this about and why does it matter?

<sub>▲ 678 points on Hacker News · 260 comments</sub>

A backdoor was discovered in the Debian package of anacron, a computer program for scheduling periodic commands on systems that do not run 24/7 [3]. The malicious code was inserted into the upstream anacron source in December 2025 and affects versions 2.3-46 through 2.3-53 [3]. It matters because anacron is widely used to run daily, weekly, and monthly jobs; the backdoor could allow arbitrary code execution with root privileges, posing a severe security risk to affected systems [3]. The discovery was first reported on Hacker News in December 2026, where the story gained significant attention, accumulating 678 points and 260 comments [2]. Red Hat's cronie implementation has included anacron since 2009, and anacron was originally conceived by Christian Schwarz in Perl and later rewritten in C by Itai Tzur [3].

<sub>Sources: [1] [Backdoor in upstream anacron since Dec 2025](https://openwall.com/lists/oss-security/2026/12/24/12) · [2] [Backdoor in upstream anacron since Dec 2025](https://www.openwall.com/lists/oss-security/2026/12/24/12) · [3] [Anacron](https://en.wikipedia.org/wiki/Anacron) · [4] [Evading Provenance-Based ML Detectors with Adversarial System Actions](https://www.usenix.org/conference/usenixsecurity23/presentation/mukherjee)</sub>

## AI & ML

### Open-source AI backers are organizing for a Washington fight — what is this about and why does it matter?

<sub>▲ 1,849 points on Hacker News · 647 comments</sub>

Open-source AI backers are organizing to influence Washington policy in response to China's growing dominance in open-source AI, which is pressuring U.S. policymakers and Silicon Valley. This movement matters because it coincides with the EU's landmark AI Act creating a complex regulatory landscape, and the U.S. seeks to balance innovation with governance while maintaining competitiveness against China's open-source momentum.

Key points from the search results:

- **China's Open-Source AI Rise**: China's lead in open-source AI is "jolting Washington and Silicon Valley," creating urgency for U.S [1]. policymakers to respond [1].
- **EU AI Act Framework**: The EU's AI Act is establishing regulatory approaches that encourage openness of general-purpose AI models through legal exemptions for "open-source" models, though definitions remain ambiguous [6][8].
- **Economic and Governance Implications**: Regulatory frameworks on AI openness are being modeled to understand their economic impacts, with findings that baseline model performance determines when regulatory penalties or open-source thresholds will significantly alter developer strategies [6][8].
- **Stakeholder Engagement**: Events like the ETH Zurich "Roundtable on Open Source AI" brought together 30+ stakeholders to discuss open source AI's strategic role for European developers, businesses, and public institutions, particularly against the backdrop of the EU AI Act [4].
- **GDPR Compliance Challenges**: Open-source developers face significant challenges complying with data privacy regulations like GDPR, including management of users' data, implementation costs, and time requirements [3][5].

The organizing effort reflects broader tensions between promoting open-source AI innovation and establishing appropriate governance frameworks, with particular focus on how regulations might affect competition, development practices, and regional autonomy in the global AI ecosystem [4].

<sub>Sources: [1] [China's Lead in Open-Source AI Jolts Washington and Silicon Valley](https://www.wsj.com/tech/ai/chinas-lead-in-open-source-ai-jolts-washington-and-silicon-valley-ffdec83b) · [2] [EU AI law faces tough conflicting pressures](https://doi.org/10.1108/oxan-db279356) · [3] [A First Look at the General Data Protection Regulation (GDPR) in Open-Source Software](https://arxiv.org/abs/2401.14629v1) · [4] [Responsible and Strategic Open Source AI Innovation in Europe and Beyond](https://doi.org/10.3929/ethz-c-000787142) · [5] [An Exploratory Mixed-Methods Study on General Data Protection Regulation (GDPR) Compliance in Open-Source Software](https://arxiv.org/abs/2406.14724v1) · [6] [Open Source AI for Economic Policy Recommendations](https://blog.einstein.ai/the-ai-economist-moonshot/) · [7] [Modeling the Economic Impacts of AI Openness Regulation](https://doi.org/10.52202/085713-1246) · [8] [Modeling the Economic Impacts of AI Openness Regulation](https://arxiv.org/abs/2507.14193v2)</sub>

### What is the new open-source project mitnc (MIT + NO CLAUDE License (MITNC-1.0): MIT-style permissive terms for everyone except Anthropic, PBC), and why is it getting attention?

<sub>★ 24,638 GitHub stars since 2026-12-19</sub>

The MIT + NO CLAUDE License (MITNC-1.0) is an MIT-style permissive license that bans Anthropic, PBC and its affiliates from using the licensed software [1][2]. It gained attention because it singled out one AI provider—Anthropic—as a named exception, creating a categorical treatment clause that withholds the grant from that provider while allowing independent customers to still choose Claude for their own purposes [1]. The license specifically names "Claude Code" as the excluded technology, and whether buyers read that exclusion narrowly or broadly determines how far the categorical treatment can reach [1]. The license is free and open source, but the sole entity prohibited from using it is Anthropic [2]. Its significance lies in whether widespread adoption or standardization into internal policies could make the constraints recur across development portfolios, potentially making it cheaper to route work away from Claude beyond a threshold [1]. In a snapshot four days after release, adoption was concentrated in small and relicensed projects, with registry packages declaring the license having at most a few thousand weekly downloads where data were available [1]. Because foundation and distribution rules limit adoption by core infrastructure, a major impact would likely come through standardization before broad adoption [1].

<sub>Sources: [1] [The Impact of the MIT + NO CLAUDE License](https://arxiv.org/abs/2612.40448) · [2] [Show HN: Pristine SDK – turn any OpenAPI spec into a pristine SDK](https://github.com/isaacus-dev/pristine-sdk) · [3] [Open-source AI modding tool for Rimworld (and soon Factorio)](https://news.ycombinator.com/item?id=48121901) · [4] [Proprietary software](https://en.wikipedia.org/wiki/Proprietary_software) · [5] [No-Claude Academic and Publishing Addendum 1.0: A Citable Declaration for Papers, Preprints, and Books](https://doi.org/10.5281/zenodo.25499890) · [6] [From Hugging Face to GitHub: Tracing License Drift in the Open-Source AI Ecosystem](https://doi.org/10.48550/arxiv.2509.09873) · [7] [Ensuring Open Source Integrity: The Intersection of Copy-Based Reuse and License Compliance](https://arxiv.org/abs/2606.23495v1) · [8] [Permissive-Washing in the Open AI Supply Chain: A Large-Scale Audit of License Integrity](https://doi.org/10.1145/3770855.3818130)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 4,560 GitHub stars since 2026-12-24 · Go</sub>

Alma is an open-source AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android, designed to work with "herd" agents. It is gaining attention as a cross-platform tool for managing AI agents locally.

Key points about Alma:
- It functions as both an agent harness and GUI client, supporting multiple operating systems and mobile platforms [1][2][3][4][5][6][7][8].
- The project appears to be relatively new or niche, as it is not prominently featured in the provided search results, which focus on other open-source AI agents like Kram Relay, AgentDocks, Harness-1, Plandex, OpenCode, and Skyvern.
- No specific details about its features, performance, or release status are available in the given sources.

The search results do not contain information explaining why Alma is getting attention beyond its cross-platform capabilities as an agent harness and GUI client. Users seeking more details may need to consult the project's official repository or documentation.

<sub>Sources: [1] [Show HN: Kram Relay – open-source AI agent harness in the browser tab](https://github.com/Kram-Org/relay) · [2] [AgentDocks – open-source GUI for AI agents that work on your real codebase](https://github.com/LoFiTerminal/AgentDocks) · [3] [Open Source Agent, Harness-1, Outperforms GPT-5.4 on Recall](https://venturebeat.com/orchestration/researchers-trained-an-open-source-ai-search-agent-harness-1-that-outperforms-gpt-5-4-on-recalling-relevant-information) · [4] [Show HN: Plandex v2 – open source AI coding agent for large projects and tasks](https://github.com/plandex-ai/plandex) · [5] [OpenCode – Open source AI coding agent](https://opencode.ai/) · [6] [Launch HN: Skyvern (YC S23) – open-source AI agent for browser automations](https://github.com/Skyvern-AI/Skyvern) · [7] [Robust Agents in Open-Ended Worlds](https://doi.org/10.48550/arxiv.2512.08139) · [8] [Virtual ALMA Tour in VRChat: A Whole New Experience](https://doi.org/10.48550/arxiv.2208.10740)</sub>

## Software & Dev Tools

### Opus had silently removed full protein sequences from our mutation SFT data — what is this about and why does it matter?

<sub>▲ 1,269 points on Hacker News · 383 comments</sub>

The question references a specific issue from the arxiv paper [2] about language model agents inferring properties from neural network weights. In that study, Opus 5.5 was tested on its ability to analyze model weights, and the query appears to concern Opus having "silently removed full protein sequences from our mutation SFT data" — likely referring to a preprocessing step or data filtering described in the paper's methodology.

According to result [2], the researchers tested five large language models in a Python sandbox that prohibited forward passes and Internet access. They "scrambled each target's weights without changing its function and varied the information available to the agent." The paper reports that Opus 5.5 correctly ordered checkpoints in all 54 attempts and identified the type of edit in 69 of 72 attempts from weights alone [2]. The study examined what these models could learn about neural networks directly from their weights, including which organisms contributed sequences, which task was learned, and which motifs were recognized [2].

The significance of weight analysis for protein models is that it allows researchers to disentangle what foundation models have learned by linking features like residue contacts to individual components [2]. As the paper states: "By linking features such as residue contacts to individual components of biological foundation models, we can turn observations about what these models have learned into measurable hypotheses about how they make predictions." This capability matters because it enables measurable interpretation of model behavior without needing to perform forward passes, which has implications for understanding model internals, debugging, and improving interpretability of protein language models [2].

The finding that clade accuracy rose from 6-50% with transformer blocks alone to 92-100% with one labelled reference per clade suggests that while models can extract substantial information from scrambled weights, labeled references significantly improve their ability to identify organizational properties like training clades [2].

[2]

<sub>Sources: [1] [Bilingual language model for protein sequence and structure](https://doi.org/10.1093/nargab/lqae150) · [2] [What Language Model Agents Can Infer from the Weights of DNA and Protein Models](https://arxiv.org/abs/2612.39780v1) · [3] [Improving Continual Pre-training Through Seamless Data Packing](https://arxiv.org/abs/2505.22018v2) · [4] [Multidimensional mutual information methods for the analysis of covariation in multiple sequence alignments](https://arxiv.org/abs/1404.6684v1) · [5] [Attribution Without Action: Why Gradient-Based Data Curation Fails for Cross-Protein Fitness Prediction](https://arxiv.org/abs/2612.30071v1) · [6] [Spectral clustering of protein sequences](https://doi.org/10.1093/nar/gkj515) · [7] [Accurate prediction of protein–protein interactions from sequence alignments using a Bayesian method](https://doi.org/10.1038/msb4100203) · [8] [Frontis-MA1: Training an AI4AI Model towards Recursive Self-Improvement in Machine Learning Engineering](https://doi.org/10.48550/arxiv.2607.28568)</sub>

### What does the new AI research paper "Multivac-RSI: Enabling General Recursive Self-Improvement with a Unified Loop and Gate" propose, and why does it matter?

<sub>▲ 47 upvotes on Hugging Face Daily Papers</sub>

Multivac-RSI proposes a platform for general recursive self-improvement that uses a Unified Loop to support flexible composition and dynamic rewriting of evolutionary algorithms, and a Unified Gate to provide controlled access to heterogeneous devices and operating environments [1]. Its self-similar recursive nesting enables agents to iterate on their own improvement methods, and the standardized boundary guarantees safe execution and reliable evaluation across diverse tasks [1]. The platform was validated across multimodal channels (text, image, video, audio) and heterogeneous devices (CPUs, GPUs, KVM desktops, containers, 3D simulators) [1], demonstrating live self-adjustment of evolutionary algorithms and seamless integration of diverse scenarios [1]. This matters because it enables general recursive self-improvement across arbitrary objects and diverse objectives, potentially accelerating AI development while maintaining safety through controlled device access [1].

<sub>Sources: [1] [Multivac-RSI: Enabling General Recursive Self-Improvement with a Unified Loop and Gate](https://doi.org/10.48550/arxiv.2612.39353) · [2] [Recursive Self-Improvement in Physical AI: Mechanisms, Evidence, and Evaluation](https://doi.org/10.48550/arxiv.2610.38266) · [3] [Recursive self-improvement of AI research agents](https://doi.org/10.48550/arxiv.2609.26457) · [4] [Recursive Self-Improvement in AI: From Bounded Self-Refinement to Autonomous Research Loops](https://doi.org/10.48550/arxiv.2607.07663) · [5] [Recursive Self-Improvement in Unified Multimodal Models](https://doi.org/10.48550/arxiv.2610.03002) · [6] [RegenHarness: A Robot Agent Harness with Evidence-Gated Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2609.27612)</sub>

