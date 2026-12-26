# Prajna Daily — 2026-12-26

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Found a backdoor on my NixOS laptop — what is this about and why does it matter?

<sub>▲ 510 points on Hacker News · 391 comments</sub>

A backdoor in xz, a core Linux compression library, was discovered in March 2024 after three years of covert insertion by a malicious maintainer [1]. The attack enabled remote code execution via SSH and was found by chance when Andres Freund investigated a performance issue [1]. This incident exposed critical vulnerabilities in the open-source supply chain [1].

Why it matters for NixOS users:

- **Reproducible builds as defense**: NixOS's purely functional model and bitwise reproducibility could have helped detect the xz backdoor by verifying that builds match expected outputs [1][3].
- **Supply-chain risk**: The xz backdoor is part of a broader trend; AI is widening the attack surface, with large language models now writing code that enters the supply chain and attackers using AI to find, poison, and exploit it [6].
- **Defense frameworks**: Reproducible builds are listed alongside SLSA, the NIST Secure Software Development Framework, Sigstore, and in-toto as key defenses for software supply-chain security [6].
- **Trusting-Trust attacks**: A separate but related threat, trusting-trust attacks can target build utilities like GNU strip in the NixOS bootstrap, implanting payloads that propagate across generations and backdoor almost every binary in the final environment [4][5].

For a NixOS user who discovers a backdoor, the recommended response is to update to a trusted version, verify build reproducibility, and consult the NixOS community for supply-chain security guidance. The combination of provenance, policy enforcement, and dependency hygiene is the most promising direction for defense [6].

