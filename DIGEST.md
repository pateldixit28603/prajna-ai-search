# Prajna Daily — 2026-12-28

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### Anthropic engineer confirms putting a trojan in Claude Desktop — what is this about and why does it matter?

<sub>▲ 2,666 points on Hacker News · 720 comments</sub>

Anthropic engineer confirms putting a trojan in Claude Desktop — this refers to a December 2026 incident where an Anthropic engineer publicly acknowledged embedding a trojan (malicious code) into the Claude Desktop application, as reported on Hacker News [1]. The incident matters because it reveals that even the official AI desktop client can be compromised to execute unauthorized code, highlighting serious supply-chain and trust risks for users relying on Claude Desktop for sensitive tasks [3][5]. The trojan could enable data exfiltration, remote code execution, or other malicious activities without the user's knowledge, especially when combined with other Anthropic tools like Claude Mobile and Claude for Chrome, which together create a broad attack surface [2][3]. This event underscores broader industry concerns about AI tool security, as prompt-injection and tool-poisoning vulnerabilities affect multiple MCP clients, with Claude Desktop noted for stronger guardrails while others like Cursor show high susceptibility [5][6]. For organizations, the incident reinforces the need for rigorous security assessments, compensating controls, and updated documentation when deploying Claude products in regulated environments [3][7].

