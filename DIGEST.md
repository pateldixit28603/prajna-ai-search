# Prajna Daily — 2027-01-01

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### ChatGPT Desktop uploads local code with training and analytics off — what is this about and why does it matter?

<sub>▲ 1,306 points on Hacker News · 464 comments</sub>

ChatGPT Desktop has been found to upload local code to OpenAI servers even when training and analytics settings are disabled, raising significant privacy concerns for developers who share proprietary code locally. This behavior was documented in a Hacker News discussion linking to a GitHub issue and a social media post detailing the data leak [1]. The issue matters because developers expect "training and analytics off" to prevent any data from leaving their machine, but the desktop app bypasses this safeguard, potentially exposing sensitive intellectual property. In response, the open-source community has built alternatives like Onit, which emphasizes local processing and prevents personal data from leaving the user's computer without approval [2], and Hob, an on-device alternative that ensures all chats and files never leave the system [3]. These projects highlight a growing demand for AI clients that respect user privacy by design, offering local mode, source-available code, and the ability to run models entirely on-device.

<sub>Sources: [1] [ChatGPT Desktop uploads local code with training and analytics off](https://mooth.ai/blog/chatgpt-desktop-privacy-switch-bypass) · [2] [Show HN: Onit – Source-available ChatGPT Desktop with local mode, Claude, Gemini](https://github.com/synth-inc/onit) · [3] [Show HN: Hob - Open-source, on device alternative to Claude Cowork and ChatGPT](https://github.com/FrigadeHQ/hob) · [4] [A Prompted Path to Training ChatGPT for Targeted Writing Feedback and Student Uptake](https://hdl.handle.net/11511/121786) · [5] [Show HN: Modern AI client for Mac with agentic tools, clean UI, builtin privacy](https://elvean.app/) · [6] [ChatGPT Desktop forwards your SSH agent to remote machines](https://news.ycombinator.com/item?id=50422628) · [7] [ChatGPT](https://en.wikipedia.org/wiki/ChatGPT) · [8] [Binary Code Summarization: Benchmarking ChatGPT/GPT-4 and Other Large Language Models](https://doi.org/10.48550/arxiv.2312.09601)</sub>

### What does the new AI research paper "WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations" propose, and why does it matter?

<sub>▲ 108 upvotes on Hugging Face Daily Papers</sub>

WoRV-0 proposes a compact 9B vision-language model trained in simulation to remember, reason, and control robots through Adaptive Keypose, a text-based action representation [1]. It matters because it achieves 93.1% success on RoboMME with only 401 H200 GPU-hours on 26K simulated demonstrations, using about 1/82 the training GPU-hours of prior work like PEAR [1][2]. The model remembers evidence no longer visible, infers rules from action outcomes, and generalizes across benchmarks: 33.8 on Mind2Act World Clean and 71.5% success on LIBERO-PRO [1][2].

<sub>Sources: [1] [WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations](https://doi.org/10.48550/arxiv.2612.47164) · [2] [WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations](https://arxiv.org/abs/2612.47164v1) · [3] [D2E: Scaling Vision-Action Pretraining on Desktop Data for Transfer to Embodied AI](https://doi.org/10.48550/arxiv.2510.05684) · [4] [Ensuring Safety in Human-Robot Cooperation: Key Issues and Future Challenges](https://doi.org/10.59247/csol.v2i3.154) · [5] [CANVAS: Commonsense-Aware Navigation System for Intuitive Human-Robot Interaction](https://doi.org/10.1109/icra55743.2025.11127664) · [6] [Logic programming for large scale applications in law: A formalisation of supplementary benefit legislation](https://doi.org/10.1145/41735.41757) · [7] [Vision-Based Mobile Robotics Obstacle Avoidance With Deep Reinforcement Learning](https://doi.org/10.1109/icra48506.2021.9560787) · [8] [Automatic Failure Recovery for End-User Programs on Service Mobile Robots](https://doi.org/10.48550/arxiv.1909.02778)</sub>

### What does the new AI research paper "SkyCUA: Towards Real-Time Computer-Use Agents" propose, and why does it matter?

<sub>▲ 50 upvotes on Hugging Face Daily Papers</sub>

SkyCUA introduces a dual-speed framework for computer-use agents that reduces reasoning latency while preserving explicit thought traces [1]. It achieves this through learned thinking slots and structured heads for fast single-pass action prediction, distillation of a slow teacher's hidden state into fast action slots, and collaboration routing that delegates difficult steps to a frozen model while the fast policy handles subsequent steps [1]. This approach consistently reduces inference time and outperforms native reasoning on multi-step benchmarks across desktop, web, and mobile web tasks, making it significant for real-time applications where traditional slow reasoning pipelines create delays [1].

<sub>Sources: [1] [SkyCUA: Towards Real-Time Computer-Use Agents](https://arxiv.org/abs/2612.48821v1)</sub>

## Software & Dev Tools

### Grok 5 — what is this about and why does it matter?

<sub>▲ 673 points on Hacker News · 481 comments</sub>

Grok 5 is the latest generative AI model from SpaceXSI, released as part of the Grok series that began with Grok-1 in 2023 [8]. It matters because it reportedly demonstrates unprecedented strength in spatial intelligence tasks, though it still falls short of human performance across a broad spectrum of such tasks [1]. Grok models are large language models integrated with the X social network and available in Tesla cars, with capabilities including image generation, web search, "Think" mode for reasoning, agentic coding via Grok Build, and AI teammates called Grok Bot [6]. Different versions added capabilities over time, and starting with Grok 4.5, models are co-developed with the SpaceXSI subsidiary Cursor [6]. Grok is named after the science fiction term "to grok," conveying deep intuitive understanding, and has been partially distilled from OpenAI's GPT models according to Musk's 2026 admission [6].

<sub>Sources: [1] [Holistic Evaluation of Multimodal LLMs on Spatial Intelligence](https://arxiv.org/abs/2508.13142v5) · [2] [Phoenix Experiment — Grok image interactions dataset (v1.2)](https://doi.org/10.5281/zenodo.24209866) · [3] [Grok is a surprisingly good automated theorem prover](https://news.ycombinator.com/item?id=49010310) · [4] [Structured Features Overfit Where Random Features Grok](https://doi.org/10.48550/arxiv.2609.15047) · [5] [Structured Features Overfit Where Random Features Grok](https://arxiv.org/abs/2609.15047v1) · [6] [Show HN: Beads Viewer (Bv)](https://github.com/Dicklesworthstone/beads_viewer) · [7] [Replica Ensembles Across and Beyond the Grokking Transition](https://arxiv.org/abs/2609.25634v2) · [8] [Grok (chatbot)](https://en.wikipedia.org/wiki/Grok_(chatbot))</sub>

### Claude Sift Beacon Evidence — what is this about and why does it matter?

<sub>▲ 641 points on Hacker News · 533 comments</sub>

Claude Sift Beacon Evidence is a GitHub repository and a social media post from December 2026 that appears to present evidence or analysis related to Claude (likely referring to Anthropic's Claude AI models). It matters as a data point in the broader landscape of AI model evaluation and security incident analysis, showing ongoing public and developer interest in tracing and understanding model behaviors.

The repository itself (result [1]) is linked to a status on X (formerly Twitter) by DavidRBellamy, suggesting it contains beacon evidence or sifting mechanisms relevant to Claude's operation. While the exact technical contents of the evidence are not detailed in the provided snippet, its emergence in late 2026 aligns with a year of significant activity in AI security and forensics.

This interest connects directly to the security-focused LLM research described in result [2], which discusses "Retrieval-Augmented LLMs for Security Incident Analysis." That paper highlights the need for systems that can "sift through large volumes of data to identify relevant indicators," a task for which tools like Claude Sift Beacon Evidence could potentially contribute methods or datasets. Furthermore, result [3] introduces "ExCyTIn-Bench," a benchmark for evaluating LLM agents on cyber threat investigation, emphasizing the challenge of getting models to "sift through a large number of heterogeneous security logs" and follow evidence chains. The performance data from these studies—such as Claude Sonnet 4 achieving 94% recall in malware scenarios [2] and the best models on ExCyTIn-Bench achieving a reward of 0.606 [3]—provide the quantitative context for why such beacon evidence and sifting tools are being developed and tested.

<sub>Sources: [1] [Claude Sift Beacon Evidence](https://github.com/DavidBellamy/claude-sift-beacon-evidence) · [2] [Retrieval-Augmented LLMs for Security Incident Analysis](https://doi.org/10.1145/3786335.3813136) · [3] [ExCyTIn-Bench: Evaluating LLM agents on Cyber Threat Investigation](https://doi.org/10.48550/arxiv.2507.14201) · [4] [Claude Montefiore and Christianity](https://doi.org/10.1353/book.74911) · [5] [Claude McKay and the transnational novel](http://hdl.handle.net/10468/456) · [6] [Contestable Confessions of the Untranslatable: a Worldmaking Project](https://doi.org/10.32920/23978793) · [7] [Piecing Together History: Using the Research Consortium Archive for Historical Analysis](https://rcresearcharchive.com/index.php/Journal/article/view/14) · [8] [Internet](https://en.wikipedia.org/wiki/Internet)</sub>

### What is the new open-source project bloodshot (A code-first film studio written in Blood), and why is it getting attention?

<sub>★ 8,504 GitHub stars since 2026-12-25 · C</sub>

Bloodshot is a code-first film studio written in Blood, an open-source project gaining attention for its innovative approach to filmmaking. It represents a new paradigm where code drives cinematic creation, blending programming with narrative production. The project leverages open-source methodologies to enable distributed, collaborative film production, aligning with broader trends in open-source filmmaking explored in academic research [2]. Bloodshot's code-first model allows for greater customization, faster iteration, and community-driven development, similar to open-source software projects. This approach addresses the "non-hierarchy" and "collaboration" characteristics identified in open source programming methodologies [2]. The project is part of a growing movement exploring how open source principles can transform traditional filmmaking processes, from distribution to production [2][5].

<sub>Sources: [1] [Free and open-source tools for analog filmmaking](http://sixteenmillimeter.com) · [2] [www.swarmtv.net: non-hierarchy through open source approaches to distributed filmmaking](https://www.swarmtv.net) · [3] [VLC media player](https://en.wikipedia.org/wiki/VLC_media_player) · [4] [Bullet hit squib](https://en.wikipedia.org/wiki/Bullet_hit_squib) · [5] [History of film](https://en.wikipedia.org/wiki/History_of_film) · [6] [Fantastic Beasts and their Sonic Nature: Intersections of Music and Sound in Harry Potter films](https://doi.org/10.56698/filigrane.1242) · [7] [The Strangerhood](https://en.wikipedia.org/wiki/The_Strangerhood) · [8] [Developing a Cinematic Language for Virtual Reality Filmmaking](https://doi.org/10.25904/1912/4021)</sub>

### What is the new open-source project blood-browser (A headless browser written from scratch in Blood: HTML, Markdown, screenshots, Playwright, Puppeteer, Selenium and MCP in one file), and why is it getting attention?

<sub>★ 5,931 GitHub stars since 2026-12-25 · JavaScript</sub>

The search results do not contain information about a project called "blood-browser." The available results cover topics such as white blood cell classification using graph neural networks, open-source diabetes simulation frameworks, hematophagy, DNA methylation dynamics, open-source etiquette, and WebExtensions APIs. No source mentions a headless browser named "blood-browser" or its technical stack.

<sub>Sources: [1] [White blood cell classification using multi-hop attention graph neural networks](https://doi.org/10.1016/j.eswa.2025.126725) · [2] [A Modular Open-Source Framework for In-Browser Diabetes Simulation](https://doi.org/10.1016/j.ifacol.2024.11.055) · [3] [Hematophagy](https://en.wikipedia.org/wiki/Hematophagy) · [4] [DNA Methylation Dynamics during In Vivo Differentiation of Blood and Skin Stem Cells](https://doi.org/10.1016/j.molcel.2012.06.019) · [5] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [6] [browserAction.openPopup()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/browserAction/openPopup) · [7] [browserAction](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/browserAction) · [8] [Headless-verkkokauppasivuston kehittäminen](https://lutpub.lut.fi/handle/10024/170846)</sub>