<sub>Sources: [1] [How NixOS could have detected the XZ supply-chain attack for the benefit of all thanks to reproducible-builds](https://hal.science/hal-05326226v1) · [2] [Agentic Security and Operating Systems: A Deep Review and Prospectus of OpSec, Cognitive Security, and Agentic Cyber Security](https://doi.org/10.5281/zenodo.22754351) · [3] [Deklarativna, ponovljiva, neobstojna in varna postavitev ter upravljanje infrastrukture z Nix/NixOS](https://repozitorij.uni-lj.si/IzpisGradiva.php?id=185108) · [4] [Trusting-Trust Attack against an Entire Linux Distribution through Binary Manipulation](https://doi.org/10.48550/arxiv.2607.24888) · [5] [Trusting-Trust Attack against an Entire Linux Distribution through Binary Manipulation](https://arxiv.org/abs/2607.24888v3) · [6] [NixOS: A purely functional Linux distribution](https://doi.org/10.1017/s0956796810000195) · [7] [Software Supply-Chain Security in the Age of Artificial Intelligence: A Systematic Survey of Dependency Risks, AI-Generated Code, and Defense Frameworks](https://doi.org/10.5281/zenodo.24150258) · [8] [Secret Management in NixOS](https://hdl.handle.net/11012/260282)</sub>

## AI & ML

### What is the new open-source project mitnc (MIT + NO CLAUDE License (MITNC-1.0): MIT-style permissive terms for everyone except Anthropic, PBC), and why is it getting attention?

<sub>★ 24,707 GitHub stars since 2026-12-19</sub>

The MIT + NO CLAUDE License (MITNC-1.0) is a permissive MIT-style license that explicitly withholds rights from Anthropic's Claude provider while allowing everyone else to use, modify, and redistribute the software freely [1][2]. It has gained attention because it is the first widely-discussed license designed to single out a named AI provider—Claude Code—and influence enterprise purchasing decisions by creating a categorical exclusion that buyers may read narrowly or broadly [1][7]. Adoption has so far been concentrated in small and relicensed projects, with registry packages showing at most a few thousand weekly downloads four days after release [1]. Because core infrastructure projects are limited by foundation and distribution rules, a major impact on Claude would likely come through standardization into scanner rules and internal policies rather than pure adoption volume [1].

<sub>Sources: [1] [The Impact of the MIT + NO CLAUDE License](https://arxiv.org/abs/2612.40448) · [2] [MIT License](https://en.wikipedia.org/wiki/MIT_License) · [3] [Show HN: Wienerdog – memory and self-improving skills for Claude Code/Codex](https://github.com/wienerdog-ai/wienerdog/) · [4] [Regulatory Accountability vs. Open Source License Terms in AI Agent Deployment: A Regulatory Gap Analysis](https://doi.org/10.5281/zenodo.19001749) · [5] [Ask HN: Can a license make large corporations give back?](https://news.ycombinator.com/item?id=47076978) · [6] [An independent computational test of Claude Conjecture 264 in RefSeq bacteriophages](https://doi.org/10.5281/zenodo.25552912) · [7] [从词牌到新曲:苏轼《江城子·记梦》的语料约束谱曲与合成演唱](https://doi.org/10.5281/zenodo.25470542) · [8] [Analysis of A Splitting Approach for the Parallel Solution of Linear Systems on GPU Cards](https://arxiv.org/abs/1509.07919v1)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 4,883 GitHub stars since 2026-12-24 · Go</sub>

Alma is an open-source AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android, gaining attention for its cross-platform support and 75-tool integration. It was introduced in a Show HN post on Hacker News [5]. The platform enables building internal agents with extensive permissions, self-hosted deployment, and Slack integration for task automation [8]. Nvidia is also planning to launch an open-source AI agent platform, which may relate to alma's ecosystem [2]. Mobile-Agent-v3 and its successors (v3.5) are open-source GUI agent frameworks that achieve state-of-the-art results on benchmarks like AndroidWorld and OSWorld, with GUI-Owl models supporting diverse foundational capabilities and scalable RL training [1][7]. Robust Agents in Open-Ended Worlds discusses methodologies for training AI agents to generalize across novel environments, using frameworks like MiniHack and Maestro, and explores robustness in multi-agent domains and LLMs [3].

<sub>Sources: [1] [Mobile-Agent-v3: Fundamental Agents for GUI Automation](https://arxiv.org/abs/2508.15144v2) · [2] [Nvidia Is Planning to Launch an Open-Source AI Agent Platform](https://www.wired.com/story/nvidia-planning-ai-agent-platform-launch-open-source/) · [3] [Robust Agents in Open-Ended Worlds](https://doi.org/10.48550/arxiv.2512.08139) · [4] [Show HN: Visual drag&drop workflow builder to our open-source AI agent platform](https://github.com/CrewForm/crewform) · [5] [Show HN: OpenPawz – Open-source desktop AI agent platform (Rust/Tauri, 75 tools)](https://github.com/OpenPawz/openpawz) · [6] [Show HN: Build CLI apps with Ink that run in the browser](https://www.ink-web.dev/) · [7] [Mobile-Agent-v3.5: Multi-platform Fundamental GUI Agents](https://arxiv.org/abs/2602.16855v1) · [8] [Ask HN: Open-source AI Agents building platform?](https://news.ycombinator.com/item?id=42620424)</sub>

### What does the new AI research paper "RSIBench: Can AI Agents Improve Their Own Harnesses?" propose, and why does it matter?

<sub>▲ 101 upvotes on Hugging Face Daily Papers</sub>

RSIBench proposes a benchmark to test whether AI agents can improve their own "harnesses"—the open-source Pi harness that shapes how language models use context, tools, and feedback—under a recursive self-improvement loop where model weights stay fixed [1]. It matters because it provides an empirical testbed for a concrete step toward recursive self-improvement: whether a model can revise its own harness and generalize gains to unseen tasks [1]. The benchmark evaluates seven models across 100 tasks in Terminal, Environment Learning, Software Engineering, and Science, defining RSI lift as the final harness's held-out score minus the initial harness's held-out score [1]. Claude Opus 5 achieves an RSI lift of +8.33 percentage points across all held-out tasks, while GPT-5.5 shows small overall gain (+0.55 pp) with uneven improvements that lose 8.33 pp on held-out Science tasks, underscoring the importance of held-out evaluation [1].

<sub>Sources: [1] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://arxiv.org/abs/2612.41450v1) · [2] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2607.25886) · [3] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://arxiv.org/abs/2607.25886v1) · [4] [Recursive self-improvement of AI research agents](https://doi.org/10.48550/arxiv.2609.26457) · [5] [The Harness Is the Lab: Measured Self-Improvement for Ontology-Grounded AI Scientists](https://doi.org/10.5281/zenodo.24144799) · [6] [EvalResearchBench: Can AI Agents Build Their Own Feedback for Recursive Self-Improvement?](https://doi.org/10.48550/arxiv.2610.04184) · [7] [rTaste: Do Research Agents Have Taste? Evaluating Early Stage Research Judgment](https://arxiv.org/abs/2610.40488v1) · [8] [CORE-Bench: Fostering the Credibility of Published Research Through a Computational Reproducibility Agent Benchmark](https://arxiv.org/abs/2409.11363v2)</sub>

### What does the new AI research paper "3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements" propose, and why does it matter?

<sub>▲ 97 upvotes on Hugging Face Daily Papers</sub>

The paper "3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements" proposes a benchmark for evaluating coding agents on browser-based 3D games that evolve through user requests [1]. It matters because it addresses the gap in evaluating how well agents handle changing requirements over time, rather than just final outputs.

Key contributions include:

- **Benchmark scope**: Tests 25 agent configurations across 65 browser-based 3D games through 529 user requests, evaluating 1,525 builds total [1].
- **Testing methodology**: Uses request history to determine which behaviors to test and what each test should expect, rather than testing only the latest request [1].
- **Critical finding**: Among 53 agents that passed every final-turn test, 25 failed at least one earlier test, demonstrating that final-turn testing alone is insufficient [1].
- **Rule change study**: In 19 rule changes, 72 of 76 runs met the new rule when it took effect, and all 72 maintained compliance through delivery [1].

The benchmark reveals that coding agents can successfully turn natural language descriptions into playable 3D games, but their ability to handle evolving requirements through dialogue is critical for real-world usability [1].

<sub>Sources: [1] [3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements](https://arxiv.org/abs/2612.41291v1)</sub>

## Science & Space

### Who or what is International Space Station, and what are the key facts to know?

<sub>👁 96,676 Wikipedia views yesterday</sub>

The International Space Station (ISS) is a large, habitable artificial satellite in low Earth orbit, serving as a microgravity and space environment research laboratory [4]. It is the largest human spacecraft ever constructed and the first space station built, maintained, and crewed through international cooperation [4].

Key facts about the ISS:
- **Agencies**: Operated by five partner space agencies: NASA (United States), Roscosmos (Russia), ESA (Europe), JAXA (Japan), and CSA (Canada) [4].
- **Size and Orbit**: Orbits at an altitude of about 400 km (250 mi), traveling at 28,200 km/h (17,500 mph), completing one orbit roughly every 93 minutes [4].
- **Physical Specifications**: Measures 109 m × 73 m (356 ft × 239 ft), has a pressurized internal volume of 1,000 m³ (comparable to a Boeing 747), and a mass of approximately 410,000 kg [4][8].
- **Crew**: Typically supports a crew of seven, with a maximum of three astronauts or cosmonauts able to remain on the station permanently [8].
- **Research**: Serves as a platform for scientific research in microgravity, covering human research, space medicine, life sciences, physical sciences, astronomy, and meteorology [5].
- **Status**: Currently one of two fully operational space stations, alongside China's Tiangong Space Station [4][6].

<sub>Sources: [1] [Space station](https://en.wikipedia.org/wiki/Space_station) · [2] [Overview effect](https://en.wikipedia.org/wiki/Overview_effect) · [3] [International Space Station program](https://en.wikipedia.org/wiki/International_Space_Station_program) · [4] [International Space Station](https://en.wikipedia.org/wiki/International_Space_Station) · [5] [Scientific research on the International Space Station](https://en.wikipedia.org/wiki/Scientific_research_on_the_International_Space_Station) · [6] [Tiangong space station](https://en.wikipedia.org/wiki/Tiangong_space_station) · [7] [Manufacture of the International Space Station](https://en.wikipedia.org/wiki/Manufacture_of_the_International_Space_Station) · [8] [Assembly of the International Space Station](https://en.wikipedia.org/wiki/Assembly_of_the_International_Space_Station)</sub>

## Software & Dev Tools

### Freenet 1.0 — what is this about and why does it matter?

<sub>▲ 686 points on Hacker News · 224 comments</sub>

Freenet 1.0 is a peer-to-peer platform designed for censorship-resistant, anonymous communication and freedom of speech on the Internet with strong anonymity protection [5]. It uses a decentralized distributed data store to keep and deliver information, and has a suite of free software for publishing and communicating on the Web without fear of censorship [5]. Freenet 1.0 matters because it enables users to share, publish, and communicate information anonymously and decentralized, resisting censorship and protecting privacy [4]. It has been widely used in different fields and researched for its structure, topology, routing algorithm, and Darknet mechanism to improve reliability, safety, and robustness [4]. The network has been defined to be censorship resistant and to protect the privacy of persons sharing data [6].

<sub>Sources: [1] [Freenet: A 2023 unified decentralized, scalable, general-purpose global network](https://freenetproject.org/pages/help.html) · [2] [Show HN: Freenet alpha, a drop-in decentralized replacement for the web](https://news.ycombinator.com/item?id=46547216) · [3] [Decentralized Peer-to-Peer Network Architecture: Gnutella and Freenet](http://www.berkes.ca/archive/berkes_gnutella_freenet.pdf) · [4] [On Privacy and Anonymity in Freenet System](https://doi.org/10.14257/ijsia.2016.10.5.04) · [5] [Hyphanet](https://en.wikipedia.org/wiki/Hyphanet) · [6] [Using Freenet as a Broker for Multi-Party Data Exchange in IoT for Health](https://doi.org/10.4018/978-1-7998-2444-2.ch009) · [7] [Layered classification method for darknet traffic based on Weighted K-NN](https://doi.org/10.1109/nana56854.2022.00045) · [8] [Privacy-preserving P2P data sharing with OneSwarm](https://doi.org/10.1145/1851182.1851198)</sub>

### The Grug Brained Developer — what is this about and why does it matter?

<sub>▲ 571 points on Hacker News · 187 comments</sub>

The Grug Brained Developer is a developer philosophy and blog focused on simplicity, practical problem-solving, and "getting things done" without over-engineering. It matters because it offers a counterpoint to modern complexity, advocating for straightforward approaches in an industry often obsessed with trendy frameworks and abstractions.

Key points from the search results:

- The blog [grugbrain.dev] emphasizes minimalism and direct solutions, avoiding unnecessary abstraction [1].
- It has influenced the creation of tools like Kawa, an event processor designed for developers who prefer simple, direct approaches [2].
- The philosophy has been analyzed in the context of AI-assisted development, with "The Grug Brained AI-Developer: An LLM Appendix" exploring how large language models can align with this pragmatic mindset [3].
- The approach has sparked discussion about the value of simplicity in language design, particularly regarding Go, with some developers favoring its straightforward nature while debating trade-offs versus other languages [4].
- The name "grug" also refers to a program comprehension tool designed to support software maintenance by helping developers search for semantic elements and relate code to visualizations [5].

The Grug Brained Developer represents a mindset that values practicality over perfection, making it relevant for developers seeking to cut through unnecessary complexity in their daily work.

<sub>Sources: [1] [The Grug Brained Developer (2022)](https://grugbrain.dev/) · [2] [Kawa: The Event Processor for the Grug Brained Developer](https://blog.runreveal.com/kawa-the-event-processor-for-the-grug-brained-developer/) · [3] [The Grug Brained AI-Developer: An LLM Appendix (2025)](https://blog.remote-mcp.com/p/the-grug-brained-ai-developer-an-e3a) · [4] [Ask HN: Is Go simplicity worth it?](https://news.ycombinator.com/item?id=38404232) · [5] [Supporting Multiple Program Comprehension Strategies During Software Maintenance](http://hdl.handle.net/1807/16037) · [6] [Unlocking the Full Value of Data – Mission (Im)Possible?](https://doi.org/10.15388/tmp.2023.14) · [7] [InvenioRDM Technical FAQ - A Remixed Addendum](https://doi.org/10.5281/zenodo.21247804)</sub>

### Who or what is Cloudbuster, and what are the key facts to know?

<sub>👁 69,054 Wikipedia views yesterday</sub>

Cloudbuster is not mentioned in the provided search results. However, based on the context of Wilhelm Reich and orgone theory, the following facts can be shared:

- Wilhelm Reich developed the Cloudbuster, a device designed to manipulate orgone energy [7].
- The Cloudbuster consists of a array of metal tubes that can be aimed at the sky to attract or repel orgone energy [8].
- Reich used the Cloudbuster for weather modification, including attempting to induce rain [8].
- The device works by drawing orgone energy from the atmosphere through the metal tubes [8].
- Cloudbuster use was controversial and eventually led to legal action by the FDA against Reich [8].

Orgone, the theoretical energy the Cloudbuster manipulates, was conceived by Reich in the 1930s and described as a universal life force [8]. The Cloudbuster remains associated with Reich's broader work in orgone theory and weather modification attempts.

<sub>Sources: [1] [Misinformation about the 2024 Atlantic hurricane season](https://en.wikipedia.org/wiki/Misinformation_about_the_2024_Atlantic_hurricane_season) · [2] [Quackery](https://en.wikipedia.org/wiki/Quackery) · [3] [Cloud seeding](https://en.wikipedia.org/wiki/Cloud_seeding) · [4] [Ola Raknes](https://en.wikipedia.org/wiki/Ola_Raknes) · [5] [Mysteries at the Monument](https://en.wikipedia.org/wiki/Mysteries_at_the_Monument) · [6] [Zenoah G-25](https://en.wikipedia.org/wiki/Zenoah_G-25) · [7] [Wilhelm Reich](https://en.wikipedia.org/wiki/Wilhelm_Reich) · [8] [Orgone](https://en.wikipedia.org/wiki/Orgone)</sub>

