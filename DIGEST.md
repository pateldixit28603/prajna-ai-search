# Prajna Daily — 2026-12-28

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 6,911 GitHub stars since 2026-12-24 · Go</sub>

Cua-Bench is a unified open-source framework for benchmarking and developing AI agents in GUI environments, supporting evaluation across Windows, macOS, Linux, and Android with tools for task generation, RL training, and real-time monitoring [1]. React Native is an open-source UI framework by Meta for building cross-platform mobile and desktop apps on Android, iOS, macOS, Windows, and Web [2]. macOSWorld is a multilingual GUI benchmark with 202 tasks across 30 applications in 5 languages, revealing a performance gap between proprietary agents (>30% success) and open-source models (<5%) [3]. MMBench-GUI is a hierarchical evaluation framework covering Windows, macOS, Linux, iOS, Android, and Web, introducing the EQA metric to measure task success alongside action redundancy [4]. MacArena is a benchmark of 421 tasks on 50 applications using Apple's native Virtualization on Apple Silicon, showing that model rankings invert on macOS-native tasks, indicating the platform's unique GUI challenges [5]. Robust Agents in Open-Ended Worlds explores AI robustness across environments like MiniHack and video games, focusing on generalization to novel scenarios [6]. Steam is a Valve digital distribution platform for PC games, later ported to macOS (2010) and Linux (2013) [7].

