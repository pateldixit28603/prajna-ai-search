# Prajna Daily — 2026-12-04

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (8/8 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Cloudflare will be fully post-quantum in 2027 — what is this about and why does it matter?

<sub>▲ 895 points on Hacker News · 446 comments</sub>

Cloudflare plans to be fully post-quantum by 2027, meaning its entire infrastructure will use cryptographic algorithms resistant to quantum computer attacks [1]. This matters because quantum computers could eventually break current public-key systems like RSA and ECC, exposing sensitive data protected by TLS/SSL. Post-quantum cryptography (PQC) replaces these with new mathematical approaches—such as lattice-based, hash-based, or code-based algorithms—that remain secure even against quantum adversaries [3]. The transition is urgent: "harvest now, decrypt later" attacks already collect encrypted traffic to decrypt once quantum computers are powerful enough [7]. Cloudflare's 2027 target aims to future-proof its services, ensuring customer data remains confidential as quantum technology advances. The company has already begun rolling out PQC key exchange support, combining classical and post-quantum algorithms for a gradual, secure migration [5][6]. This effort aligns with broader industry and NIST standardization moves to replace aging cryptography before quantum threats become practical [3][8].

<sub>Sources: [1] [Cloudflare will be fully post-quantum in 2027](https://blog.cloudflare.com/project-quantum-leap/) · [2] [Cloudflare targets 2029 for full post-quantum security](https://blog.cloudflare.com/post-quantum-roadmap/) · [3] [What Is Post-Quantum Cryptography? – NIST](https://www.nist.gov/cybersecurity/what-post-quantum-cryptography) · [4] [Explainer: What is post-quantum cryptography?](https://www.technologyreview.com/s/613946/explainer-what-is-post-quantum-cryptography/) · [5] [How to Enable Cloudflare Post-Quantum Key Exchange Support in Centmin Mod Nginx](https://blog.centminmod.com/2023/10/03/2860/how-to-enable-cloudflare-post-quantum-x25519kyber768-key-exchange-support-in-centmin-mod-nginx/) · [6] [State of the post-quantum Internet in 2025](https://blog.cloudflare.com/pq-2025/) · [7] [Quantum-Safe (Post-Quantum) Cryptography for Secure Network Infrastructures](https://doi.org/10.70593/978-93-7185-255-5_12) · [8] [Post-quantum cryptography](https://doi.org/10.1038/nature23461)</sub>

## AI & ML

### Prelude 9B open European model — what is this about and why does it matter?

<sub>▲ 945 points on Hacker News · 259 comments</sub>

Prelude 9B is an open-source European language model released on Hacker News in December 2026 [1]. It represents a significant development for European AI, offering a domestically trained large language model that reduces dependence on US or Chinese AI infrastructure. Its open nature enables research, customization, and compliance with European data sovereignty goals, making it important for the continent's AI ecosystem.

<sub>Sources: [1] [Prelude 9B open European model](https://openeurollm.eu/blog/prelude-announcement) · [2] [Europe according to the Founding Fathers and contemporary problems of European integration](https://doi.org/10.13166/jms/241684) · [3] [CASCADE: LLM-Powered JavaScript Deobfuscator at Google](https://arxiv.org/abs/2507.17691v2) · [4] [Weakening of the lithosphere beneath Scotian basin : prelude for initiation of subduction of Atlantic Ocean](https://doi.org/10.82308/23381) · [5] [The Prelude to the Deep Minimum between Solar Cycles 23 and 24: Interplanetary Scintillation Signatures in the Inner Heliosphere](https://arxiv.org/abs/1110.0437v2) · [6] [A Voicing-Based Model for Additive Harmony](https://doi.org/10.30535/mto.23.3.1) · [7] [Analysis, Performance, and Tension Perception of an Unmeasured Prelude for Harpsichord](https://doi.org/10.1525/mp.2016.34.1.1) · [8] [The "eight preludes for piano" of Frank Martin, a lecture recital, together with three recitals of selected works of J. S. Bach, L. V. Beethoven, J. Brahms, F. Chopin, I. Albeniz, R. Schumann, A. Scriabin, F. Liszt, and K. Szymanowski](https://digital.library.unt.edu/ark:/67531/metadc331301/)</sub>

### What is the new open-source project forma (A 1.2 MB pure-Rust rewrite of headless Blender built for AI agents — 3D B-rep modeling engine, CLI, and MCP server), and why is it getting attention?

<sub>★ 7,152 GitHub stars since 2026-12-02 · Rust</sub>

Forma is a 1.2 MB pure-Rust rewrite of headless Blender built for AI agents, released on Hacker News today (2026-12-04) [1]. It is gaining attention as a lightweight, headless 3D B-rep modeling engine with a CLI and MCP server, designed specifically for AI agent workflows rather than traditional artist-driven pipelines [1].

Key features and design goals:
- **Pure Rust implementation**: ~1.2 MB binary, no external dependencies
- **Headless operation**: No GUI required, suitable for automated/AI workflows
- **B-rep modeling engine**: Boundary representation for 3D geometry
- **CLI tools**: Command-line interface for integration into pipelines
- **MCP server**: Model-Context-Protocol server for AI agent communication
- **AI agent focus**: Built from the ground up for agent-based interaction with 3D content

This project represents a shift toward Rust-based tooling for AI/3D intersections, offering a dramatically smaller footprint than traditional Blender installations while maintaining core modeling capabilities.

<sub>Sources: [1] [1.2 MB pure-Rust rewrite of headless Blender built for AI agents](https://github.com/wrong-nebula/forma) · [2] [Forma Urbis Romae](https://en.wikipedia.org/wiki/Forma_Urbis_Romae) · [3] [Show HN: Marvin – build AI functions that use an LLM as a runtime](https://github.com/PrefectHQ/marvin) · [4] [Pro forma](https://en.wikipedia.org/wiki/Pro_forma) · [5] [The Predictive Value of Expenses Excluded from Pro Forma Earnings](https://doi.org/10.1023/a:1024472210359) · [6] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [7] [Usability Evaluation of Open Source Learning Management Systems](https://doi.org/10.14569/ijacsa.2020.0110652) · [8] [Compiling from Rust to WebAssembly](https://developer.mozilla.org/en-US/docs/WebAssembly/Guides/Rust_to_Wasm)</sub>

### What does the new AI research paper "AnyFlow 2.0: Large-Scale Video Diffusion Distillation with Distributional Trajectory Regression" propose, and why does it matter?

<sub>▲ 36 upvotes on Hugging Face Daily Papers</sub>

AnyFlow 2.0 proposes distributional trajectory regression (DTR), a single-stage diffusion distillation framework that jointly applies trajectory and distribution supervision to the same on-policy student states, enabling more accurate teacher velocity feedback and stable generation [1]. It matters because it overcomes prior joint distillation limitations—such as diversity loss from insufficient guidance in large transitions and mismatched supervision across states—by parameterizing the student's output trajectory within each large transition and applying both supervision types to intermediate states along that trajectory [1]. Experiments show AnyFlow 2.0 achieves state-of-the-art data-free distillation across text-to-image, text-to-video, and omnimodal diffusion models from 5.6B to 33B parameters, and demonstrates superior trajectory initialization in autoregressive video diffusion post-training [1].

<sub>Sources: [1] [AnyFlow 2.0: Large-Scale Video Diffusion Distillation with Distributional Trajectory Regression](https://arxiv.org/abs/2612.05524v1) · [2] [AnyFlow: Any-Step Video Diffusion Model with On-Policy Flow Map Distillation](https://arxiv.org/abs/2605.13724v1) · [3] [Parametric Trajectory Distillation for Few-Step Video Generation](https://doi.org/10.48550/arxiv.2610.11498) · [4] [CoDMD: Copula-aware Distribution Matching Distillation for Fast Video Generation](https://arxiv.org/abs/2606.21982v1) · [5] [MagicDistillation: Weak-to-Strong Video Distillation for Large-Scale Few-Step Synthesis](https://arxiv.org/abs/2503.13319v2) · [6] [Simplifying and Improving On-Policy Distillation for Few-Step Diffusion](https://doi.org/10.48550/arxiv.2610.18472) · [7] [TSD: Few-Step Video Diffusion with Temporal Subspace Distillation](https://doi.org/10.48550/arxiv.2611.39940) · [8] [Causal-rCM: A Unified Teacher-Forcing and Self-Forcing Open Recipe for Autoregressive Diffusion Distillation in Streaming Video Generation and Interactive World Models](https://doi.org/10.48550/arxiv.2606.25473)</sub>

### What does the new AI research paper "Signals, Not Verdicts: Stateful Runtime Protection for Tool-Using Agents" propose, and why does it matter?

<sub>▲ 28 upvotes on Hugging Face Daily Papers</sub>

PrismGuard proposes a runtime protection framework for tool-using agents that replaces monolithic verdicts with structured risk signals [1]. It uses a State Tracker to maintain two verdict-free fields—Task Intent and Execution Environment—and a question-conditioned Signal Guard that scores legal answer options in parallel with zero decoded tokens [1]. Deterministic rules combine these signals, allowing operators to tune blocking strictness or append questions for unseen domains without retraining [1]. This matters because existing monitors couple context handling with verdict generation, causing false alarms from truncated transcripts or hardcoded blocking policies during slow autoregressive decoding [1].

Across four offline action-safety benchmarks, PrismGuard achieves up to 91.02% F1 and outperforms baselines by up to 10.60 F1 points on multi-step STAC attacks [1]. Generative state compression reduces false-positive rates by up to 22.95 percentage points over fixed truncation [1]. On unseen contextual privacy risks (PrivacyLens), appending three questions to a frozen TS-Bench Guard yields 75.13% F1 at 10.73% FPR, outperforming prompt-adapted baselines by 3.89 to 49.75 F1 points with 57.63 points lower FPR than persistent security memory [1]. In closed-loop deployments with host replanning, the same frozen Guard cuts Qwen3.6 attack success from 36.58% to 8.26% on AgentDojo and from 36.36% to 15.19% on AgentDyn, retaining 89.41% benign utility at 138.7 ms mean Guard wait time—5.2x to 115x faster than baselines [1].

<sub>Sources: [1] [Signals, Not Verdicts: Stateful Runtime Protection for Tool-Using Agents](https://arxiv.org/abs/2612.06137v1) · [2] [SafeAgent: A Runtime Protection Architecture for Agentic Systems](https://doi.org/10.48550/arxiv.2604.17562) · [3] [Stateful Governance for Concurrent Agentic Systems](https://doi.org/10.48550/arxiv.2608.02764) · [4] [From Tool Connection to Execution Control: Benchmarking Security Invariants in MCP-Style Agent Runtimes](https://arxiv.org/abs/2606.29073v2) · [5] [Runtime Authorization of Self-Generated Subgoals in Long-Horizon Tool-Using AI Agents](https://arxiv.org/abs/2610.04975v1) · [6] [Metis: Typed Runtime Mediation for Tool-Using Software Agents](https://doi.org/10.48550/arxiv.2608.25322) · [7] [Runtime Authorization of Self-Generated Subgoals in Long-Horizon Tool-Using AI Agents](https://doi.org/10.2139/ssrn.7559180) · [8] [AID-Guard: Stateful Authorization for Delegated Agent Effects](https://doi.org/10.48550/arxiv.2608.21159)</sub>

## Gadgets

### What is the new open-source project WSM (Run macOS applications on your Windows desktop, with a background runtime and integrated app windows.), and why is it getting attention?

<sub>★ 2,995 GitHub stars since 2026-12-02 · C++</sub>

WSM is an open-source project that enables running macOS applications on a Windows desktop, gaining attention for its ability to integrate macOS app windows into the Windows environment through a background runtime. According to the Hacker News submission [1], the project allows users to run macOS applications directly on Windows, with the description noting a "background runtime and integrated app windows." This functionality addresses a long-standing demand among developers and enthusiasts who wish to access macOS-exclusive software without switching operating systems. The project's open-source nature on GitHub facilitates community contributions and troubleshooting, further driving its visibility. While the search results do not detail the specific technical implementation or performance metrics, the concept of cross-platform macOS application execution is notable in the current software landscape. The attention WSM receives likely stems from its practical utility and the growing interest in flexible development environments.

<sub>Sources: [1] [WSM: Run macOS applications on your Windows desktop](https://github.com/mxhm11cr/WSM) · [2] [A WSM-based Comparative Study of Vision Tracking Methodologies](https://doi.org/10.14569/ijacsa.2021.0120811) · [3] [The 1000 MPH Open Source Project](http://blogs.wsj.com/tech-europe/2012/10/09/what-start-ups-can-learn-from-a-1000-mph-car/) · [4] [Show HN: HelpHub lists tasks, that need to get done in open-source projects.](http://helphub.ws/) · [5] [Optimization Techniques Strategies for Enhanced Performance Using WSM Method](https://doi.org/10.46632/jdaai/4/1/2) · [6] [Show HN: Chakra – An open source WASM runtime in Rust](https://news.ycombinator.com/item?id=44086813) · [7] [A Multi-Criteria Decision-Making for Legacy System Modernization With FUCOM-WSM Approach](https://doi.org/10.1109/access.2024.3383917) · [8] [Show HN: MCP-Bash-Framework – Zero-Dependency Bash for Building MCP Servers](https://github.com/yaniv-golan/mcp-bash-framework)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 67,849 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1][2]. It is the eighth main entry in the series, following 2013's Grand Theft Auto V [1]. The story follows protagonists Jason Duval and Lucia Caminos, a criminal couple who uncover a statewide conspiracy after a botched score and become fugitives [1][4]. Set in the fictional US state of Leonida (based on Florida) and its Miami-inspired Vice City, the game parodies Floridian and 2020s American culture [1]. Lucia is the series' first non-optional playable female protagonist and was designed to mirror characters like Niko Bellic and Arthur Morgan [4][5]. The game's development began in 2014, with principal production starting after the 2018 launch of Red Dead Redemption 2, and Rockstar's global teams had more than doubled since then [1]. The promotional trailer "Grand Theft Auto VI: An Extended Look" premiered on Netflix and YouTube in August 2026, featuring 27 minutes of gameplay footage [2].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [3] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [4] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [5] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [6] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [7] [Grand Theft Auto modding](https://en.wikipedia.org/wiki/Grand_Theft_Auto_modding) · [8] [Jack Thompson (activist)](https://en.wikipedia.org/wiki/Jack_Thompson_(activist))</sub>

## Open Source

### Rex is now available to everyone — what is this about and why does it matter?

<sub>▲ 1,003 points on Hacker News · 350 comments</sub>

The search results do not contain information about a product or service called "Rex" being "available to everyone." The results cover diverse topics such as a post-trained cybersecurity model (result [1]), political and corporate figures (results [2], [7]), a NASA mission (result [3]), a TV series (result [4]), academic papers about T. rex (result [5]), architectural history (result [6]), and a Toy Story character (result [8]). No source explains what "Rex is now available to everyone" refers to or why it might matter.

<sub>Sources: [1] [Show HN: We post-trained a model that pen tests instead of refusing](https://www.argusred.com/cli) · [2] [Rex Tillerson](https://en.wikipedia.org/wiki/Rex_Tillerson) · [3] [OSIRIS-REx](https://en.wikipedia.org/wiki/OSIRIS-REx) · [4] [Hudson & Rex](https://en.wikipedia.org/wiki/Hudson_%26_Rex) · [5] [T. rex is Fierce, T. rex is Charismatic, T. rex is Litigious: Disruptive Objects in Affective Desirescapes](https://doi.org/10.1017/s0940739124000055) · [6] [Unstitching Rex Trueform: exploring apartheid modernity and architectural modernism through the Rex Trueform garment factory, Salt River 1937 - 2013](http://hdl.handle.net/11427/13371) · [7] [Rex Reed](https://en.wikipedia.org/wiki/Rex_Reed) · [8] [Partysaurus Rex](https://en.wikipedia.org/wiki/Partysaurus_Rex)</sub>

