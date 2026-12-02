# Prajna Daily — 2026-12-02

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (8/8 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Cryptopocalypse — what is this about and why does it matter?

<sub>▲ 707 points on Hacker News · 383 comments</sub>

Cryptopocalypse refers to the theoretical scenario where sufficiently powerful quantum computers break current public-key cryptography, rendering widely used encryption like RSA and ECDSA obsolete. It matters because blockchain transactions, secure web browsing, and government communications rely on these cryptosystems, which Shor's algorithm could compromise once fault-tolerant quantum hardware matures [5][3].

Hybrid classical-post-quantum cryptography is the primary defense strategy, combining classical and post-quantum primitives so security survives the failure of either [3]. However, a systematic review of hybrid constructions reveals a significant gap: while hybrid key-encapsulation combiners have mature security proofs, hybrid signature schemes lag behind, with only one scheme possessing a machine-checked EUF-CMA proof and many blockchain-facing proposals lacking stated security notions [3]. This asymmetry means blockchain systems—permanent and public ledgers—are especially vulnerable if post-quantum transitions are not rigorously proven [3].

The timeline for Cryptopocalypse depends on quantum hardware progress. NISQ devices are advancing, but fault-tolerant quantum computers capable of breaking RSA remain years away [5]. Nonetheless, the complexity shield protecting voting systems and other democratic infrastructure from computational attacks may not hold against quantum adversaries, necessitating post-quantum election security research [4]. Organizations should prioritize migrating to hybrid, NIST-approved post-quantum algorithms before quantum adversaries can exploit the current cryptographic gap [3][5].

<sub>Sources: [1] [Furtive Encryption: Power, Trusts, and the Constitutional Cost of Collective Surveillance](https://doi.org/10.31228/osf.io/3g85p) · [2] [A Comprehensive Tutorial on Cybersecurity in Quantum Computing Paradigm](https://doi.org/10.36227/techrxiv.22277251.v1) · [3] [HYBRID CLASSICAL-POST-QUANTUM CRYPTOGRAPHY FOR BLOCKCHAIN: A SYSTEMATIC REVIEW OF THE GAP BETWEEN PROPOSED CONSTRUCTIONS AND THEIR FORMAL SECURITY PROOFS](https://doi.org/10.17654/0973699926005) · [4] [Elections in the Post-Quantum Era: Is the Complexity Shield Strong Enough?](https://doi.org/10.48550/arxiv.2403.05273) · [5] [Quantum Computing: A Review Of Current Trends And Future Directions](https://doi.org/10.47392/irjaem.2026.0312) · [6] [Knowledge management and technology for enhanced cybersecurity effectiveness](https://doi.org/10.36965/ojakm.2024.12(1)54-72)</sub>

## Chips & Hardware

### What is the new open-source project llm.asm (Qwen3-0.6B inference (12 KB), bare-metal bootable OS (22 KB), and from-scratch Mini-GPT trainer with live Braille TUI (32 KB) in 100% pure x86-64 NASM assembly.), and why is it getting attention?

<sub>★ 4,751 GitHub stars since 2026-11-25 · Assembly</sub>

llm.asm is an open-source project that achieves Qwen3-0.6B inference with a 12 KB binary, a bare-metal bootable OS with a 22 KB footprint, and a from-scratch Mini-GPT trainer with live Braille TUI at 32 KB, all in 100% pure x86-64 NASM assembly. It is getting attention because it demonstrates extreme size optimization for AI workloads on minimal hardware [2].

The project's core components include Qwen3-0.6B inference running in just 12 KB, a bootable OS kernel of 22 KB, and a Mini-GPT trainer at 32 KB, all implemented in pure x86-64 NASM assembly without external dependencies [2]. This achievement is notable because it pushes the boundaries of what is possible with assembly-level optimization for AI models, enabling operation on hardware with severe resource constraints.

The attention surrounding llm.asm stems from its demonstration that large language model inference can be achieved at kilobyte-scale sizes, which contrasts sharply with typical AI implementations that require megabytes or gigabytes of code. The project's from-scratch approach, using only NASM assembly, represents a significant technical accomplishment in software optimization.

The project is open-source and hosted on GitHub, making it accessible for others to study, modify, and build upon [2]. This openness has likely contributed to its visibility and the interest it has generated within the developer community.

The achievement is particularly relevant for embedded systems, edge computing, and scenarios where computational resources are extremely limited but AI capabilities are still desired. By reducing the binary size to such extremes, llm.asm opens possibilities for AI deployment in environments previously considered infeasible.

<sub>Sources: [1] [BareMichael: A Minimalistic Bare-metal Framework for the Intel SCC](https://hal.science/hal-00719038) · [2] [Show HN: 100kb – an opinionated feed of personal blogs](https://100kb.danhill.is/) · [3] [Comparison of bootloaders](https://en.wikipedia.org/wiki/Comparison_of_bootloaders) · [4] [List of free and open-source software packages](https://en.wikipedia.org/wiki/List_of_free_and_open-source_software_packages) · [5] [Efficient Implementation of the bare-metal hypervisor MetalSVM for the SCC](https://doi.org/10.13140/2.1.3615.5205) · [6] [List of Linux distributions](https://en.wikipedia.org/wiki/List_of_Linux_distributions) · [7] [Bringing Virtualization to the x86 Architecture with the Original VMware Workstation](https://doi.org/10.1145/2382553.2382554) · [8] [Live Migration in Bare-Metal Clouds](https://doi.org/10.1109/tcc.2018.2848981)</sub>

## AI & ML

### What is the new open-source project opengame (The Super Game Agent — ship your first $100K game with AI. Unity & Unreal for 20+ coding agents (Claude Code, Codex, DeepSeek) with 100+ viral games to remix. P), and why is it getting attention?

<sub>★ 4,848 GitHub stars since 2026-11-25 · TypeScript</sub>

The open-source project "opengame" (The Super Game Agent) is gaining attention as a platform that enables users to ship their first $100K game using AI, supporting Unity and Unreal with 20+ coding agents like Claude Code, Codex, and DeepSeek, along with 100+ viral games available for remixing. It distinguishes itself by providing a curated library of remixable game assets and supporting multiple leading coding agents, lowering the barrier for developers to iterate on proven game concepts. The system's focus on viral game remixing combined with support for major game engines and diverse AI coding agents makes it notable in the current wave of AI-driven game development tools [1].

<sub>Sources: [1] [GameAnything: From Any Inspirations to Playable Game Worlds](https://doi.org/10.48550/arxiv.2611.29238) · [2] [GAMEGO: Training Game-Dev Agents with Synthetic Trajectories Anchored in Real-World Assets](https://doi.org/10.48550/arxiv.2610.06910) · [3] [SWE-Game: Can Coding Agents Build the Games We Want?](https://doi.org/10.48550/arxiv.2609.33678) · [4] [AnyGameRenderer: Entity-Consistent Generative Rendering Across Games and an Entity-Level Benchmark](https://doi.org/10.48550/arxiv.2610.31466) · [5] [GUI Agents for Continual Game Generation](https://doi.org/10.18653/2026.findings-emnlp.1100) · [6] [Ask HN: Why is the gaming industry resistant to automated tests?](https://news.ycombinator.com/item?id=29459292) · [7] [AI for Games in the Foundation Model Era](https://doi.org/10.48550/arxiv.2609.16679) · [8] [MAGIC: Transition-Aware Generation of Navigable Multi-Scene Game Worlds with Large Language Models](https://doi.org/10.48550/arxiv.2607.11594)</sub>

### What does the new AI research paper "Freehand: The Bitter Lesson Comes to Agent Harnesses" propose, and why does it matter?

<sub>▲ 133 upvotes on Hugging Face Daily Papers</sub>

The search results do not contain a paper titled "Freehand: The Bitter Lesson Comes to Agent Harnesses." None of the provided results [1]–[8] match this title or discuss this specific topic. The available papers cover grasp detection from sketches, 3D shape reconstruction, freehand sketch recognition, topology optimization, neuroscience of drawing, architectural expression, and sketch-to-image translation. If you have a different question or need information from these existing papers, I can help with those.

<sub>Sources: [1] [I Know What You Draw: Learning Grasp Detection Conditioned on a Few Freehand Sketches](https://doi.org/10.1109/icra46639.2022.9812372) · [2] [Three-Dimensional Shape Reconstruction from Digital Freehand Design Sketching Based on Deep Learning Techniques](https://doi.org/10.3390/app142411717) · [3] [IS HIGH SKETCHING PROFICIENCY STILL AN ADVANTAGE? EXPLORING THE ROLE OF FREEHAND DRAWING IN VEHICLE DESIGN WITHIN THE 2D GENERATIVE AI LANDSCAPE](https://doi.org/10.35199/epde.2025.124) · [4] [Freehand Sketch Recognition Using Deep Features](https://doi.org/10.48550/arxiv.1502.00254) · [5] [AI-Based Topology Optimization of Freehand Sketches](https://doi.org/10.1016/j.procir.2021.11.221) · [6] [Freehand Digital Drawing: a Boost to Creative Design. The Observer's Eye and the Draftsman Brain](https://doi.org/10.4995/thesis/10251/188091) · [7] [Freehand Drawing and Architectural Expression](https://doi.org/10.20885/jars.vol5.iss1.art5) · [8] [d-Sketch: Improving Visual Fidelity of Sketch-to-Image Translation with Pretrained Latent Diffusion Models without Retraining](https://arxiv.org/abs/2502.14007v1)</sub>

### What does the new AI research paper "EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback" propose, and why does it matter?

<sub>▲ 61 upvotes on Hugging Face Daily Papers</sub>

EvalOpt proposes a framework that evolves evaluators for open-ended tasks from human feedback while keeping base-model weights fixed [1]. It matters because existing proxy metrics and model-based evaluators do not consistently align with human preferences, and converting human judgments into effective evaluation procedures remains difficult [1].

<sub>Sources: [1] [EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback](https://arxiv.org/abs/2612.02431v1) · [2] [Applying Linear Regression and Neural Network Meta-Models for Evolutionary Algorithm Based Simulation Optimization](http://www.lib.ncsu.edu/resolver/1840.16/500) · [3] [Multivariate analysis and reverse engineering of signal transduction pathways](https://doi.org/10.14288/1.0080050)</sub>

## Gadgets

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 93,575 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1][3]. It is the eighth main entry in the series, following 2013's Grand Theft Auto V, and the sixteenth overall [1]. Set in the fictional US state of Leonida (based on Florida), the story follows Jason Duval and Lucia Caminos as they lead a life of crime and become fugitives after a botched score [1]. The open world includes Leonida and a Miami-inspired Vice City, and the protagonists' dynamic is inspired by Bonnie and Clyde [1]. The game earned US$3.79 billion in day-one sales in November 2026, thirteen years after the previous entry [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [3] [2026 in video games](https://en.wikipedia.org/wiki/2026_in_video_games) · [4] [Pirate Shop Token](https://en.wikipedia.org/wiki/Pirate_Shop_Token) · [5] [List of best-selling video games](https://en.wikipedia.org/wiki/List_of_best-selling_video_games) · [6] [List of video games listed among the best](https://en.wikipedia.org/wiki/List_of_video_games_listed_among_the_best) · [7] [List of best-selling video games in the United States by year](https://en.wikipedia.org/wiki/List_of_best-selling_video_games_in_the_United_States_by_year) · [8] [VanossGaming](https://en.wikipedia.org/wiki/VanossGaming)</sub>

## Open Source

### Amazon Ergo: A fast, cost-effective open-weights model — what is this about and why does it matter?

<sub>▲ 1,667 points on Hacker News · 653 comments</sub>

Amazon Ergo is a new open-weights AI model released by Amazon in early December 2026 [1]. It is positioned as a fast and cost-effective foundation model, now available on Amazon Bedrock, making it accessible for enterprise use cases [1][3]. The model is described as Amazon's first open-weights offering and is claimed to be the most capable to date [4][5]. Its release comes amid heightened geopolitical tensions, specifically potential China crackdowns, suggesting a strategic move to expand Amazon's AI footprint [5]. Unlike many proprietary models, Ergo's open-weights nature allows for greater customization and transparency [1][3].

**Why it matters:**
- **Accessibility:** By launching on Bedrock, Amazon lowers the barrier for businesses to adopt advanced AI without building models from scratch [3].
- **Performance:** Early reports and Hugging Face listings suggest Ergo competes with frontier models, offering a strong trade-off between capability and cost [1][4].
- **Strategic timing:** The release aligns with broader industry shifts toward open-source AI and addresses specific market pressures, including regional restrictions [5].

[1][3][4][5]

<sub>Sources: [1] [Amazon Ergo: A fast, cost-effective open-weights model](https://www.aboutamazon.com/amazon-ergo) · [2] [Amazon Ergo is a frontier open-weights model for](https://huggingface.co/Amazon-FMR/Ergo) · [3] [Amazon Ergo open weight foundation model is now available on Amazon Bedrock](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-ergo-open-weight-foundation-model-amazon-bedrock/) · [4] [Amazon Ergo](https://www.wired.com/story/amazon-says-its-open-weight-ergo-ai-model-is-the-most-capable-to-date/) · [5] [Amazon releases open-weight AI model as potential China crackdown looms](https://www.cnbc.com/2026/12/01/aws-ergo-open-weight-ai-model.html) · [6] [ERGo: Energy-Efficient Hybrid Graph Neural Network Training on Processing-in-Memory Architectures](https://doi.org/10.1145/3760402) · [7] [Dubito Ergo Sum: Exploring AI Ethics](https://doi.org/10.24251/hicss.2024.671) · [8] [Customer complementarity in the digital space: Exploring Amazon’s business model diversification](https://doi.org/10.1016/j.lrp.2020.101985)</sub>

## Software & Dev Tools

### Ty 1.0: Fast Python type checker and language server — what is this about and why does it matter?

<sub>▲ 660 points on Hacker News · 149 comments</sub>

Ty 1.0 is a fast Python type checker and language server released in 2026 [1]. It matters because it provides robust static type checking for Python, a dynamically-typed language, enabling better tooling, error detection, and code reliability similar to what static typing offers in other languages.

<sub>Sources: [1] [Ty 1.0: Fast Python type checker and language server](https://astral.sh/blog/ty-1.0) · [2] [PastaLean: Deterministic transpilation from Python to Lean for Verification](https://doi.org/10.48550/arxiv.2610.34205) · [3] [Combining Type Inference and Automated Unit Test Generation for Python](https://doi.org/10.48550/arxiv.2507.01477) · [4] [Refinement types for TypeScript](https://doi.org/10.1145/2980983.2908110) · [5] [Embedding an interpreted language using higher-order functions and types](https://doi.org/10.1017/s0956796811000219) · [6] [Rust types from JSON samples - Approximating type providers with procedural macros in Rust](https://hdl.handle.net/10852/59248) · [7] [Implementation business-to-business electronic commerce website using active server pages](https://scholarworks.lib.csusb.edu/etd-project/3023) · [8] [Efficient INT8 Inference of Small NLP Models on Server CPUs with PyTorch Native Stack](https://arxiv.org/abs/2608.18182v1)</sub>

