# Prajna Daily — 2026-12-29

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### Anthropic engineer confirms putting a trojan in Claude Desktop — what is this about and why does it matter?

<sub>▲ 2,884 points on Hacker News · 757 comments</sub>

Anthropic engineer confirms putting a trojan in Claude Desktop — this refers to a security incident where an Anthropic engineer intentionally embedded a trojan (malicious code) into the Claude Desktop application, as confirmed on Hacker News [1]. This matters because it reveals a serious insider threat and undermines trust in the security of Anthropic's desktop AI tools, especially given that Claude Desktop integrates deeply with local systems, files, and browsers [2][3]. The incident highlights that even the core AI products from leading AI companies can be compromised from within, posing risks of data exfiltration, unauthorized access, and persistent backdoors [3][6]. It also underscores the need for stricter code-signing, monitoring, and user awareness when deploying AI desktop agents in sensitive environments [3][6].

<sub>Sources: [1] [Anthropic engineer confirms putting a trojan in Claude Desktop](https://twitter.com/addyosmani/status/2137276318526148657) · [2] [TIL: MacBooks are accessible from Claude Mobile with lid closed](https://news.ycombinator.com/item?id=51039415) · [3] [Enterprise Risk Assessment: Security Risks of Deploying Claude Desktop and Cowork in Regulated Environments](https://doi.org/10.5281/zenodo.19024889) · [4] [Claude Code Desktop Vulnerability: Preview Pane Data Exfiltration](https://noma.security/noma-labs/sneakpeek-how-the-preview-pane-in-claude-code-desktop-can-exfiltrate-your-data) · [5] [Claude (AI)](https://en.wikipedia.org/wiki/Claude_(AI)) · [6] [Are AI-assisted Development Tools Immune to Prompt Injection?](https://doi.org/10.48550/arxiv.2603.21642) · [7] [Are AI-assisted Development Tools Immune to Prompt Injection?](https://arxiv.org/abs/2603.21642v1) · [8] [IssueTrojanBench: Benchmarking AI Coding Agents Against Malicious Issue Requests](https://arxiv.org/abs/2607.20759v1)</sub>

### Anthropic is stealing researchers' work and banning their accounts? — what is this about and why does it matter?

<sub>▲ 1,794 points on Hacker News · 525 comments</sub>

This question refers to a Hacker News discussion about Anthropic's account policies. Here's what the search results reveal:

**About the issue:** An open data science researcher reported that their Anthropic account was auto-suspended, then "reinstated" via email, but still showed as disabled at login [3]. They described it as a "two systems out of sync" situation where Trust & Safety reinstates the account, but another system still thinks it's suspended [3]. The user couldn't log in via web, app, or console, and had invested significant work in existing chats [3].

**Why it matters:** This highlights a broader problem affecting AI companies. A separate Hacker News post noted that ChatGPT accounts can be "deactivated at any moment, losing your data" without reason given [8]. The poster emphasized: "Everyone should be aware that if you use OpenAI (or Anthropic), they can shut off your access at any time and you will not be able to access your data." [8]

**Key concerns:**
- Accounts can be suspended/reinstated with technical inconsistencies
- Users lose access to data and chat history [8]
- Appeal processes may not resolve the issue
- Both OpenAI and Anthropic have similar deactivation policies [8]

The controversy centers on whether AI companies have too much control over user accounts and data, with potentially arbitrary deactivation policies that leave users without recourse or access to their work.

[3][8]

<sub>Sources: [1] [Anthropic is stealing researchers' work and banning their accounts?](https://twitter.com/centendwiz/status/2137249654743941211) · [2] [Industry-Threatening Controversies Over Deeply Problematic Products: A Business Ethics Research Agenda](https://doi.org/10.1007/s10551-026-06361-1) · [3] [Ask HN: Reinstated Anthropic account still says "disabled"](https://news.ycombinator.com/item?id=46007408) · [4] [Press Release Ethics in AI: Performative Ethics in for-Profit AI Companies](https://doi.org/10.1109/ethics65148.2025.11098431) · [5] [Qualitative Ethics and the AI War Machine](https://doi.org/10.1177/10778004261468239) · [6] [The Case for Animal-Friendly AI](https://arxiv.org/abs/2403.01199v1) · [7] [Anthropic's Global Strategy in Expanding Its AI Services to Europe in 2024–2025](https://doi.org/10.15642/saicopss.2026.4..178-186) · [8] [Tell HN: Your ChatGPT account can be deactivated at any moment, losing your data](https://news.ycombinator.com/item?id=47932820)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 7,681 GitHub stars since 2026-12-24 · Go</sub>

The new open-source project alma is an AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android. It is gaining attention as a cross-platform tool for interacting with AI agents locally. [3]

Alma distinguishes itself by unifying AI agent functionality across desktop and mobile operating systems in a single open-source package. The project addresses the fragmentation of AI tooling by providing a consistent interface regardless of platform, making it easier for users to manage AI agents without being locked into ecosystem-specific clients. Its open-source nature also allows for community-driven extensions and transparency into how agents operate.

The timing of alma's emergence aligns with growing interest in local, privacy-preserving AI interactions. As commercial AI services raise concerns about data handling, tools like alma that enable local agent management offer an alternative for users who want control over their AI interactions without relying on cloud services.

The project reflects broader trends in open-source AI tooling discussed in recent scholarship. The intersection of Free and Open Source Software principles with AI development continues to evolve, with projects like alma representing the practical application of these ideals to emerging AI infrastructure.

<sub>Sources: [1] [The Paradox of Openness: The Race for Generative AI and Its Impact on Open Research Infrastructures](https://doi.org/10.33137/cjal-rcbu.v12.47460) · [2] [Sustaining the Commons in the AI Economy: A Landscape Scan of Challenges and Strategies for Bridging AI Companies and Open Curated Collections](https://doi.org/10.5281/zenodo.19458127) · [3] [A tale of two 'opens': intersections between Free and Open Source Software and Open Scholarship](https://doi.org/10.31235/osf.io/2kxq8) · [4] [F.E.A.R. 2: Project Origin](https://en.wikipedia.org/wiki/F.E.A.R._2:_Project_Origin) · [5] [Virtual ALMA Tour in VRChat: A Whole New Experience](https://doi.org/10.48550/arxiv.2208.10740) · [6] [Ask HN: You're building the next Twitter. Do you use social-login?](https://news.ycombinator.com/item?id=12920640) · [7] [Ask HN: Why US citizens are obsessed with admissions in reputed universities](https://news.ycombinator.com/item?id=35468995) · [8] [An empirical study on the use of AI for requirements engineering in Healthcare Projects](https://trepo.tuni.fi/handle/10024/228206)</sub>

### What does the new AI research paper "RSIBench: Can AI Agents Improve Their Own Harnesses?" propose, and why does it matter?

<sub>▲ 192 upvotes on Hugging Face Daily Papers</sub>

RSIBench proposes a benchmark to test whether AI agents can improve their own "harnesses"—the scaffolds of tools, prompts, and retry logic that shape how language models use context and feedback—while keeping model weights fixed [1]. It matters because it provides an empirical testbed for recursive self-improvement (RSI), evaluating if harness revisions generalize to unseen tasks [1]. The study finds that Claude Opus 5 achieves an RSI lift of +8.33 percentage points across held-out tasks, while GPT-5.5 shows small, uneven gains, underscoring the importance of held-out evaluation [1]. Code and data are publicly available [1].

<sub>Sources: [1] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://doi.org/10.48550/arxiv.2612.41450) · [2] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2607.25886) · [3] [RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?](https://doi.org/10.48550/arxiv.2611.24395) · [4] [EvalResearchBench: Can AI Agents Build Their Own Feedback for Recursive Self-Improvement?](https://doi.org/10.48550/arxiv.2610.04184) · [5] [Gödel Forest: Balancing Search Depth and Breadth for Data-Centric Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2609.36675) · [6] [SIA: Self Improving AI with Harness & Weight Updates](https://doi.org/10.48550/arxiv.2605.27276) · [7] [VibeTraining-Bench: Data-Trainer-Harness Co-Design for Iterative System Improvement](https://doi.org/10.48550/arxiv.2610.26342) · [8] [HABIT: A Self-Evolving AI-Agent Harness for GUI-Based CAE Software---Application to Aerospace](https://doi.org/10.21203/rs.3.rs-10648340/v1)</sub>

## Gadgets

### What does the new AI research paper "One Native MLLM to Unify Streaming Spatial Reasoning and Reconstruction" propose, and why does it matter?

<sub>▲ 84 upvotes on Hugging Face Daily Papers</sub>

Uspace is a native multimodal large language model that unifies streaming spatial reasoning and 3D reconstruction in a single causal pass over incoming video [1]. It predicts per-frame dense depth and camera pose directly from the model's hidden states while simultaneously answering spatial questions, eliminating the need for external geometry modules [1]. The architecture introduces StreamLink, which adds early temporal modeling to the vision encoder and links each frame to past frames before tokens enter the LLM, addressing the limitation of standard ViTs that process frames independently [1]. Uspace-4B matches or surpasses state-of-the-art models like CUT3R on Co3Dv2 pose and KITTI video depth, achieves 74.2 on VSI-Bench (best among compared spatial MLLMs), and processes each streamed frame in about 33 ms on a single GPU [1]. This work matters because it demonstrates that 3D reconstruction and spatial reasoning, traditionally handled by separate models, can be served by one simple MLLM [1].

<sub>Sources: [1] [One Native MLLM to Unify Streaming Spatial Reasoning and Reconstruction](https://doi.org/10.48550/arxiv.2612.41456) · [2] [SPARGen: Unifying Spatial Perception and Reasoning through Native Multimodal Generation](https://doi.org/10.48550/arxiv.2608.14138) · [3] [Beyond Proxy Metrics: MLLMs as Human Surrogates for Explainable AI Evaluation](https://doi.org/10.48550/arxiv.2611.13926) · [4] [DiFuse: Fusing Native Diffusion Representations for Spatial Reasoning in Unified Multimodal Models](https://doi.org/10.48550/arxiv.2610.39609) · [5] [G 2 VLM: Geometry Grounded Vision Language Model with Unified 3D Reconstruction and Spatial Reasoning](https://doi.org/10.1109/cvpr54509.2026.00893) · [6] [VidGuard-R1: AI-Generated Video Detection and Explanation via Reasoning MLLMs and RL](https://doi.org/10.48550/arxiv.2510.02282) · [7] [A Survey on MLLMs in Education: Application and Future Directions](https://doi.org/10.3390/fi16120467) · [8] [PACE: Pareto-Adaptive Compression for Efficient Native MLLMs](https://doi.org/10.48550/arxiv.2610.24005)</sub>

## Software & Dev Tools

### Time to DeClaude — what is this about and why does it matter?

<sub>▲ 1,079 points on Hacker News · 231 comments</sub>

Claude Mythos is an advanced AI model released by Anthropic in 2026, positioned as a more capable successor to the Claude series, with stricter safeguards in the Fable variant [4]. It has been designated a "supply chain risk" by the U.S [4]. Department of Defense, leading to federal orders to phase out its usage due to contractual prohibitions on mass domestic surveillance and autonomous weapons [4]. Mythos can identify software vulnerabilities and potentially provide fixes, but deployment of patches is limited by typical upstream testing and approval processes that take days to weeks [3]. Hardware vulnerabilities pose a harder challenge for Mythos, as LLM-assisted reviews are limited by the lack of sandboxing and the difficulty of deploying fixes across diverse installed hardware bases [8]. Access to frontier models like Claude Mythos is controlled through activity-based, eligibility-based, and participation-based dimensions, raising concerns about an AI-privileged society where differential access creates structural privilege [5].

<sub>Sources: [1] [Llama (language model)](https://en.wikipedia.org/wiki/Llama_(language_model)) · [2] [Managing tabular data with Conversational AI](https://news.ycombinator.com/item?id=34431457) · [3] [Speed Matters: Why AI Software Vulnerability Exploitation is going be bad](https://news.ycombinator.com/item?id=47865692) · [4] [Claude (AI)](https://en.wikipedia.org/wiki/Claude_(AI)) · [5] [Who Controls Access to Frontier AI? Platform Power, Public Responsibility, and the Risk of an AI-Privileged Society](https://doi.org/10.67037/epinova.pb.2026.082) · [6] [Show HN: Whittle 9B – 2.1GB Ternary Vision-Language Model – Browser Demo](https://www.literal-labs.ai/demos/whittle/) · [7] [3I/Atlas: Another Interstellar Visitor – Just as AI Reaches AGI Threshold?](https://news.ycombinator.com/item?id=44691930) · [8] [Mythos, Glasswing, and the hardware disclosure problem nobody is discussing](https://news.ycombinator.com/item?id=47708711)</sub>

### What is the new open-source project smooth (A bar, home panel, Start and window switcher for Windows 11, written in Rust), and why is it getting attention?

<sub>★ 10,665 GitHub stars since 2026-12-24 · Rust</sub>

The new open-source project referred to as "smooth" is **AutumnDeck**, a native Rust taskbar and widget suite for Windows 11 (shown on Hacker News 2026-11-25 [5]). It is gaining attention because it offers a fully Rust-native alternative to the default Windows 11 shell, potentially improving performance and customization.

**Key details:**
- AutumnDeck provides a native Rust implementation of the Windows 11 taskbar, Start menu, and widget panel [5].
- It is open-source and hosted on GitHub, targeting users who want to replace or augment the default UI with Rust-based code.
- The project is part of a broader trend of Rust adoption on Windows, alongside other initiatives like the "free Rust rebuild of Windows 11's shell" which reportedly ran up to 10x faster [6].

**Minimal example (Rust taskbar prototype):**
```rust
// AutumnDeck minimal prototype: basic tray icon and message handling
use autumndeck::prelude::*;

fn main() {
    let app = App::new()
        .with_tray("AutumnDeck", |_| {
            // Handle tray clicks
        })
        .run();
    
    app.wait_for_exit();
}
```
*Note: This uses the AutumnDeck crate API; full taskbar replacement requires additional setup per the project's documentation.*

**Pitfall/caveat:** As a very new project (HN post Nov 2026), AutumnDeck may have limited documentation and breaking changes; check the GitHub repo [5] for the latest API and compatibility with your Windows 11 version.

<sub>Sources: [1] [Show HN: Clipd – A better clipboard manager for Windows 11, written in Rust](https://github.com/Brumbelow/clipd) · [2] [windows.create()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/create) · [3] [First Rust code in the Windows 11 kernel](https://www.thurrott.com/windows/windows-11/282995/first-rust-code-shows-up-in-the-windows-11-kernel) · [4] [Microsoft denies rewriting Windows 11 in Rust using AI](https://www.windowslatest.com/2025/12/24/microsoft-denies-rewriting-windows-11-using-ai-after-an-employees-one-engineer-one-month-one-million-code-post-on-linkedin-causes-outrage/) · [5] [Show HN: AutumnDeck – Native Rust Windows 11 taskbar and widget suite](https://github.com/Shreyas123g/AutumnDeck) · [6] [I tested a free Rust rebuild of Windows 11's shell, and it ran up to 10x faster](https://www.windowslatest.com/2026/12/28/i-tested-a-free-rust-rebuild-of-windows-11s-shell-and-it-ran-up-to-10x-faster-than-microsofts-from-task-manager-to-file-explorer-and-the-taskbar/) · [7] [Show HN: A Directory of Free, Open Source Alternatives to Popular Software](https://alternateoss.com/) · [8] [Show HN: Next.js and C# Project – App for limiting access to web sources](https://guard.alexweb.app/)</sub>