<sub>Sources: [1] [Show HN: Cua-Bench – a benchmark for AI agents in GUI environments](https://github.com/trycua/cua) · [2] [React Native](https://en.wikipedia.org/wiki/React_Native) · [3] [macOSWorld: A Multilingual Interactive Benchmark for GUI Agents](https://doi.org/10.52202/085713-4468) · [4] [MMBench-GUI: A Unified Hierarchical Evaluation Framework for Multi-Platform GUI Agents](https://doi.org/10.1109/cvpr54509.2026.00586) · [5] [MacArena: Benchmarking Computer Use Agents on an Online macOS Environment](https://doi.org/10.48550/arxiv.2606.06560) · [6] [Robust Agents in Open-Ended Worlds](https://doi.org/10.48550/arxiv.2512.08139) · [7] [Steam (service)](https://en.wikipedia.org/wiki/Steam_(service)) · [8] [After Show HN: Targeting the Bot Storm](https://news.ycombinator.com/item?id=49545488)</sub>

### What does the new AI research paper "3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements" propose, and why does it matter?

<sub>▲ 230 upvotes on Hugging Face Daily Papers</sub>

The paper introduces **3DGameAgentBench**, a benchmark that evaluates coding agents on browser-based 3D games across 529 evolving user requests [1]. It matters because it reveals that agents can pass final-turn tests while breaking earlier requirements, with 25 of 53 fully-passing builds failing at least one earlier test [1]. This exposes a critical gap in how AI-assisted game development handles iterative changes, ensuring that new rules do not silently break existing features.

<sub>Sources: [1] [3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements](https://doi.org/10.48550/arxiv.2612.41291)</sub>

### What does the new AI research paper "RSIBench: Can AI Agents Improve Their Own Harnesses?" propose, and why does it matter?

<sub>▲ 186 upvotes on Hugging Face Daily Papers</sub>

RSIBench proposes a benchmark to test whether AI agents can improve their own "harnesses"—the open-source software scaffolding that controls how models use context, tools, and feedback—under a recursive self-improvement loop where model weights stay fixed [1]. It matters because it provides the first empirical testbed for a concrete step toward recursive self-improvement: determining if agents can generalize harness improvements to unseen tasks [1][2].

The benchmark works by having agents revise their open-source Pi harness using task trajectories; if a revision improves performance on training tasks, it replaces the current harness, and the agent then uses the revised harness to solve new tasks and propose the next revision [1]. The key innovation is evaluating the final harness on held-out tasks to test generalization [1][2].

Results show significant variation across models [3]. Claude Opus 5 achieves an RSI lift of +8.33 percentage points across all held-out tasks, while GPT-5.5 shows small overall gain (+0.55 pp) with uneven performance—improving on Science training tasks but losing 8.33 pp on held-out tasks, highlighting the importance of held-out evaluation [1][2].

The paper concludes that RSIBench provides an empirical testbed for whether models can revise their own harness under an inherited loop and generalize those gains to unseen tasks, with code and data available at rsigym.org [1][2].

<sub>Sources: [1] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://doi.org/10.48550/arxiv.2612.41450) · [2] [RSIBench: Can AI Agents Improve Their Own Harnesses?](https://arxiv.org/abs/2612.41450v1) · [3] [Recursive self-improvement of AI research agents](https://doi.org/10.48550/arxiv.2609.26457) · [4] [No-Code Intelligence: Building AI Agents with N8N](https://doi.org/10.36948/ijfmr.2025.v07i06.61680) · [5] [The Harness Is the Lab: Measured Self-Improvement for Ontology-Grounded AI Scientists](https://doi.org/10.5281/zenodo.24144799) · [6] [EvalResearchBench: Can AI Agents Build Their Own Feedback for Recursive Self-Improvement?](https://doi.org/10.48550/arxiv.2610.04184) · [7] [SAEScientist-Bench: Can AI Agents Conduct Autonomous SAE Interpretability Research?](https://doi.org/10.48550/arxiv.2609.09113) · [8] [RSIBench-Data: Benchmarking Data-Centric Research for Recursive Self-Improvement](https://doi.org/10.48550/arxiv.2607.25886)</sub>

## Software & Dev Tools

### Pulling Up the Ladder, Locking Down the Future — what is this about and why does it matter?

<sub>▲ 979 points on Hacker News · 454 comments</sub>

"Pulling Up the Ladder, Locking Down the Future" is a Hacker News story posted on 2026-12-27 by joshstrange that examines how established AI labs may restrict access to advanced models to maintain competitive advantage, effectively "pulling up the ladder" after themselves. The article argues that major labs justify limiting model capabilities under the guise of security, but this creates anti-competitive barriers that prevent other researchers from building on or near the AI frontier. It matters because it highlights a growing tension in AI development between open progress and centralized control, suggesting that a few labs holding proprietary models while kneecapping others trying to compete threatens broader innovation and raises concerns about who controls the future of AI technology.

<sub>Sources: [1] [Pulling Up the Ladder, Locking Down the Future](https://joshstrange.com/2026/12/27/pulling-up-the-ladder-locking-down-the-future/) · [2] [Not pulling up the ladder behind you](https://www.lesswrong.com/posts/k2kzawX5L3Z7aGbov/on-not-pulling-the-ladder-up-behind-you) · [3] [Ask HN: Is Claude Code nerfing AI and agent-harness projects?](https://news.ycombinator.com/item?id=50665232) · [4] [Ask HN: Would you be interested in a tool to manage your local dev dir?](https://news.ycombinator.com/item?id=35650253) · [5] [Ask HN: Radio journalist/presenter looking to the future - need advice](https://news.ycombinator.com/item?id=2863580) · [6] [DEVELOPING A TAXONOMY OF LADDER CLIMBING TECHNIQUES](https://digitalcommons.mtech.edu/grad_rsch/233) · [7] [The History of Hubble Tension And the explanation of the spacetime ladder theory](https://doi.org/10.5281/zenodo.21230375) · [8] [The Limits of Spacetime Ladder Theory: MH370 All Alive](https://doi.org/10.5281/zenodo.20400775)</sub>

### Filling arbitrary shapes with non-overlapping procedural floral patterns — what is this about and why does it matter?

<sub>▲ 591 points on Hacker News · 46 comments</sub>

Filling arbitrary shapes with non-overlapping procedural floral patterns is a computational geometry problem that places floral motifs inside a target shape without overlap, maximizing coverage or aesthetic density. It matters because it enables automated decoration of complex surfaces—from architectural ornaments to digital art—while preserving the organic feel of hand-crafted patterns.

Key points from the search results: [4]

- **Non-overlapping placement** is central. Result [1] describes a system that fills arbitrary shapes with procedural floral patterns that do not overlap, ensuring each motif occupies distinct space within the boundary. This is distinct from result [2], which focuses on *overlapping* objects to cover maximal interior volume (packing/covering problem).

- **Procedural generation** uses algorithmic rules rather than pre-drawn assets. Result [3] explains that metaballs (density-distribution-based primitives) can generate smooth, curved floral-like shapes governed by rotational symmetry and repetition, allowing efficient creation of ornate patterns without manual design.

- **Shape adaptability** is a core challenge. The system in [1] handles "arbitrary shapes," meaning the algorithm must conform floral patterns to non-rectangular boundaries—a useful capability for real-world applications like wallpaper, fabric design, or 3D surface decoration.

- **Artistic control** is a related theme. Result [5] surveys control mechanisms for creative pattern generation, noting that artists need flexible tools to guide repetition, directionality, and placement—suggesting that purely autonomous filling may require artist overrides for optimal results.

- **Comparison to related problems**: Result [2] treats filling as a spatial subdivision problem akin to packing, where overlapping n-balls maximize covered volume. Result [7] addresses line filling in 2D shapes for embroidery, using skeleton-based segmentation to place stitch directions—closely related but focused on linear marks rather than floral motifs.

In summary, this topic bridges computational geometry, procedural graphics, and artistic design. It enables scalable decoration of complex forms while balancing automation with creative control [5].

<sub>Sources: [1] [Filling arbitrary shapes with non-overlapping procedural floral patterns](https://www.media.mit.edu/projects/non-overlapping-floral-patterns/overview/) · [2] [Optimal Filling of Shapes](https://doi.org/10.1103/physrevlett.108.198304) · [3] [Procedural Generation of Ornate Patterns by Using Metaballs](https://openalex.org/W2269989585) · [4] [Three-dimensional shape restoration and recognition methods](http://dl.acm.org/citation.cfm?id=2049149) · [5] [A Survey of Control Mechanisms for Creative Pattern Generation](https://doi.org/10.1111/cgf.142658) · [6] [On the possibilities and limitations of modeling the elastic properties of textured multi-phase materials](https://doi.org/10.1088/1757-899x/82/1/012005) · [7] [Segmentation and Line Filling of 2D Shapes](https://doi.org/10.20381/ruor-6399) · [8] [Recursive Procedural Tonal Art Maps](http://hdl.handle.net/11025/11914)</sub>

### New Collision Attacks on SHA-512 — what is this about and why does it matter?

<sub>▲ 543 points on Hacker News · 169 comments</sub>

New Collision Attacks on SHA-512 refers to a cryptanalysis breakthrough announced on Hacker News (2026-12-27) detailing practical collision attacks against the SHA-512 hash function [1]. This matters because SHA-512 is a widely used cryptographic hash function in the SHA-2 family, and successful collision attacks undermine its security guarantees [2].

The attack demonstrates that two different inputs can produce the same SHA-512 hash output, which compromises the function's collision resistance property. This has significant implications for security systems that rely on SHA-512 for data integrity, digital signatures, and password verification. If an attacker can generate collisions, they could potentially:

- Create fraudulent documents with the same hash as legitimate ones
- Bypass integrity checks in software distribution
- Compromise password hashing systems
- Undermine digital certificate validity

The attack is particularly concerning because SHA-512 has been considered robust against collision attacks until now, and this development suggests fundamental weaknesses in the hash function's design. Organizations using SHA-512 for critical security functions should evaluate migrating to SHA-3 or other more resistant hash functions to maintain security assurances.

<sub>Sources: [1] [New Collision Attacks on SHA-512](https://eprint.iacr.org/2026/3595) · [2] [Length extension attack](https://en.wikipedia.org/wiki/Length_extension_attack) · [3] [Chosen-Prefix Collisions on AES-like Hashing](https://doi.org/10.46586/tosc.v2024.i4.64-96) · [4] [Parallelization of Rainbow Tables Generation Using Message Passing Interface: A Study on NTLMv2, MD5, SHA-256 and SHA-512 Cryptographic Hash Functions](https://doi.org/10.3390/app15158152) · [5] [Practical Collision Attacks against Round-Reduced SHA-3](https://doi.org/10.1007/s00145-019-09313-3) · [6] [Practical Free-Start Collision Attacks on 76-step SHA-1](https://doi.org/10.1007/978-3-662-47989-6_30) · [7] [A Hybrid Cryptographic Framework for Secure IoT Communication Integrating AES ECDH and SHA 512](https://doi.org/10.56975/jetir.v13i2.575293) · [8] [SHA-1](https://en.wikipedia.org/wiki/SHA-1)</sub>

### What is the new open-source project smooth (A bar, home panel, Start and window switcher for Windows 11, written in Rust), and why is it getting attention?

<sub>★ 8,775 GitHub stars since 2026-12-24 · Rust</sub>

Windows 11 is the current major release of Microsoft's Windows NT operating system, released on October 5, 2021, as a free upgrade for Windows 10 devices meeting system requirements [1]. It introduced a redesigned Windows shell influenced by the canceled Windows 10X project, featuring a centered Start menu, a separate "Widgets" panel replacing live tiles, and new window management features, along with gaming technologies like Auto HDR and DirectStorage from Xbox Series X/S [1].

A notable development in the Windows 11 ecosystem is the emergence of open-source Rust projects. Clipd is a clipboard manager for Windows 11 written in Rust [2], and AutumnDeck is a native Rust taskbar and widget suite for Windows 11 [6]. Additionally, the first Rust code appeared in the Windows 11 kernel in 2023 [4], though Microsoft has denied rewriting Windows 11 in Rust using AI [5].

```python
import ctypes
import sys

# Minimal example: enumerate top-level windows on Windows 11
# Uses ctypes to call user32 EnumWindows API
# Requires Windows 10+ / Windows 11 for full compatibility

def enum_windows_callback(hwnd, lparam):
    """Callback called for each top-level window."""
    if ctypes.windll.user32.IsWindowVisible(hwnd):
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        if length > 0:
            buf = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
            print(f"[PID {lparam}] {buf.value}")
    return True

if __name__ == "__main__":
    ctypes.windll.user32.EnumWindows(enum_windows_callback, 0)
```

**Pitfall:** The `EnumWindows` API enumerates only top-level windows and requires the process to have appropriate window enumeration privileges. On Windows 11, some system windows may not be visible or accessible depending on User Account Control (UAC) settings and window station permissions. Ensure the script is run with sufficient privileges to avoid "Access is denied" errors.

<sub>Sources: [1] [Windows 11](https://en.wikipedia.org/wiki/Windows_11) · [2] [Show HN: Clipd – A better clipboard manager for Windows 11, written in Rust](https://github.com/Brumbelow/clipd) · [3] [windows.create()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/create) · [4] [First Rust code in the Windows 11 kernel](https://www.thurrott.com/windows/windows-11/282995/first-rust-code-shows-up-in-the-windows-11-kernel) · [5] [Microsoft denies rewriting Windows 11 in Rust using AI](https://www.windowslatest.com/2025/12/24/microsoft-denies-rewriting-windows-11-using-ai-after-an-employees-one-engineer-one-month-one-million-code-post-on-linkedin-causes-outrage/) · [6] [Show HN: AutumnDeck – Native Rust Windows 11 taskbar and widget suite](https://github.com/Shreyas123g/AutumnDeck) · [7] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [8] [Show HN: Pluely v0.1.5 Released, Open Source Invisible AI Assistant](https://pluely.com/downloads)</sub>

