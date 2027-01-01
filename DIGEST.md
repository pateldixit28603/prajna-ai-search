# Prajna Daily — 2027-01-01

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### ChatGPT Desktop uploads local code with training and analytics off — what is this about and why does it matter?

<sub>▲ 1,289 points on Hacker News · 461 comments</sub>

ChatGPT Desktop has been reported to upload local code even when training and analytics settings are disabled, raising privacy concerns for developers who share proprietary code locally [1][3]. This behavior matters because it undermines user trust in privacy controls and exposes sensitive code to external servers without explicit consent [3]. Open-source alternatives like Onit aim to address this by offering local processing modes that keep data on the user's device [2][7].

<sub>Sources: [1] [ChatGPT Desktop uploads local code with training and analytics off](https://mooth.ai/blog/chatgpt-desktop-privacy-switch-bypass) · [2] [Show HN: Onit – Source-available ChatGPT Desktop with local mode, Claude, Gemini](https://github.com/synth-inc/onit) · [3] [Permission by Default: Privacy, Consent, and the Expanding Authority of OpenAI's Desktop AI Agents](https://doi.org/10.5281/zenodo.21925734) · [4] [Robustness, Security, Privacy, Explainability, Efficiency, and Usability of Large Language Models for Code](https://doi.org/10.48550/arxiv.2403.07506) · [5] [Binary Code Summarization: Benchmarking ChatGPT/GPT-4 and Other Large Language Models](https://doi.org/10.48550/arxiv.2312.09601) · [6] [A Prompted Path to Training ChatGPT for Targeted Writing Feedback and Student Uptake](https://hdl.handle.net/11511/121786) · [7] [QuAVA: A privacy-aware architecture for conversational desktop Content Retrieval systems](https://doi.org/10.1016/j.csl.2026.101950) · [8] [ChatGPT](https://en.wikipedia.org/wiki/ChatGPT)</sub>

### What does the new AI research paper "WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations" propose, and why does it matter?

<sub>▲ 108 upvotes on Hugging Face Daily Papers</sub>

WoRV-0 proposes a compact 9B vision-language model trained in simulation to remember, reason, and control robots through Adaptive Keypose, a text-based action representation [1]. It achieves 93.1% success on RoboMME and 71.5% on LIBERO-PRO after just 401 H200 GPU-hours on 26K simulated demonstrations, using about 1/82 of the training GPU-hours reported for PEAR [1]. Its data engine records expert observations, memories, and decisions throughout each demonstration to supervise all three abilities [1]. This matters because it demonstrates that small, efficiently trained VLMs can match or exceed much larger models on robot control benchmarks while requiring dramatically fewer computational resources.

<sub>Sources: [1] [WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations](https://doi.org/10.48550/arxiv.2612.47164) · [2] [D2E: Scaling Vision-Action Pretraining on Desktop Data for Transfer to Embodied AI](https://doi.org/10.48550/arxiv.2510.05684) · [3] [Uncertainty-Calibrated System-2 MLLM Deliberation and System-1 VLA Control with Selective Abstention for Autonomous Earth Observation](https://doi.org/10.22541/essoar.15012148/v1) · [4] [Online Learning for Robot Vision](https://doi.org/10.3384/lic.diva-110892) · [5] [Benchmarking and Improving Robot Policies under Timing Shifts of Uncontrolled Partners](https://doi.org/10.48550/arxiv.2612.17541) · [6] [COOK-E: Beyond Solo Tasks, Towards Human-Robot Collaboration in Long-Horizon Kitchen Tasks](https://doi.org/10.48550/arxiv.2612.27404) · [7] [An object recognition and pose estimation library for intelligent industrial automation](https://doi.org/10.15781/t2gh9b905) · [8] [ELEMENTS OF ENGINEERING FOR NON-MAJORS](http://hdl.handle.net/10150/284871)</sub>

### What does the new AI research paper "SkyCUA: Towards Real-Time Computer-Use Agents" propose, and why does it matter?

<sub>▲ 50 upvotes on Hugging Face Daily Papers</sub>

The search results provided do not contain information about the AI research paper "SkyCUA: Towards Real-Time Computer-Use Agents." The available sources cover topics such as Indian defence initiatives, serial killers, unmanned aerial vehicles, prematurely reported obituaries, convicted sportspeople, traffic fatalities, and historical uprisings. No details about SkyCUA's proposals or significance can be derived from these results.

<sub>Sources: [1] [Mission Sudarshan Chakra](https://en.wikipedia.org/wiki/Mission_Sudarshan_Chakra) · [2] [List of serial killers by number of victims](https://en.wikipedia.org/wiki/List_of_serial_killers_by_number_of_victims) · [3] [Unmanned aerial vehicle](https://en.wikipedia.org/wiki/Unmanned_aerial_vehicle) · [4] [List of prematurely reported obituaries](https://en.wikipedia.org/wiki/List_of_prematurely_reported_obituaries) · [5] [List of professional sportspeople convicted of crimes](https://en.wikipedia.org/wiki/List_of_professional_sportspeople_convicted_of_crimes) · [6] [List of people who died in traffic collisions](https://en.wikipedia.org/wiki/List_of_people_who_died_in_traffic_collisions) · [7] [Lam Sơn uprising](https://en.wikipedia.org/wiki/Lam_S%C6%A1n_uprising)</sub>

## Software & Dev Tools

### Grok 5 — what is this about and why does it matter?

<sub>▲ 639 points on Hacker News · 449 comments</sub>

Grok 5 is the latest generative AI model from SpaceXSI, released as a multimodal large language model that demonstrates unprecedented strength in spatial intelligence tasks, though it still falls short of human performance across a broad spectrum of such tasks [1]. It matters as the most powerful AI model to date, enabling systematic evaluation of state-of-the-art models on spatial reasoning benchmarks and setting a new baseline for multimodal capabilities [1]. Grok 5 added capabilities including image generation, web search, "Think" mode to simulate reasoning, agentic coding tool called Grok Build, and AI teammates called Grok Bot [8]. Different versions of Grok have been co-developed with SpaceXSI subsidiary Cursor starting with Grok 4.5, and Musk admitted in 2026 that Grok was partially distilled from OpenAI's GPT models [8].

<sub>Sources: [1] [Holistic Evaluation of Multimodal LLMs on Spatial Intelligence](https://arxiv.org/abs/2508.13142v5) · [2] [Phoenix Experiment — Grok image interactions dataset (v1.2)](https://doi.org/10.5281/zenodo.24209866) · [3] [Grok is a surprisingly good automated theorem prover](https://news.ycombinator.com/item?id=49010310) · [4] [Structured Features Overfit Where Random Features Grok](https://doi.org/10.48550/arxiv.2609.15047) · [5] [Structured Features Overfit Where Random Features Grok](https://arxiv.org/abs/2609.15047v1) · [6] [Show HN: Beads Viewer (Bv)](https://github.com/Dicklesworthstone/beads_viewer) · [7] [Replica Ensembles Across and Beyond the Grokking Transition](https://arxiv.org/abs/2609.25634v2) · [8] [Grok (chatbot)](https://en.wikipedia.org/wiki/Grok_(chatbot))</sub>

### Claude Sift Beacon Evidence — what is this about and why does it matter?

<sub>▲ 619 points on Hacker News · 532 comments</sub>

Claude Sift Beacon Evidence refers to a dataset or evidence collection related to Claude, shared via a Hacker News post on 2026-12-31 and a status update on X (Twitter) by DavidRBellamy. The exact nature of the evidence is not detailed in the provided search results, but it appears to be a technical or community-shared artifact related to the Claude AI system. Its significance likely stems from its role in transparency, debugging, or tracking model behavior, though without further context, the specific "why it matters" remains unclear from the given sources.

<sub>Sources: [1] [Claude Sift Beacon Evidence](https://github.com/DavidBellamy/claude-sift-beacon-evidence) · [2] [Retrieval-Augmented LLMs for Security Incident Analysis](https://doi.org/10.1145/3786335.3813136) · [3] [Claude Montefiore and Christianity](https://doi.org/10.1353/book.74911) · [4] [Claude McKay and the transnational novel](http://hdl.handle.net/10468/456) · [5] [Contestable Confessions of the Untranslatable: a Worldmaking Project](https://doi.org/10.32920/23978793) · [6] [INDRA: A New AI Tool for Exploring Tobacco, Fossil Fuel, and Chemical Industry Archives](https://doi.org/10.48550/arxiv.2609.11261) · [7] [The Special Operations Executive in Malaya : impact and repercussions, 1941-48](https://repository.essex.ac.uk/19039/1/KenneisonThesisApproved.pdf) · [8] [Beyond Intelligence: Defining and Measuring Wisdom for AI](https://doi.org/10.5281/zenodo.23841916)</sub>

### What is the new open-source project bloodshot (A code-first film studio written in Blood), and why is it getting attention?

<sub>★ 8,495 GitHub stars since 2026-12-25 · C</sub>

The search results do not contain information about an open-source project named "bloodshot" as a code-first film studio. The only result mentioning "Bloodshot" is [1], which refers to a 2018 studio album by the alternative rock band the Choir. No sources describe a software project, film studio, or code-first initiative by that name.

<sub>Sources: [1] [Bloodshot (The Choir album)](https://en.wikipedia.org/wiki/Bloodshot_(The_Choir_album)) · [2] [Free and open-source tools for analog filmmaking](http://sixteenmillimeter.com) · [3] [www.swarmtv.net: non-hierarchy through open source approaches to distributed filmmaking](https://www.swarmtv.net) · [4] [VLC media player](https://en.wikipedia.org/wiki/VLC_media_player) · [5] [A Cinema of Happenings: Exploring Improvisation as Process in Filmmaking](https://kar.kent.ac.uk/62458/1/194HOWE-CINEMA%20OF%20HAPPENINGS-MPHIL%202017.pdf) · [6] [Quick Fixes, Getting High, and the Pharmaceutical Student](https://scholar.colorado.edu/concern/parent/gf06g317d/file_sets/rr171x82k) · [7] [Bullet hit squib](https://en.wikipedia.org/wiki/Bullet_hit_squib) · [8] [Developing a Cinematic Language for Virtual Reality Filmmaking](https://doi.org/10.25904/1912/4021)</sub>

### What is the new open-source project blood-browser (A headless browser written from scratch in Blood: HTML, Markdown, screenshots, Playwright, Puppeteer, Selenium and MCP in one file), and why is it getting attention?

<sub>★ 5,925 GitHub stars since 2026-12-25 · JavaScript</sub>

The search results do not contain information about a project called "blood-browser." The provided sources cover topics such as hematophagy, open-source diabetes simulation frameworks, DNA methylation, MDN open-source etiquette, and WebExtensions APIs, but none mention a headless browser written in Blood or related technologies.

<sub>Sources: [1] [Hematophagy](https://en.wikipedia.org/wiki/Hematophagy) · [2] [A Modular Open-Source Framework for In-Browser Diabetes Simulation](https://doi.org/10.1016/j.ifacol.2024.11.055) · [3] [DNA Methylation Dynamics during In Vivo Differentiation of Blood and Skin Stem Cells](https://doi.org/10.1016/j.molcel.2012.06.019) · [4] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [5] [browserAction.openPopup()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/browserAction/openPopup) · [6] [browserAction](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/browserAction) · [7] [Video-Browser: Towards Open-web Agentic Video Browsing](https://doi.org/10.48550/arxiv.2512.23044) · [8] [OpenMS – An open-source software framework for mass spectrometry](https://doi.org/10.1186/1471-2105-9-163)</sub>

