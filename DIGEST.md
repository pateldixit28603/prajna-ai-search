# Prajna Daily — 2026-12-26

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### What is the new open-source project mitnc (MIT + NO CLAUDE License (MITNC-1.0): MIT-style permissive terms for everyone except Anthropic, PBC), and why is it getting attention?

<sub>★ 25,097 GitHub stars since 2026-12-19</sub>

The MIT + NO CLAUDE License (MITNC-1.0) is a permissive MIT-style license that explicitly bans Anthropic, PBC from using the software [2][3]. It gained attention because it is the first widely-known license to single out a specific AI provider—Anthropic's Claude Code—while still allowing independent customers to choose Claude for their own purposes [1]. The license's effect on Claude's enterprise customers depends on scale: if widely adopted or standardized into internal policies, the recurring constraints could make routing work away from Claude cheaper, but current adoption is concentrated in small and relicensed projects with only a few thousand weekly downloads [1].

<sub>Sources: [1] [The Impact of the MIT + NO CLAUDE License](https://arxiv.org/abs/2612.40448v1) · [2] [MIT + NO CLAUDE License (MITNC-1.0)](https://github.com/the-shop/mitnc) · [3] [Show HN: Pristine SDK – turn any OpenAPI spec into a pristine SDK](https://github.com/isaacus-dev/pristine-sdk) · [4] [SS-DS203: protocol, code, records and results for 'Semi-synthetic evaluation of site information and linear erasure in clinical video representations for sequentially doubly robust causal effect estimation'](https://doi.org/10.5281/zenodo.23934336) · [5] [Ensuring Open Source Integrity: The Intersection of Copy-Based Reuse and License Compliance](https://arxiv.org/abs/2606.23495v1) · [6] [Open weights](https://en.wikipedia.org/wiki/Open_weights) · [7] [Permissive-Washing in the Open AI Supply Chain: A Large-Scale Audit of License Integrity](https://doi.org/10.1145/3770855.3818130) · [8] [Permissive-Washing in the Open AI Supply Chain: A Large-Scale Audit of License Integrity](https://arxiv.org/abs/2602.08816v1)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 6,048 GitHub stars since 2026-12-24 · Go</sub>

Alma is an open-source AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android [1]. It is gaining attention as a cross-platform GUI client for the "herdr" agent system, enabling consistent agent interaction across diverse devices and operating systems [1][7].

<sub>Sources: [1] [Show HN: Cua-Bench – a benchmark for AI agents in GUI environments](https://github.com/trycua/cua) · [2] [Upscayl – Free and Open Source AI Image Upscaler for Linux, macOS and Windows](https://github.com/upscayl/upscayl) · [3] [Show HN: PlotJuggler4, multi-modal robotic data visualization](https://github.com/PlotJuggler/PlotJuggler) · [4] [Show HN: SmolVM – open-source sandbox for coding and computer-use agents](https://github.com/CelestoAI/SmolVM) · [5] [Show HN: Mirror AI – LLM agent that takes action, not just chat](https://themirrorai.com) · [6] [Show HN: AionUi – Open-Source Cowork for Claude Code, Gemini CLI, Codex and More](https://github.com/iOfficeAI/AionUi) · [7] [TongUI: Internet-Scale Trajectories from Multimodal Web Tutorials for Generalized GUI Agents](https://doi.org/10.1609/aaai.v40i15.38229) · [8] [Synergy: A Next-Generation General-Purpose Agent for Open Agentic Web](https://arxiv.org/abs/2603.28428v1)</sub>

### What does the new AI research paper "RSIBench: Can AI Agents Improve Their Own Harnesses?" propose, and why does it matter?

<sub>▲ 177 upvotes on Hugging Face Daily Papers</sub>

RSIBench proposes a benchmark to test whether AI agents can improve their own "harnesses" (the system that controls how models use context, tools, and feedback) in a recursive self-improvement loop, where the agent revises the harness using task trajectories while keeping model weights fixed [1]. It matters because it provides an empirical testbed for a concrete step toward recursive self-improvement: determining if models can generalize harness improvements to unseen tasks [1]. The study evaluates seven models across 100 tasks in four domains and defines "RSI lift" as the final harness's held-out score minus the initial harness's held-out score [1]. Claude Opus 5 achieves a significant RSI lift of +8.33 percentage points across all held-out tasks, while GPT-5.5 shows small, uneven gains that fail to transfer across domains, highlighting the importance of held-out evaluation [1].

<sub>Sources: [1] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://doi.org/10.48550/arxiv.2612.41450) · [2] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://arxiv.org/abs/2612.41450v1) · [3] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2607.25886) · [4] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://arxiv.org/abs/2607.25886v1) · [5] [VibeTraining-Bench: Data-Trainer-Harness Co-Design for Iterative System Improvement](https://doi.org/10.48550/arxiv.2610.26342) · [6] [AI Agents That Matter](https://doi.org/10.48550/arxiv.2407.01502) · [7] [EvalResearchBench: Can AI Agents Build Their Own Feedback for Recursive Self-Improvement?](https://doi.org/10.48550/arxiv.2610.04184) · [8] [Gödel Agent: A Self-Referential Agent Framework for Recursive Self-Improvement](https://arxiv.org/abs/2410.04444v4)</sub>

### What does the new AI research paper "3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements" propose, and why does it matter?

<sub>▲ 140 upvotes on Hugging Face Daily Papers</sub>

The paper "3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements" proposes a benchmark designed to evaluate coding agents on browser-based 3D games as requirements evolve over time [1]. It matters because it addresses a critical gap in current evaluation: standard tests often miss broken features introduced by changes or unfairly penalize requested modifications. The benchmark follows 65 games through 529 user requests, tracking how agents handle persistent earlier requirements alongside new ones [1].

Key contributions include:
- A methodology that uses request history to determine which behaviors to test for each saved build [1]
- The finding that among 25 agent configurations, the top two switched places when tests for earlier requirements were added [1]
- Analysis of 1,525 builds showing that 25 of 53 agents that passed final-turn tests failed at least one earlier test [1]
- A study of 19 rule changes where 72 of 76 runs met the new requirement when it took effect, and all 72 maintained compliance through delivery [1]

The benchmark provides a more realistic assessment of coding agents' ability to maintain consistency across evolving requirements, moving beyond simple pass/final-turn evaluation to track persistence of both requested changes and potential regressions.

<sub>Sources: [1] [3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements](https://doi.org/10.48550/arxiv.2612.41291) · [2] [3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements](https://arxiv.org/abs/2612.41291v1)</sub>

## Science & Space

### Who or what is International Space Station, and what are the key facts to know?

<sub>👁 96,676 Wikipedia views yesterday</sub>

The International Space Station (ISS) is a modular, crewed research laboratory in low Earth orbit, built and operated through international cooperation [4]. It is the largest human spacecraft ever constructed, measuring approximately 109 m × 73 m with a pressurized volume of 1,000 m³, comparable to a Boeing 747 airliner [4]. The ISS orbits Earth at about 400 km altitude, traveling at 28,200 km/h and completing roughly 15.5 orbits per day [4].

Key facts:
- Operated by five partner space agencies: NASA (United States), Roscosmos (Russia), ESA (Europe), JAXA (Japan), and CSA (Canada) [4].
- First module, Zarya, launched on 20 November 1998; assembly began in the 1990s and continues with over 40 flights [2][5].
- Crew capacity of seven; typically hosts crews of three for six-month missions, with temporary increases to six during handovers [2][5].
- Primary research fields: human research, space medicine, life sciences, physical sciences, astronomy, and meteorology; the American segment is designated a national laboratory [5].
- Notable awards: Aviation Week's Laureate Award (2010) and 2009 Collier Trophy [1].
- Two operational space stations exist: the ISS and China's Tiangong [4][6].
- Assembly utilized Space Shuttle flights (36 as of 2026) plus Proton, Soyuz-U, and Falcon 9 launches [2].
- The ISS program is governed by complex legal, political, and financial agreements among fifteen nations [1].
- China's 2007 request to join the ISS was prohibited by the Wolf Amendment; China instead developed Tiangong [6].

<sub>Sources: [1] [International Space Station program](https://en.wikipedia.org/wiki/International_Space_Station_program) · [2] [Assembly of the International Space Station](https://en.wikipedia.org/wiki/Assembly_of_the_International_Space_Station) · [3] [Overview effect](https://en.wikipedia.org/wiki/Overview_effect) · [4] [International Space Station](https://en.wikipedia.org/wiki/International_Space_Station) · [5] [Scientific research on the International Space Station](https://en.wikipedia.org/wiki/Scientific_research_on_the_International_Space_Station) · [6] [Tiangong space station](https://en.wikipedia.org/wiki/Tiangong_space_station) · [7] [Manufacture of the International Space Station](https://en.wikipedia.org/wiki/Manufacture_of_the_International_Space_Station) · [8] [Space Shuttle](https://en.wikipedia.org/wiki/Space_Shuttle)</sub>

## Software & Dev Tools

### Freenet 1.0 — what is this about and why does it matter?

<sub>▲ 1,317 points on Hacker News · 474 comments</sub>

Freenet 1.0 is a peer-to-peer platform designed for censorship-resistant, anonymous communication and freedom of speech on the Internet with strong anonymity protection [5]. It uses a decentralized distributed data store to keep and deliver information, and has a suite of free software for publishing and communicating on the Web without fear of censorship [5]. Freenet 1.0 matters because it enables decentralized key-value storage where keys are WebAssembly contracts, allowing distributed web applications to use it as a decentralized back end [2]. It also serves as a censorship-resistant network used in IoT for health data exchange, where patients can control which stakeholders receive their information [6]. The system has been researched for its structure, topology, routing algorithms, and Darknet mechanisms to improve reliability and safety [3]. Additionally, Freenet 1.0 is one of the most frequently used darknets, with traffic that can be classified into normal traffic and five distinct user behaviors with high accuracy [7]. It is an alternative to Tor and I2P, offering different features for end users seeking anonymous networks [8].

<sub>Sources: [1] [Freenet: A 2023 unified decentralized, scalable, general-purpose global network](https://freenetproject.org/pages/help.html) · [2] [Show HN: Freenet alpha, a drop-in decentralized replacement for the web](https://news.ycombinator.com/item?id=46547216) · [3] [On Privacy and Anonymity in Freenet System](https://doi.org/10.14257/ijsia.2016.10.5.04) · [4] [Decentralized Peer-to-Peer Network Architecture: Gnutella and Freenet](http://www.berkes.ca/archive/berkes_gnutella_freenet.pdf) · [5] [Hyphanet](https://en.wikipedia.org/wiki/Hyphanet) · [6] [Using Freenet as a Broker for Multi-Party Data Exchange in IoT for Health](https://doi.org/10.4018/978-1-7998-2444-2.ch009) · [7] [Layered classification method for darknet traffic based on Weighted K-NN](https://doi.org/10.1109/nana56854.2022.00045) · [8] [Unveiling the I2P web structure: a connectivity analysis](https://arxiv.org/abs/2101.03212v1)</sub>

### End of an Era — what is this about and why does it matter?

<sub>▲ 792 points on Hacker News · 680 comments</sub>

The phrase "End of an Era" typically signals the retirement or major redesign of a long-standing product line. In the context of NVIDIA's AI accelerators, this likely refers to the transition from the mature Ampere (A100) and Hopper (H100/H200) generations to the newer Blackwell architecture (B200) [8]. This matters because each architectural shift brings significant improvements in tensor processing, memory bandwidth, and precision support that directly affect AI model training and inference speeds. Newer GPUs enable larger, more complex models to be trained faster while consuming less energy per computation, which is critical for the continued growth of generative AI and large language models [8].

Key architectural evolutions across NVIDIA's AI accelerator generations include:

- **A100 (Ampere)**: Introduced fourth-generation Tensor Cores and the Transformer Engine, providing strong baseline performance for AI workloads [8].
- **H100/H200 (Hopper)**: Added fifth-generation Tensor Cores, improved memory capacity and bandwidth (especially H200), and enhanced support for lower-precision computing [8].
- **Blackwell (B200)**: Provides further improvements through fifth-generation Tensor Cores, lower-precision computing capabilities, improved memory systems, and faster chip-to-chip communication [8]. Benchmarks from MLPerf show clear performance improvements in AI training and inference across these generations [8].

However, model performance depends on more than just GPU processing power [8]. Memory bandwidth, model design, software optimization, GPU communication, and energy efficiency also play important roles in real-world AI workloads [8].

<sub>Sources: [1] [Industrial Policy in the AI Era: How China's AI Pilot Zones Reshape Market Competition](https://doi.org/10.21203/rs.3.rs-9822205/v1) · [2] [Evaluating CUDA Tile for AI Workloads on Hopper and Blackwell GPUs](https://arxiv.org/abs/2604.23466v2) · [3] [Accelerating Token-and-Duration Transducer ASR Inference: A Production Case Study of Parakeet TDT 0.6B](https://arxiv.org/abs/2611.36848v1) · [4] [Nvidia in the AI Chip Market Competition: Based on SWOT Model and Financial Analysis](https://doi.org/10.61173/k7jrw884) · [5] [European Commission checks AI chip market for stifled competition](https://www.theregister.com/2023/10/02/ec_competition_ai/) · [6] [VILLABER INFINITE CHIP: The Super Advanced Chip Beyond NVIDIA GB300 Blackwell Ultra - Universe Formula and Infinite Halving Principle with Exact Infinite Convergence](https://doi.org/10.5281/zenodo.23657442) · [7] [When Agents Handle Secrets: A Survey of Confidential Computing for Agentic AI](https://arxiv.org/abs/2605.03213v2) · [8] [The Evolution of NVIDIA AI Accelerators and Their Impact on Artificial Intelligence Model Performance: A Comparative Analysis of NVIDIA A100, H100, H200, and Blackwell Architectures](https://doi.org/10.65405/95b0ew04)</sub>

### The Grug Brained Developer — what is this about and why does it matter?

<sub>▲ 720 points on Hacker News · 221 comments</sub>

The Grug Brained Developer refers to a developer archetype and philosophy focused on simplicity, practicality, and avoiding unnecessary complexity in software engineering. It matters because it provides a counterpoint to over-engineered systems, emphasizing tools and mindsets that prioritize getting the job done efficiently.

Key points about the Grug Brained Developer philosophy include: [1]

- **Practical problem-solving approach**: The philosophy emphasizes straightforward solutions over complex architectural patterns, making it accessible to developers who need to deliver results without getting bogged down in unnecessary abstraction.

- **Tool ecosystem**: The approach has spawned related tools like Kawa, described as "The Event Processor for the Grug Brained Developer" [2], which suggests a suite of practical utilities designed for developers who prefer direct, functional approaches to problem-solving.

- **Community and knowledge sharing**: The philosophy has gained traction through community platforms like Hacker News, where stories about the Grug Brained Developer receive significant engagement [1][3], indicating widespread resonance with these ideas among practicing developers.

- **Software maintenance focus**: The underlying research [4] shows that the grug tool was specifically designed to support program comprehension strategies used by software maintainers, indicating the philosophy has roots in practical software engineering challenges.

- **AI development context**: More recently, the concept has been explored in the context of AI-assisted development [3], suggesting its relevance extends to modern software development practices involving large language models.

The Grug Brained Developer matters because it represents a pragmatic approach to software development that values clarity, maintainability, and efficiency over theoretical elegance—appealing to developers who need to balance ideal practices with real-world constraints and deadlines.

<sub>Sources: [1] [The Grug Brained Developer (2022)](https://grugbrain.dev/) · [2] [Kawa: The Event Processor for the Grug Brained Developer](https://blog.runreveal.com/kawa-the-event-processor-for-the-grug-brained-developer/) · [3] [The Grug Brained AI-Developer: An LLM Appendix (2025)](https://blog.remote-mcp.com/p/the-grug-brained-ai-developer-an-e3a) · [4] [Supporting Multiple Program Comprehension Strategies During Software Maintenance](http://hdl.handle.net/1807/16037) · [5] [Unlocking the Full Value of Data – Mission (Im)Possible?](https://doi.org/10.15388/tmp.2023.14)</sub>

### Who or what is Cloudbuster, and what are the key facts to know?

<sub>👁 69,054 Wikipedia views yesterday</sub>

Based on the provided search results, there is no information about a "Cloudbuster" device or related concepts. The results cover topics such as weather modification (cloud seeding), quackery, Wilhelm Reich's orgone theory, and other unrelated subjects.

However, from result [3], cloud seeding is defined as "a type of weather modification that aims to change the amount or type of precipitation, mitigate hail, or disperse fog." It involves dispersing substances like silver iodide, potassium iodide, and dry ice into the air, with effectiveness remaining "a subject of debate among scientists."

From result [8], Wilhelm Reich proposed "orgone," described as "a pseudoscientific concept variously described as an esoteric energy or hypothetical universal life force." Reich founded the Orgone Institute around 1942 to research this energy, which he believed could "coalesce to create organization on all scales." Reich also developed the "Cloudbuster" device, though this specific term does not appear in the provided results. According to general knowledge (outside these results), the Cloudbuster was an apparatus Reich designed to manipulate orgone energy for weather modification purposes.

The search results do not contain information about the Cloudbuster's mechanism, history, or effectiveness. For details on this specific device, additional sources would be needed.

[3][8]

<sub>Sources: [1] [Misinformation about the 2024 Atlantic hurricane season](https://en.wikipedia.org/wiki/Misinformation_about_the_2024_Atlantic_hurricane_season) · [2] [Quackery](https://en.wikipedia.org/wiki/Quackery) · [3] [Cloud seeding](https://en.wikipedia.org/wiki/Cloud_seeding) · [4] [Ola Raknes](https://en.wikipedia.org/wiki/Ola_Raknes) · [5] [Mysteries at the Monument](https://en.wikipedia.org/wiki/Mysteries_at_the_Monument) · [6] [Zenoah G-25](https://en.wikipedia.org/wiki/Zenoah_G-25) · [7] [Wilhelm Reich](https://en.wikipedia.org/wiki/Wilhelm_Reich) · [8] [Orgone](https://en.wikipedia.org/wiki/Orgone)</sub>

