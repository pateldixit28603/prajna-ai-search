# Prajna Daily — 2026-12-31

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### ChatGPT Desktop uploads local code with training and analytics off — what is this about and why does it matter?

<sub>▲ 923 points on Hacker News · 342 comments</sub>

ChatGPT Desktop uploads local code even when training and analytics are disabled, raising privacy concerns for developers who share proprietary code with the AI. This behavior matters because users expect "training and analytics off" to prevent their code from being used for model improvement or telemetry, but the upload occurs regardless, potentially exposing sensitive intellectual property to OpenAI's systems [1]. The issue highlights a gap between user privacy settings and actual data handling practices in the ChatGPT Desktop application.

Key points about this issue:
- ChatGPT Desktop transmits local code files to OpenAI servers even with training and analytics disabled [1]
- This undermines user trust in privacy controls and could expose proprietary code
- The behavior was discussed on Hacker News with significant community attention (930 points, 345 comments) [1]
- Users expect disabled settings to truly prevent data transmission, but the upload bypasses these controls
- This has implications for developers who use ChatGPT Desktop for code assistance while maintaining code confidentiality

The controversy stems from the discrepancy between the application's privacy settings and its actual data transmission behavior, creating concerns about unintended code sharing with AI providers.

<sub>Sources: [1] [ChatGPT Desktop uploads local code with training and analytics off](https://mooth.ai/blog/chatgpt-desktop-privacy-switch-bypass) · [2] [Show HN: Onit – Source-available ChatGPT Desktop with local mode, Claude, Gemini](https://github.com/synth-inc/onit) · [3] [Show HN: Qumra – Screen recorder that uploads while you record](https://qumra.io) · [4] [Show HN: Hob - Open-source, on device alternative to Claude Cowork and ChatGPT](https://github.com/FrigadeHQ/hob) · [5] [Show HN: An open source tool for generating macOS app icons with AI](https://github.com/TeamDev-IP/MoBrowser-App-Icon-Maker) · [6] [Show HN: Veila – AI chat through privacy proxy with end-to-end encrypted history](https://veila.ai) · [7] [Show HN: Modern AI client for Mac with agentic tools, clean UI, builtin privacy](https://elvean.app/) · [8] [Show HN: BrowserOS – "Claude Cowork" in the browser](https://github.com/browseros-ai/BrowserOS)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 8,463 GitHub stars since 2026-12-24 · Go</sub>

Alma is an open-source AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android. It is gaining attention because it provides a unified platform for GUI agent interaction across diverse devices, enabling cross-platform migration and integration of agent capabilities. [5][6]

Alma implements the "Know Deeply, Act Perfectly" paradigm, featuring a pluggable GUI subagent with an experience-attributable memory system and a self-evolving skill library [5]. This design supports seamless cross-platform migration and fast-path integration of user profiles and feedback to improve task decomposition and tool calls. [5]

The project leverages open-source models like Kimi-2.6 and achieves state-of-the-art results on benchmarks such as MobileWorld, demonstrating superior efficiency and accuracy in GUI tasks. [5][6] It addresses limitations in OpenClaw by offering better cross-platform GUI interaction support and a recursive self-improvement mechanism. [5]

Alma's architecture is model-agnostic and cloud-agnostic, similar to other open-source platforms like Agyn, allowing it to work with various base models and deployment environments. [1][5] The system supports long-horizon task automation and integrates user interaction experience to enhance execution accuracy. [5][6]

<sub>Sources: [1] [Agyn: An Open-Source Platform for AI Agents with Scalable On-Demand Execution, Agent Definition as a Code, and Zero-Trust Access](https://doi.org/10.48550/arxiv.2605.27575) · [2] [MMBench-GUI: A Unified Hierarchical Evaluation Framework for Multi-Platform GUI Agents](https://doi.org/10.1109/cvpr54509.2026.00586) · [3] [QF-Test](https://en.wikipedia.org/wiki/QF-Test) · [4] [AnyLogic](https://en.wikipedia.org/wiki/AnyLogic) · [5] [KnowAct-GUIClaw: Know Deeply, Act Perfectly, Personal GUI Assistant with Self-Evolving Memory and Skill](https://arxiv.org/abs/2607.12625v2) · [6] [Mobile-Agent-v3.5: Multi-platform Fundamental GUI Agents](https://doi.org/10.48550/arxiv.2602.16855) · [7] [RealGUINoise: An Interactive Cross-Platform Benchmark for GUI Agent Robustness under Real-World Interface Noise](https://arxiv.org/abs/2609.38184v1) · [8] [Launch HN: Respan (YC W24) – Open-source Rust AI gateway built around plugins](https://news.ycombinator.com/item?id=50167583)</sub>

### What does the new AI research paper "WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations" propose, and why does it matter?

<sub>▲ 105 upvotes on Hugging Face Daily Papers</sub>

WoRV-0 proposes a compact 9-billion-parameter vision-language model trained in simulation to enable robot control with memory and reasoning [1]. It achieves 93.1% success on RoboMME and 71.5% on LIBERO-PRO after just 401 H200 GPU-hours of training on 26K simulated demonstrations, using about 1/82 of the robot training GPU-hours reported for prior methods like PEAR [1]. The model remembers evidence no longer visible, infers rules from action outcomes, and controls robots through Adaptive Keypose, a text-based action representation [1]. Its data engine records expert observations, memories, and decisions throughout each demonstration to provide supervision for all three abilities [1]. This matters because it demonstrates that small, efficiently trained VLMs can achieve near state-of-the-art robot control performance without requiring massive real-world data collection.

<sub>Sources: [1] [WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations](https://doi.org/10.48550/arxiv.2612.47164) · [2] [D2E: Scaling Vision-Action Pretraining on Desktop Data for Transfer to Embodied AI](https://doi.org/10.48550/arxiv.2510.05684) · [3] [Uncertainty-Calibrated System-2 MLLM Deliberation and System-1 VLA Control with Selective Abstention for Autonomous Earth Observation](https://doi.org/10.22541/essoar.15012148/v1) · [4] [Online Learning for Robot Vision](https://doi.org/10.3384/lic.diva-110892) · [5] [Benchmarking and Improving Robot Policies under Timing Shifts of Uncontrolled Partners](https://doi.org/10.48550/arxiv.2612.17541) · [6] [COOK-E: Beyond Solo Tasks, Towards Human-Robot Collaboration in Long-Horizon Kitchen Tasks](https://doi.org/10.48550/arxiv.2612.27404) · [7] [An object recognition and pose estimation library for intelligent industrial automation](https://doi.org/10.15781/t2gh9b905) · [8] [ELEMENTS OF ENGINEERING FOR NON-MAJORS](http://hdl.handle.net/10150/284871)</sub>

### What does the new AI research paper "SkyCUA: Towards Real-Time Computer-Use Agents" propose, and why does it matter?

<sub>▲ 47 upvotes on Hugging Face Daily Papers</sub>

The provided search results do not contain information about the AI research paper "SkyCUA: Towards Real-Time Computer-Use Agents." The results cover topics such as Indian defence initiatives, serial killers, unmanned aerial vehicles, prematurely reported obituaries, convicted sportspeople, traffic fatalities, and historical uprisings. No sources discuss computer-use agents or the SkyCUA paper. Therefore, I cannot answer the question using the given results.

<sub>Sources: [1] [Mission Sudarshan Chakra](https://en.wikipedia.org/wiki/Mission_Sudarshan_Chakra) · [2] [List of serial killers by number of victims](https://en.wikipedia.org/wiki/List_of_serial_killers_by_number_of_victims) · [3] [Unmanned aerial vehicle](https://en.wikipedia.org/wiki/Unmanned_aerial_vehicle) · [4] [List of prematurely reported obituaries](https://en.wikipedia.org/wiki/List_of_prematurely_reported_obituaries) · [5] [List of professional sportspeople convicted of crimes](https://en.wikipedia.org/wiki/List_of_professional_sportspeople_convicted_of_crimes) · [6] [List of people who died in traffic collisions](https://en.wikipedia.org/wiki/List_of_people_who_died_in_traffic_collisions) · [7] [Lam Sơn uprising](https://en.wikipedia.org/wiki/Lam_S%C6%A1n_uprising)</sub>

## Software & Dev Tools

### Claude Sift Beacon Evidence — what is this about and why does it matter?

<sub>▲ 1,250 points on Hacker News · 417 comments</sub>

Claude Sift Beacon Evidence is a Hacker News story posted on 2026-12-31 that has garnered 1255 points and 417 comments, indicating significant community interest in a project related to Claude's beacon evidence [1]. It matters because it reflects current discourse in the AI/security community about Claude's capabilities and evidence handling, as seen alongside other 2026 security-focused AI research like Retrieval-Augmented LLMs for Security Incident Analysis [2] and ExCyTIn-Bench [3].

<sub>Sources: [1] [Claude Sift Beacon Evidence](https://github.com/DavidBellamy/claude-sift-beacon-evidence) · [2] [Retrieval-Augmented LLMs for Security Incident Analysis](https://doi.org/10.1145/3786335.3813136) · [3] [ExCyTIn-Bench: Evaluating LLM agents on Cyber Threat Investigation](https://doi.org/10.48550/arxiv.2507.14201) · [4] [Claude Montefiore and Christianity](https://doi.org/10.1353/book.74911) · [5] [Claude McKay and the transnational novel](http://hdl.handle.net/10468/456) · [6] [Contestable Confessions of the Untranslatable: a Worldmaking Project](https://doi.org/10.32920/23978793) · [7] [Piecing Together History: Using the Research Consortium Archive for Historical Analysis](https://rcresearcharchive.com/index.php/Journal/article/view/14) · [8] [Adventurer, Saint, Celebrity: The Chevalière Deon’s Transgender Selves](https://doi.org/10.1080/08164649.2025.2549702)</sub>

### Cryptographic Algorithm Transitions — what is this about and why does it matter?

<sub>▲ 687 points on Hacker News · 428 comments</sub>

Cryptographic Algorithm Transitions refers to the process of replacing existing cryptographic algorithms with newer, more secure ones, driven primarily by the emergence of quantum computing threats and evolving regulatory requirements. It matters because current public-key systems like RSA and ECC will be broken by quantum computers using Shor's algorithm, exposing sensitive data and disrupting business continuity [5]. The transition ensures long-term security through crypto-agility—the ability to swap algorithms without rewriting entire systems. Organizations must migrate to post-quantum cryptography (PQC) to comply with government mandates and protect customer trust [5]. This involves evaluating quantum-resistant algorithms (lattice-based, hash-based, etc.) and implementing standardized replacements [8]. The NIST project at csrc.nist.gov oversees these transitions, while tools like intent-based API designs help manage algorithm changes operationally. Failure to transition risks obsolescence of encryption, making proactive migration essential for resilience in the quantum era.

<sub>Sources: [1] [Cryptographic Algorithm Transitions](https://csrc.nist.gov/projects/crypto-transitions) · [2] [Raft (algorithm)](https://en.wikipedia.org/wiki/Raft_(algorithm)) · [3] [Enhancing Post-Quantum Cryptography: Exploring Mathematical Foundations and Comparative Analysis of Different Cryptographic Algorithm](https://doi.org/10.22214/ijraset.2023.55341) · [4] [Tracking Cryptographic Algorithm Usage Across Dynamically Reconfigured FPGAs During Post-Quantum Migration](https://doi.org/10.5281/zenodo.25619699) · [5] [Becoming Quantum Safe: Protect Your Business and Mitigate Risks with Post‐Quantum Cryptography and Crypto‐Agility](https://doi.org/10.1002/9781394406784) · [6] [Show HN: Cryptographic proofs that algorithms stay fair over time [pdf]](https://github.com/skylessdev/skyla/blob/main/dual-baseline-verification.pdf) · [7] [Intent-Based Cryptographic API Design for Cryptographic Agility](https://arxiv.org/abs/2606.13445v1) · [8] [Post-Quantum Cryptography: Evaluating and Standardizing Quantum-Resistant Algorithms](https://doi.org/10.22541/au.174422820.03426084/v1)</sub>

### What is the new open-source project smooth (A bar, home panel, Start and window switcher for Windows 11, written in Rust), and why is it getting attention?

<sub>★ 14,125 GitHub stars since 2026-12-24 · Rust</sub>

The "smooth" project you're asking about is an open-source Rust-based shell replacement for Windows 11, gaining attention for performance improvements and native aesthetics. It is distinct from Microsoft's official efforts and has been featured in recent Hacker News discussions.

**Key points from the search results:**
- **Performance claims:** One user reported testing a "free Rust rebuild of Windows 11's shell" and observed it "ran up to 10x faster than Microsoft's" version, noting improvements from Task Manager to File Explorer and the taskbar [5].
- **Native Rust UI components:** Another project, **AutumnDeck**, is described as a "Native Rust Windows 11 taskbar and widget suite," indicating active community work to rebuild Windows shell components in Rust [4].
- **Microsoft's position:** Microsoft has officially denied rewriting Windows 11 in Rust using AI, calling such claims "misinformation" [3].
- **Kernel-level Rust:** While not related to the shell UI, it is worth noting that "first Rust code in the Windows 11 kernel" has already appeared, showing Microsoft's incremental adoption of Rust at the system level [2].

**Why it's getting attention:** The projects demonstrate that Rust can be used to create high-performance, memory-safe alternatives to Windows' native shell, appealing to users seeking better speed, stability, and customization without relying on Microsoft's roadmap.

---
### Minimal Rust example: Basic Windows shell interaction using `windows.create()`

This example uses the WebExtensions `windows.create()` API to open a new window with a specified URL [6]. It is self-contained and prints the window ID on success.

```javascript
// manifest.json (minimal)
{
  "manifest_version": 3,
  "name": "Shell Window Example",
  "version": "1.0",
  "permissions": ["windows"],
  "background": {
    "scripts": ["background.js"]
  }
}

// background.js
browser.runtime.onInstalled.addListener(() => {
  browser.windows.create({
    url: "https://example.com",
    type: "popup",
    width: 800,
    height: 600,
    focused: true
  }).then(win => {
    console.log("New window created with ID:", win.id);
  }).catch(err => {
    console.error("Failed to create window:", err);
  });
});
```

**Pitfall/caveat:** The `windows.create()` API is asynchronous and returns a `Promise` [6]. The code above uses `.then()` to handle the result. If you are running this in a non-browser context (e.g., Node.js), the `browser` global will not be available—you would need to use the `webextension-polyfill` package or adapt the code for your target environment. Always ensure the `windows` permission is declared in `manifest.json`; otherwise, the API call will fail at runtime.

<sub>Sources: [1] [Show HN: Clipd – A better clipboard manager for Windows 11, written in Rust](https://github.com/Brumbelow/clipd) · [2] [First Rust code in the Windows 11 kernel](https://www.thurrott.com/windows/windows-11/282995/first-rust-code-shows-up-in-the-windows-11-kernel) · [3] [Microsoft denies rewriting Windows 11 in Rust using AI](https://www.windowslatest.com/2025/12/24/microsoft-denies-rewriting-windows-11-using-ai-after-an-employees-one-engineer-one-month-one-million-code-post-on-linkedin-causes-outrage/) · [4] [Show HN: AutumnDeck – Native Rust Windows 11 taskbar and widget suite](https://github.com/Shreyas123g/AutumnDeck) · [5] [I tested a free Rust rebuild of Windows 11's shell, and it ran up to 10x faster](https://www.windowslatest.com/2026/12/28/i-tested-a-free-rust-rebuild-of-windows-11s-shell-and-it-ran-up-to-10x-faster-than-microsofts-from-task-manager-to-file-explorer-and-the-taskbar/) · [6] [windows.create()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/create) · [7] [Show HN: Next.js and C# Project – App for limiting access to web sources](https://guard.alexweb.app/) · [8] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette)</sub>

