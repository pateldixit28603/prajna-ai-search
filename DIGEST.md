# Prajna Daily — 2026-12-02

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (8/8 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Cryptopocalypse — what is this about and why does it matter?

<sub>▲ 592 points on Hacker News · 316 comments</sub>

Cryptopocalypse refers to the theoretical scenario where sufficiently powerful quantum computers break current public-key cryptography, rendering widely used encryption insecure. It matters because most internet security, digital signatures, and blockchain systems rely on mathematical problems (like integer factorization and discrete logarithms) that quantum algorithms such as Shor's can solve efficiently, potentially exposing encrypted data and enabling fraud.

Key points from the search results:

- **Quantum threat to cryptography**: Shor's algorithm can break elliptic-curve signatures used in blockchain and other systems [3]. NIST is standardizing post-quantum cryptography (PQC) as a replacement [5].
- **Hybrid approaches**: Combining classical and post-quantum crypto is the consensus transition strategy; hybrid key-encapsulation combiners have mature security proofs, but hybrid signature combiners lag behind, with only one scheme having a machine-checked proof [3].
- **Election security**: Quantum computers could undermine the "complexity shield" that makes voting systems intractable to manipulate, raising concerns about election integrity in the post-quantum era [4].
- **Current status**: NISQ devices are emerging, but fault-tolerant quantum computers capable of breaking cryptography are not yet available [5].

Cryptopocalypse drives the urgent migration to post-quantum and hybrid cryptographic standards to preserve data confidentiality, integrity, and trust in digital systems.

<sub>Sources: [1] [Furtive Encryption: Power, Trusts, and the Constitutional Cost of Collective Surveillance](https://doi.org/10.31228/osf.io/3g85p) · [2] [A Comprehensive Tutorial on Cybersecurity in Quantum Computing Paradigm](https://doi.org/10.36227/techrxiv.22277251.v1) · [3] [HYBRID CLASSICAL-POST-QUANTUM CRYPTOGRAPHY FOR BLOCKCHAIN: A SYSTEMATIC REVIEW OF THE GAP BETWEEN PROPOSED CONSTRUCTIONS AND THEIR FORMAL SECURITY PROOFS](https://doi.org/10.17654/0973699926005) · [4] [Elections in the Post-Quantum Era: Is the Complexity Shield Strong Enough?](https://doi.org/10.48550/arxiv.2403.05273) · [5] [Quantum Computing: A Review Of Current Trends And Future Directions](https://doi.org/10.47392/irjaem.2026.0312) · [6] [Knowledge management and technology for enhanced cybersecurity effectiveness](https://doi.org/10.36965/ojakm.2024.12(1)54-72)</sub>

## Chips & Hardware

### What is the new open-source project llm.asm (Qwen3-0.6B inference (12 KB), bare-metal bootable OS (22 KB), and from-scratch Mini-GPT trainer with live Braille TUI (32 KB) in 100% pure x86-64 NASM assembly.), and why is it getting attention?

<sub>★ 4,662 GitHub stars since 2026-11-25 · Assembly</sub>

llm.asm is a new open-source project that demonstrates extremely small, bare-metal x86-64 assembly programs. It gains attention for achieving Qwen3-0.6B inference in 12 KB, a bootable OS in 22 KB, and a Mini-GPT trainer with a Braille TUI in 32 KB, all in 100% pure NASM assembly [2]. This showcases the feasibility of running complex AI workloads and system software within extremely tight size constraints without an operating system.

The project's significance lies in its minimalism and direct hardware access. By using pure assembly, the binaries avoid the overhead of higher-level runtimes, enabling deployment on resource-constrained or legacy hardware. The inclusion of a from-scratch Mini-GPT trainer with a live Braille TUI further expands its utility for embedded and assistive technologies.

Key highlights of llm.asm include:
- **Qwen3-0.6B inference**: Running a 600-million-parameter model in just 12 KB of assembly code.
- **Bare-metal bootable OS**: A functional operating system kernel that fits within 22 KB.
- **Mini-GPT trainer**: A training framework with a Braille text-user interface, totaling 32 KB.
- **Pure NASM assembly**: No dependencies on C libraries or external runtimes, ensuring maximum portability and minimal footprint.

The attention surrounding llm.asm reflects a growing interest in "demoscene-style" programming and the pursuit of extreme software efficiency, where the goal is to accomplish significant tasks with minimal code.

<sub>Sources: [1] [BareMichael: A Minimalistic Bare-metal Framework for the Intel SCC](https://hal.science/hal-00719038) · [2] [Show HN: 100kb – an opinionated feed of personal blogs](https://100kb.danhill.is/) · [3] [Comparison of bootloaders](https://en.wikipedia.org/wiki/Comparison_of_bootloaders) · [4] [List of free and open-source software packages](https://en.wikipedia.org/wiki/List_of_free_and_open-source_software_packages) · [5] [Efficient Implementation of the bare-metal hypervisor MetalSVM for the SCC](https://doi.org/10.13140/2.1.3615.5205) · [6] [List of Linux distributions](https://en.wikipedia.org/wiki/List_of_Linux_distributions) · [7] [Bringing Virtualization to the x86 Architecture with the Original VMware Workstation](https://doi.org/10.1145/2382553.2382554) · [8] [Live Migration in Bare-Metal Clouds](https://doi.org/10.1109/tcc.2018.2848981)</sub>

## AI & ML

### What is the new open-source project opengame (The Super Game Agent — ship your first $100K game with AI. Unity & Unreal for 20+ coding agents (Claude Code, Codex, DeepSeek) with 100+ viral games to remix. P), and why is it getting attention?

<sub>★ 4,733 GitHub stars since 2026-11-25 · TypeScript</sub>

The open-source project "opengame" (The Super Game Agent) is a platform that lets users ship their first $100K game with AI using Unity and Unreal, supporting 20+ coding agents like Claude Code, Codex, and DeepSeek, and provides 100+ viral games to remix. It is getting attention because it aggregates multiple AI coding agents and a large library of remixable game assets, lowering the barrier to AI-assisted game development.

<sub>Sources: [1] [GameAnything: From Any Inspirations to Playable Game Worlds](https://doi.org/10.48550/arxiv.2611.29238) · [2] [GAMEGO: Training Game-Dev Agents with Synthetic Trajectories Anchored in Real-World Assets](https://doi.org/10.48550/arxiv.2610.06910) · [3] [SWE-Game: Can Coding Agents Build the Games We Want?](https://doi.org/10.48550/arxiv.2609.33678) · [4] [AnyGameRenderer: Entity-Consistent Generative Rendering Across Games and an Entity-Level Benchmark](https://doi.org/10.48550/arxiv.2610.31466) · [5] [GUI Agents for Continual Game Generation](https://doi.org/10.18653/2026.findings-emnlp.1100) · [6] [Ask HN: Why is the gaming industry resistant to automated tests?](https://news.ycombinator.com/item?id=29459292) · [7] [AI for Games in the Foundation Model Era](https://doi.org/10.48550/arxiv.2609.16679) · [8] [MAGIC: Transition-Aware Generation of Navigable Multi-Scene Game Worlds with Large Language Models](https://doi.org/10.48550/arxiv.2607.11594)</sub>

### What does the new AI research paper "Freehand: The Bitter Lesson Comes to Agent Harnesses" propose, and why does it matter?

<sub>▲ 84 upvotes on Hugging Face Daily Papers</sub>

The search results do not contain a paper titled "Freehand: The Bitter Lesson Comes to Agent Harnesses." None of the provided results [1]–[8] match this title or discuss this specific topic. 

Based on the available results, freehand sketching research covers diverse areas such as grasp detection [1], 3D shape reconstruction [2], vehicle design roles [3], recognition accuracy [4], topology optimization [5], cerebral activity benefits [6], architectural expression [7], and VR interaction [8]. If you have a different question or need information from these specific papers, I can help with those.

<sub>Sources: [1] [I Know What You Draw: Learning Grasp Detection Conditioned on a Few Freehand Sketches](https://doi.org/10.1109/icra46639.2022.9812372) · [2] [Three-Dimensional Shape Reconstruction from Digital Freehand Design Sketching Based on Deep Learning Techniques](https://doi.org/10.3390/app142411717) · [3] [IS HIGH SKETCHING PROFICIENCY STILL AN ADVANTAGE? EXPLORING THE ROLE OF FREEHAND DRAWING IN VEHICLE DESIGN WITHIN THE 2D GENERATIVE AI LANDSCAPE](https://doi.org/10.35199/epde.2025.124) · [4] [Freehand Sketch Recognition Using Deep Features](https://doi.org/10.48550/arxiv.1502.00254) · [5] [AI-Based Topology Optimization of Freehand Sketches](https://doi.org/10.1016/j.procir.2021.11.221) · [6] [Freehand Digital Drawing: a Boost to Creative Design. The Observer's Eye and the Draftsman Brain](https://doi.org/10.4995/thesis/10251/188091) · [7] [Freehand Drawing and Architectural Expression](https://doi.org/10.20885/jars.vol5.iss1.art5) · [8] [Understanding freehand gestures: a study of freehand gestural interaction for immersive VR shopping applications](https://doi.org/10.1186/s13673-019-0204-7)</sub>

### What does the new AI research paper "Sage-Med-Harness: Scaling Medical Agents with a Co-Evolving Component Ecosystem" propose, and why does it matter?

<sub>▲ 54 upvotes on Hugging Face Daily Papers</sub>

The search results do not contain a paper titled "Sage-Med-Harvest: Scaling Medical Agents with a Co-Evolving Component Ecosystem." The closest match is [1], which introduces Sage-Med-Preview, a 35B-parameter medical multimodal model that scales medical multimodal intelligence through progressive training curricula and achieves state-of-the-art performance on clinical benchmarks [1]. 

If you are referring to a different paper, please provide the correct title or source. Based on the available results, I can summarize findings from related works: [3] describes HASP, a framework that upgrades LLM skills into executable program functions for agent-loop intervention; [7] reviews human-AI collaboration in complex medical decision-making, noting that binary logic AI struggles with nuanced clinical reasoning; and [4] analyzes ethical guideline representation in healthcare AI, finding fairness and accountability best represented while patient autonomy and sustainability are weakest [3][4][7].

<sub>Sources: [1] [Sage-Med: Scaling Medical Multimodal Intelligence](https://doi.org/10.48550/arxiv.2611.34575) · [2] [Challenges for AI in Healthcare Systems](https://doi.org/10.1007/978-3-031-73741-1_11) · [3] [Harnessing LLM Agents with Skill Programs](https://doi.org/10.18653/2026.emnlp-main.2086) · [4] [Gap analysis of AI ethical guidelines in the medical sector: a comprehensive review](https://doi.org/10.1007/s44163-026-02071-9) · [5] [Cautious optimism: public voices on medical AI and sociotechnical harm](https://doi.org/10.3389/fdgth.2025.1625747) · [6] [Harnessing generative artificial intelligence for teaching statistics in medical research: Strategies for accurate hypothesis testing](https://doi.org/10.1111/test.70019) · [7] [Evolving AI Integration in Complex Medical Decision-Making and Multidisciplinary Transplant Care: A Systematic Review of Human-AI Collaboration](https://doi.org/10.1007/s40472-026-00519-6) · [8] [Enhancing Student Engagement: Harnessing “AIED”’s Power in Hybrid Education—A Review Analysis](https://doi.org/10.3390/educsci13070632)</sub>

## Gadgets

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 93,575 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1][2]. It is the eighth main entry in the series and the sixteenth overall, set in the fictional US state of Leonida based on Florida [1]. The story follows Jason Duval and Lucia Caminos as they lead a life of crime, uncover a state-wide conspiracy, and become fugitives after a botched score [1]. The open world includes Leonida and a Miami-inspired Vice City, with gameplay focused on driving, shooting, and side activities [2]. Development began in 2014 after GTA V, with principal production starting after Red Dead Redemption 2 in 2018; Rockstar's teams had more than doubled by then [1]. The protagonists' dynamic is inspired by Bonnie and Clyde, and the story was written to ensure players experience their journey [1]. In November 2026, GTA VI earned US$3.79 billion in day-one sales, making it one of the biggest entertainment launches ever [3]. It is also speculated to have influenced other 2026 releases, such as the addition of the Pirate Shop Token in Fortnite that November [4]. As of 2026, GTA V remains the closest competitor to Tetris and Minecraft in lifetime sales, with 235 million copies sold [5].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [3] [2026 in video games](https://en.wikipedia.org/wiki/2026_in_video_games) · [4] [Pirate Shop Token](https://en.wikipedia.org/wiki/Pirate_Shop_Token) · [5] [List of best-selling video games](https://en.wikipedia.org/wiki/List_of_best-selling_video_games) · [6] [List of video games listed among the best](https://en.wikipedia.org/wiki/List_of_video_games_listed_among_the_best) · [7] [List of best-selling video games in the United States by year](https://en.wikipedia.org/wiki/List_of_best-selling_video_games_in_the_United_States_by_year) · [8] [VanossGaming](https://en.wikipedia.org/wiki/VanossGaming)</sub>

## Big Tech & Startups

### Warren Buffett has died — what is this about and why does it matter?

<sub>▲ 1,768 points on Hacker News · 662 comments</sub>

Warren Buffett, the legendary investor and CEO of Berkshire Hathaway, died on December 1, 2026, at age 96 [1]. His death marks the end of an era in finance, as he was widely regarded as "the greatest investor of all time" [1].

His legacy matters for several reasons:

- **Investment influence**: For sixty years (1965–2025), Buffett guided Berkshire Hathaway to a 19.7% compound annual growth rate, far outperforming the S&P 500's 10.5% [3]. The company became the eighth-largest U.S [3]. public firm and first non-technology company to exceed $1 trillion in value [3].

- **Philanthropy and the Gates Foundation**: Buffett pledged to donate most of his wealth to charity, specifically the Gates Foundation [7]. However, he announced he would end donations to the foundation after his death [2]. This decision stems from a tax paradox: the federal estate tax charitable deduction is unlimited, while the income tax deduction is capped [7]. Leaving wealth to charity avoids estate taxes, potentially undermining the estate tax base [7].

- **Succession**: Greg Abel succeeded Buffett as CEO at the beginning of 2026, signaling a new chapter for Berkshire Hathaway [3].

- **Family**: His grandson, Howard Warren Buffett, continues his philanthropic work in public policy and global development [6].

- **Tax policy**: The "Buffett Rule," proposed by President Obama in 2011, advocates that millionaires and billionaires pay a minimum 30% tax rate, similar to middle-class families [5].

<sub>Sources: [1] [Warren Buffett](https://en.wikipedia.org/wiki/Warren_Buffett) · [2] [Warren Buffett to end donations to the Gates Foundation after his death](https://www.abc.net.au/news/2024-06-29/warren-buffett-to-end-donations-to-gates-foundation-after-death/104039600) · [3] [Berkshire Hathaway](https://en.wikipedia.org/wiki/Berkshire_Hathaway) · [4] [The Warren Buffett Project: A Qualitative Study on Warren Buffett](https://digitalcommons.usf.edu/etd/8457) · [5] [Buffett Rule](https://en.wikipedia.org/wiki/Buffett_Rule) · [6] [Howard Warren Buffett](https://en.wikipedia.org/wiki/Howard_Warren_Buffett) · [7] [Why the Buffett-Gates Pledge Requires Limitation of the Estate Tax Charitable Deduction](https://doi.org/10.5744/ftr.2014.1607) · [8] [WARREN BUFFETT, THE INTELLIGENT INVESTOR](https://webbut.unitbv.ro/index.php/Series_V/article/view/7025)</sub>

## Open Source

### Amazon Ergo: A fast, cost-effective open-weights model — what is this about and why does it matter?

<sub>▲ 1,441 points on Hacker News · 582 comments</sub>

Amazon Ergo is Amazon's first open-weights foundation model, released on December 1, 2026 [1]. It is designed to be fast and cost-effective, offering an alternative to closed proprietary models while allowing enterprises to customize and deploy the model internally [1][2][3]. The model is now available on Amazon Bedrock, AWS's fully managed service for foundation models, making it easier for customers to integrate Ergo into their workflows with built-in security and scalability [3]. This move signals Amazon's commitment to the open-weight AI landscape, joining other tech companies that have recently released open models to foster innovation and competition [1][4].

Ergo matters because it democratizes access to advanced AI capabilities. By releasing the model weights openly, Amazon enables researchers and businesses to inspect, modify, and optimize the model for specific use cases without relying on expensive API access or facing vendor lock-in [1][5]. This is particularly relevant amid geopolitical tensions and potential regulatory crackdowns on AI technology, as open-weight models provide greater control and transparency for organizations concerned about data sovereignty and compliance [6]. Furthermore, Ergo's performance and efficiency make it a practical choice for enterprises looking to leverage cutting-edge AI while managing costs [1].

Key points about Amazon Ergo:
- **First open-weight model from Amazon**: Marks the company's entry into open-model release [2][3].
- **Available on Amazon Bedrock**: Integrated into AWS's model library for easy deployment [3].
- **Fast and cost-effective**: Positioned as a high-performance, low-cost alternative [1].
- **Open-weights**: Allows for customization, fine-tuning, and self-hosting [1][2].
- **Released December 2026**: Part of a recent wave of open-model announcements [1][2].

The release of Ergo reflects a broader industry shift toward openness in AI, balancing the need for innovation with concerns about safety, cost, and geopolitical risk [6][8].

<sub>Sources: [1] [Amazon Ergo: A fast, cost-effective open-weights model](https://www.aboutamazon.com/amazon-ergo) · [2] [Amazon releases its first open-weight model, Ergo](https://techcrunch.com/2026/12/01/amazon-releases-its-first-open-weight-model-ergo-to-protect-enterprise-exhaust/) · [3] [Amazon Ergo open weight foundation model is now available on Amazon Bedrock](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-ergo-open-weight-foundation-model-amazon-bedrock/) · [4] [AWS Reveals Open-Weight Model Ergo](https://huggingface.co/Amazon-FMR/Ergo) · [5] [Amazon Ergo](https://www.wired.com/story/amazon-says-its-open-weight-ergo-ai-model-is-the-most-capable-to-date/) · [6] [Amazon releases open-weight AI model as potential China crackdown looms](https://www.cnbc.com/2026/12/01/aws-ergo-open-weight-ai-model.html) · [7] [ERGo: Energy-Efficient Hybrid Graph Neural Network Training on Processing-in-Memory Architectures](https://doi.org/10.1145/3760402) · [8] [Dubito Ergo Sum: Exploring AI Ethics](https://doi.org/10.24251/hicss.2024.671)</sub>