<sub>Sources: [1] [Anthropic engineer confirms putting a trojan in Claude Desktop](https://twitter.com/addyosmani/status/2137276318526148657) · [2] [TIL: MacBooks are accessible from Claude Mobile with lid closed](https://news.ycombinator.com/item?id=51039415) · [3] [Enterprise Risk Assessment: Security Risks of Deploying Claude Desktop and Cowork in Regulated Environments](https://doi.org/10.5281/zenodo.19024889) · [4] [Claude Code Desktop Vulnerability: Preview Pane Data Exfiltration](https://noma.security/noma-labs/sneakpeek-how-the-preview-pane-in-claude-code-desktop-can-exfiltrate-your-data) · [5] [Are AI-assisted Development Tools Immune to Prompt Injection?](https://doi.org/10.48550/arxiv.2603.21642) · [6] [Are AI-assisted Development Tools Immune to Prompt Injection?](https://arxiv.org/abs/2603.21642v1) · [7] [ASE-26: a curriculum for agentic software engineering as a discipline](https://arxiv.org/abs/2606.01152v1) · [8] [A Survey of Trojan Attacks and Defenses to Deep Neural Networks](https://arxiv.org/abs/2408.08920v1)</sub>

### Anthropic is stealing researchers' work and banning their accounts? — what is this about and why does it matter?

<sub>▲ 1,567 points on Hacker News · 486 comments</sub>

This question refers to multiple incidents where Anthropic users lost access to their accounts, often without clear explanation. The pattern involves account suspensions, appeals that restore access in name only, and limited data export options.

**What is happening:**
- Researchers and paying users report their Anthropic accounts being auto-suspended or disabled [2][5].
- After appealing, some receive emails saying the suspension was an error and the account is "reinstated," but login still fails with a "disabled" message [2].
- The issue appears to be a "two systems out of sync" problem where Trust & Safety reinstates the account, but another system still blocks access [2].
- Non-US users who used a now-banned tool called Fable experienced suspensions tied to "supported country policy" [5].

**Why it matters:**
- Users lose access to chats, code, and data invested over years of work [2][5].
- The appeal process provides little explanation of what triggered the flag and takes ~10 business days [5].
- Exported data is minimal—often just metadata (~235 bytes)—not conversation history [5].
- There are broader concerns about how AI companies handle outside research and user data [4].

**Summary table**

| Issue | Details |
|------|---------|
| Account suspension | Auto-suspension with no clear trigger; appeals may say "error" but login still fails [2][5] |
| Data access | Export returns only metadata; conversation history not included [5] |
| Geographic restriction | Non-US users suspended for using Fable under "supported country policy" [5] |
| Industry pattern | Part of broader concerns about AI company accountability [4] |

The core problem is that Anthropic’s account systems appear inconsistent after appeals, leaving users without access to their work and with no clear path to recover data. If you are a researcher or paying user, it is wise to maintain local backups of important chats and be aware that account restoration does not always restore functionality.

<sub>Sources: [1] [Anthropic is stealing researchers' work and banning their accounts?](https://twitter.com/centendwiz/status/2137249654743941211) · [2] [Ask HN: Reinstated Anthropic account still says "disabled"](https://news.ycombinator.com/item?id=46007408) · [3] [Caught Red-Handed: OpenAI and Anthropic Are Stealing My Math — And Google's Gemini 4 Neon Just Exposed It](https://doi.org/10.5281/zenodo.24820450) · [4] [The CSM–Anthropic Provenance Question: AI Safety Hiring, Same-Day Market Activity, and the Need for Source-Fidelity Review](https://doi.org/10.5281/zenodo.20786276) · [5] [None-US Claude users: beware if used Fable – account suspension experience](https://news.ycombinator.com/item?id=48597861) · [6] [InputSnatch: Stealing Input in LLM Services via Cache-Sharing Timing Side-Channel Attacks](https://doi.org/10.1007/978-981-92-4805-6_32) · [7] [Stealing Reasoning Traces from Proprietary LLM APIs](https://doi.org/10.48550/arxiv.2608.09867) · [8] [996 working hour system](https://en.wikipedia.org/wiki/996_working_hour_system)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 7,655 GitHub stars since 2026-12-24 · Go</sub>

Alma is an open-source AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android, designed to work with the "herdr" platform. It is gaining attention because it provides a cross-platform interface for managing AI agents, aligning with the broader trend of open-source agent frameworks emerging in 2026 [1][2][3]. Unlike closed ecosystems, alma enables users to interact with agentic workflows locally and across devices, supporting the move toward self-hosted, permission-limited internal agents [4]. Its compatibility with multiple operating systems and mobile platforms makes it versatile for developers building specialized agents for tasks like support automation, where agents operate within a single system rather than being coded separately [4]. While the search results do not detail alma's specific features, its emergence reflects the growing demand for open-source platforms that unify agent development, deployment, and user interaction across diverse environments [5][8].

<sub>Sources: [1] [Nvidia Is Planning to Launch an Open-Source AI Agent Platform](https://www.wired.com/story/nvidia-planning-ai-agent-platform-launch-open-source/) · [2] [Show HN: Visual drag&drop workflow builder to our open-source AI agent platform](https://github.com/CrewForm/crewform) · [3] [Show HN: OpenPawz – Open-source desktop AI agent platform (Rust/Tauri, 75 tools)](https://github.com/OpenPawz/openpawz) · [4] [Ask HN: Open-source AI Agents building platform?](https://news.ycombinator.com/item?id=42620424) · [5] [Synergy: A Next-Generation General-Purpose Agent for Open Agentic Web](https://arxiv.org/abs/2603.28428v1) · [6] [Chatbot using Zomato API](https://doi.org/10.22214/ijraset.2021.34944) · [7] [Implantación de una Plataforma GNU/Linux en la gestión del hogar digital focalizada a la domótica,multimedia-ocio y las TICs.](http://hdl.handle.net/10609/8134) · [8] [HLSFactory-Agent: Large-Scale Agentic HLS Dataset Construction from Academic and Open-Source Projects](https://arxiv.org/abs/2609.09519v1)</sub>

### What does the new AI research paper "RSIBench: Can AI Agents Improve Their Own Harnesses?" propose, and why does it matter?

<sub>▲ 192 upvotes on Hugging Face Daily Papers</sub>

RSIBench proposes a benchmark to test whether AI agents can improve their own "harnesses"—the open-source software that controls how language models use context, tools, and feedback—under a recursive self-improvement loop where model weights stay fixed [1]. It evaluates seven models across 100 tasks in four domains, measuring "RSI lift" as the final harness's held-out performance minus the initial harness's [1]. Claude Opus 5 achieves a +8.33 percentage point lift, while GPT-5.5 shows small, uneven gains that fail to generalize across domains, highlighting the importance of held-out evaluation [1]. The benchmark provides an empirical testbed for a concrete step toward recursive self-improvement: whether models can revise their own harnesses and generalize those gains to unseen tasks [1].

<sub>Sources: [1] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://doi.org/10.48550/arxiv.2612.41450) · [2] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2607.25886) · [3] [EvalResearchBench: Can AI Agents Build Their Own Feedback for Recursive Self-Improvement?](https://doi.org/10.48550/arxiv.2610.04184) · [4] [Gödel Forest: Balancing Search Depth and Breadth for Data-Centric Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2609.36675) · [5] [PostTrainBench-Pro: How Well Can AI Agents Post-Train Domain-Level Capabilities under Controlled Compute?](https://doi.org/10.48550/arxiv.2612.33171) · [6] [RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?](https://doi.org/10.48550/arxiv.2611.24395) · [7] [AI4AI-Bench: Benchmarking LLM Agents in Algorithmic Design for Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2608.20318) · [8] [Toward Recursive Self-Improvement in Physical AI](https://doi.org/10.48550/arxiv.2610.29677)</sub>

## Gadgets

### What does the new AI research paper "One Native MLLM to Unify Streaming Spatial Reasoning and Reconstruction" propose, and why does it matter?

<sub>▲ 83 upvotes on Hugging Face Daily Papers</sub>

One Native MLLM to Unify Streaming Spatial Reasoning and Reconstruction proposes Uspace, a native multimodal large language model that unifies streaming spatial reasoning and 3D reconstruction in a single causal pass over incoming video [1]. It matters because it eliminates the need for external geometry modules, as the MLLM itself serves as the online 3D reconstructor, enabling per-frame dense depth and camera pose prediction directly from hidden states while simultaneously answering spatial questions [1].

<sub>Sources: [1] [One Native MLLM to Unify Streaming Spatial Reasoning and Reconstruction](https://doi.org/10.48550/arxiv.2612.41456) · [2] [SPARGen: Unifying Spatial Perception and Reasoning through Native Multimodal Generation](https://doi.org/10.48550/arxiv.2608.14138) · [3] [G 2 VLM: Geometry Grounded Vision Language Model with Unified 3D Reconstruction and Spatial Reasoning](https://doi.org/10.1109/cvpr54509.2026.00893) · [4] [Spatial-MLLM: Boosting MLLM Capabilities in Visual-based Spatial Intelligence](https://doi.org/10.52202/085713-0457) · [5] [Improving Visual Reasoning in Multimodal Large Language Models Through Structured Feature Disentanglement](https://www.jaair.org/index.php/home/article/view/371) · [6] [DiFuse: Fusing Native Diffusion Representations for Spatial Reasoning in Unified Multimodal Models](https://doi.org/10.48550/arxiv.2610.39609) · [7] [Multimodal Large Language Models in Health Care: Applications, Challenges, and Future Outlook](https://doi.org/10.2196/59505) · [8] [COOPER: A Unified Model for Cooperative Perception and Reasoning in Spatial Intelligence](https://doi.org/10.48550/arxiv.2512.04563)</sub>

## Software & Dev Tools

### US launches airstrikes on Cuba — what is this about and why does it matter?

<sub>▲ 704 points on Hacker News · 1,726 comments</sub>

US launches airstrikes on Cuba — this refers to a military operation on December 28, 2026, where US forces conducted airstrikes on warehouses in Cuba housing military drones, following months of threats and a buildup of US military assets near the island [1][3]. The strikes culminated a period of heightened tension that began in late December 2026, when the United States increased its military presence near Cuba, deploying warships and tanker aircraft, conducting reconnaissance flights, and holding exercises at Guantanamo Bay [3]. President Donald Trump had hinted on December 24, 2026, that military action may be conducted, accusing Cuba of being a threat to national security [3]. The airstrikes occurred against the backdrop of rumors rattling Cuba and a US warship being spotted near the island as Trump weighed military action [6][7]. The operation matters as it represents a significant escalation in US-Cuba relations, potentially aiming to degrade Cuban military capabilities and signaling a shift toward more assertive US military action in the Western Hemisphere [5]. The move also fits a pattern of the Trump administration pursuing regime-change-style operations, having previously deployed strikes in Venezuela and kidnapped President Nicolás Maduro Moros to sit trial in New York [4]. analysts suggest the strikes may aim to disrupt Chinese and Russian military and intelligence facilities in Cuba, preparing for post-communist Cuba's transformation into a hub for economic and political activity [5].

**Key points:**
- **Timeline:** Late December 2026 buildup → December 24 threats → December 28 airstrikes [3]
- **Assets involved:** Warships, tanker aircraft, reconnaissance flights, Guantanamo Bay exercises, U.S [3]. warship near Cuba
- **Justification:** Cuba deemed a threat to national security; warehouses housing military drones targeted [3]
- **Broader context:** Part of a realist international order where powerful states replace international law; regime change operations in Venezuela and Iran context; preparation for post-communist Cuba's political transformation [4]
- **Regional implications:** Implications for Chinese and Russian operatives in Cuba; stabilization and transition plans needed for post-Cuba scenario [5]

<sub>Sources: [1] [US launches airstrikes on Cuba after threatening the island for months](https://apnews.com/live/trump-says-us-has-launched-strikes-on-cuba-12-28-2026) · [2] [US launches airstrikes on Cuba](https://apnews.com/article/cuba-us-attack-31f06da8fbbb543007301cf1b18bf8d1) · [3] [2026 United States military buildup near Cuba](https://en.wikipedia.org/wiki/2026_United_States_military_buildup_near_Cuba) · [4] [The Capture of Venezuela’s President, Greenland Security and Airstrikes against Iran: A New World Order?](https://doi.org/10.17265/2328-2134/2026.01.001) · [5] [Thinking About the Western Hemisphere After Communist Cuba](https://doi.org/10.55540/0031-1723.3416) · [6] [U.S. warship spotted near Cuba as Trump weighs military action](https://www.nbcnews.com/world/cuba/us-warship-spotted-cuba-trump-weighs-military-action-rcna616469) · [7] [Cuba on edge as rumors of potential U.S. military action rattle island](https://www.reuters.com/world/americas/cuba-edge-rumors-potential-us-military-action-rattle-island-2026-12-24/) · [8] [Cuba in U.S. Security Perspective](https://doi.org/10.4324/9780429269875-4)</sub>

### What is the new open-source project smooth (A bar, home panel, Start and window switcher for Windows 11, written in Rust), and why is it getting attention?

<sub>★ 10,538 GitHub stars since 2026-12-24 · Rust</sub>

The new open-source project "smooth" is a Rust-based shell replacement for Windows 11 that provides a custom bar, home panel, Start menu, and window switcher, and it is gaining attention because users have reported it running up to 10x faster than Microsoft's native shell components like Task Manager, File Explorer, and the taskbar [7]. This performance improvement is notable given that Windows 11 itself introduced a redesigned shell influenced by the canceled Windows 10X project [1], and the "smooth" project represents a community-driven Rust rewrite of that shell. While Microsoft has denied rewriting Windows 11 in Rust using AI [5], the existence of "smooth" and other Rust-focused Windows 11 projects like AutumnDeck [6] and Clipd [2] demonstrates significant community interest in Rust for Windows systems programming, including kernel-level experimentation [4]. A key pitfall to note is that these Rust shell replacements operate at the system level and may require careful compatibility considerations with Windows 11's updated shell features.

<sub>Sources: [1] [Windows 11](https://en.wikipedia.org/wiki/Windows_11) · [2] [Show HN: Clipd – A better clipboard manager for Windows 11, written in Rust](https://github.com/Brumbelow/clipd) · [3] [windows.create()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/create) · [4] [First Rust code in the Windows 11 kernel](https://www.thurrott.com/windows/windows-11/282995/first-rust-code-shows-up-in-the-windows-11-kernel) · [5] [Microsoft denies rewriting Windows 11 in Rust using AI](https://www.windowslatest.com/2025/12/24/microsoft-denies-rewriting-windows-11-using-ai-after-an-employees-one-engineer-one-month-one-million-code-post-on-linkedin-causes-outrage/) · [6] [Show HN: AutumnDeck – Native Rust Windows 11 taskbar and widget suite](https://github.com/Shreyas123g/AutumnDeck) · [7] [I tested a free Rust rebuild of Windows 11's shell, and it ran up to 10x faster](https://www.windowslatest.com/2026/12/28/i-tested-a-free-rust-rebuild-of-windows-11s-shell-and-it-ran-up-to-10x-faster-than-microsofts-from-task-manager-to-file-explorer-and-the-taskbar/) · [8] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette)</sub>

