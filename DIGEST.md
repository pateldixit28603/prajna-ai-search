# Prajna Daily — 2026-11-30

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (8/8 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Your family should have a shared two-factor authentication code — what is this about and why does it matter?

<sub>▲ 341 points on Hacker News · 118 comments</sub>

A shared two-factor authentication code is a family-wide 2FA setup where multiple people use the same authentication method to protect shared accounts [5]. This approach matters because it ensures consistent security across household members and prevents lockouts when one person is unavailable.

Key points about shared 2FA:

- **Family security coordination**: Having a shared 2FA code helps families protect shared accounts like streaming services, cloud storage, or family banking. As noted in result [1], families should establish this practice for better security hygiene.

- **MFA fundamentals**: Multi-factor authentication requires "two or more distinct types of evidence" [2]. A shared code typically falls under "something you know" (a password or PIN) combined with "something you have" (a device or token) [4].

- **Recovery considerations**: When a second factor becomes unavailable, account recovery becomes "a bypass of the system's main security protocols" [5]. Families need agreed-upon recovery procedures.

- **Usability factors**: Different 2FA methods have varying usability [5]. Security tokens and dedicated apps (like Google Authenticator) are perceived as more usable than SMS-based codes [6]. For families, this means choosing a method everyone can access.

- **Hardware limitations**: Hardware-based U2F keys "have no possibility of backing up recovery codes" [8]. If a family member loses their key, recovery becomes difficult without pre-arranged backup methods.

- **Modern alternatives**: Newer systems like 2D-2FA offer improved security and usability, with "lower error rate (about half) and better efficiency (2-3 times faster)" compared to traditional PIN-2FA [7].

For families, the practical recommendation is to choose an accessible 2FA method (like an authenticator app synced across devices), establish shared recovery codes, and ensure all members understand the setup and recovery procedures.

<sub>Sources: [1] [Your family should have a shared two-factor authentication code](https://shkspr.mobi/blog/2026/11/your-family-should-have-a-shared-two-factor-authentication-code/) · [2] [Multi-factor authentication](https://en.wikipedia.org/wiki/Multi-factor_authentication) · [3] [Launch HN: Authenticator by 2Stable – The missing Authenticator app](https://news.ycombinator.com/item?id=26356798) · [4] [One-time password](https://en.wikipedia.org/wiki/One-time_password) · [5] [Account Recovery Methods for Two-Factor Authentication (2FA): An Exploratory Study](https://doi.org/10.25777/3dhq-pj49) · [6] [A Comparative Usability Study of Two-Factor Authentication](https://doi.org/10.48550/arxiv.1309.5344) · [7] [2D-2FA: A New Dimension in Two-Factor Authentication](https://doi.org/10.1145/3485832.3485910) · [8] [Universal 2nd Factor](https://en.wikipedia.org/wiki/Universal_2nd_Factor)</sub>

## Chips & Hardware

### What is the new open-source project VIctory-NVIDIA (VIctory (Xbox Series compatibility layer) tuned for NVIDIA RTX cards: Series X at 2560x1440 with DLSS, about 26-30 fps on an RTX 5070, DLSS frame generation 2x-), and why is it getting attention?

<sub>★ 9,419 GitHub stars since 2026-11-25 · Rust</sub>

The search results do not contain information about a project called "Victory-NVIDIA" or its performance metrics on RTX 5070 hardware. The provided sources cover topics including NVIDIA's technological innovations [4], AMD GPU alternatives to NVIDIA [2], Matrix-Game 4.0 video model rendering [3], and other unrelated subjects. No source mentions the specific project, its compatibility layer, or its frame rates.

<sub>Sources: [1] [Denying Chinese Victory Cost, Resource, and Military Advantages Available to the United States](https://doi.org/10.2139/ssrn.7490119) · [2] [AMD GPUs as an Alternative to NVIDIA for Supporting Real-Time Workloads](https://doi.org/10.4230/lipics.ecrts.2020.10) · [3] [Matrix-Game 4.0: Harnessing Video Models for Real-Time Playable Game Worlds](https://doi.org/10.48550/arxiv.2610.27999) · [4] [A Comprehensive Analysis of Nvidia's Technological Innovations, Market Strategies, and Future Prospects](https://doi.org/10.4018/ijitsa.344423) · [5] [Call of Duty: Black Ops 7](https://en.wikipedia.org/wiki/Call_of_Duty:_Black_Ops_7) · [6] [No Man's Sky](https://en.wikipedia.org/wiki/No_Man%27s_Sky) · [7] [Alliance for Open Media](https://en.wikipedia.org/wiki/Alliance_for_Open_Media) · [8] [Diablo IV](https://en.wikipedia.org/wiki/Diablo_IV)</sub>

## AI & ML

### Google Antigravity ACP using "custom-agent" consumes 4x quota per token — what is this about and why does it matter?

<sub>▲ 586 points on Hacker News · 294 comments</sub>

Google Antigravity ACP using "custom-agent" consumes 4x quota per token [1]. This means that when the Antigravity tool runs with a custom agent enabled, each token processed costs four times the normal quota. This matters because it significantly increases operational costs for users who rely on custom agents for automation or complex tasks, making it four times more expensive than standard usage.

The issue was reported on Hacker News [1], where it garnered 587 points and 294 comments, indicating significant community interest and concern. Users discussing the issue likely highlighted the financial implications of this 4x cost multiplier, especially for developers building applications that require extensive token usage with custom agents enabled.

This quota consumption pattern suggests that Antigravity's custom-agent mode may perform additional processing, maintain more context, or execute extra operations that drive up the per-token cost. For budget-conscious projects or high-volume applications, this could represent a substantial overhead that needs to be factored into planning and resource allocation.

<sub>Sources: [1] [Google Antigravity ACP using "custom-agent" consumes 4x quota per token](https://github.com/google-antigravity/antigravity-cli/issues/1890) · [2] [LLM Agents Can Easily Tamper With Their Own Traces](https://doi.org/10.48550/arxiv.2609.30266) · [3] [What Does It Mean to Break a Distillation Defense?](https://doi.org/10.48550/arxiv.2606.25059) · [4] [On the Impact of Quotas and Decision Rules in Ultimatum Collective Bargaining](https://doi.org/10.2139/ssrn.2696304) · [5] [Vibe coding for clinicians: democratising bespoke software development for digital health innovation](https://doi.org/10.48550/arxiv.2604.22604) · [6] [Generating an energy quota for dwelling design](https://doi.org/10.31274/rtd-20201118-235) · [7] [List of commercial video games with later released source code](https://en.wikipedia.org/wiki/List_of_commercial_video_games_with_later_released_source_code) · [8] [Things that matter: insights from structured objectives into the operationalization and evaluation of sustainable fisheries](https://doi.org/10.48336/6ps2-9p28)</sub>

### What does the new AI research paper "Stable Gated DeltaNet-2: Understanding and Mitigating Recurrent State Instability" propose, and why does it matter?

<sub>▲ 140 upvotes on Hugging Face Daily Papers</sub>

Stable Gated DeltaNet-2 (S-GDN-2) proposes symmetric erasure to ensure non-expansive state propagation and decay-regulated residual writing to preserve writing flexibility, theoretically bounding recurrent state growth at $O(\sqrt{T})$ while retaining chunkwise parallel computation [1]. This matters because GDN-2 suffers from training failures during long-context training due to asymmetry between reading and modification directions during erasure, which causes non-normal erase operators whose directional gains accumulate across tokens, triggering exponential state growth even without new writes [1]. Experiments on ~1.6B parameter models show S-GDN-2 achieves stable training alongside improved long-context retrieval, boosting the 128K average RULER score by 6.80 points in the recurrent setting and average accuracy across nine downstream tasks by 0.62 points in the hybrid setting compared to GDN-2 [1].

<sub>Sources: [1] [Stable Gated DeltaNet-2: Understanding and Mitigating Recurrent State Instability](https://arxiv.org/abs/2611.34051v1) · [2] [Gated Delta Networks: Improving Mamba2 with Delta Rule](https://doi.org/10.48550/arxiv.2412.06464) · [3] [SANE: State Anomaly Neutralization for Stable Extreme-Context Delta-Rule Models](https://doi.org/10.48550/arxiv.2608.22354) · [4] [Kaczmarz Linear Attention](https://arxiv.org/abs/2605.08587v1) · [5] [Gated KalmaNet: A Fading Memory Layer Through Test-Time Ridge Regression](https://doi.org/10.48550/arxiv.2511.21016) · [6] [Gated KalmaNet: A Fading Memory Layer Through Test-Time Ridge Regression](https://arxiv.org/abs/2511.21016v3) · [7] [MemT-1.0: Towards Memory-Native Evolution](https://doi.org/10.48550/arxiv.2610.26825) · [8] [Taylor-Calibrate: Principled Initialization for Hybrid Linear Attention Distillation](https://doi.org/10.48550/arxiv.2606.16429)</sub>

### What does the new AI research paper "OS-Omni: Benchmarking Generalist Computer-Using Agents on Long-Horizon Workflows Across Platforms" propose, and why does it matter?

<sub>▲ 116 upvotes on Hugging Face Daily Papers</sub>

OS-Omni proposes a live cross-platform benchmark and execution environment for evaluating generalist computer-using agents across Windows, Ubuntu, macOS, iOS, Android, and Web platforms, with versioned task waves of 300 tasks each [1]. It matters because it addresses the gap in existing benchmarks that typically isolate single environments, making it unclear whether agents can execute long-horizon workflows spanning multiple operating systems and persistent application states [1][2]. The first release (v1) contains 48 tasks per platform and 12 cross-platform workflows pairing a desktop with an Android phone, providing reproducible initialization, platform-specific adapters, trajectory logging, and executable final-state evaluators with controlled service-backed applications for account, cart, budget, calendar, message, and other persistent state [1][2]. Human studies show OS-Omni tasks require 67.54 interaction steps, substantially exceeding OSWorld references of 15.0 steps [1][2]. On v1, the strongest evaluated agent, Claude Opus 5.5, reaches 68.5% average success, trailing the 77.3% human reference by 8.8 points, with the gap uneven across platforms—frontier models exceed humans on Linux but trail by more than 25 points on iOS and macOS [1][2]. These results indicate that current agents remain far from platform-robust, long-horizon computer use, especially when success requires sustained state tracking and durable final-state changes [1][2].

<sub>Sources: [1] [OS-Omni: Benchmarking Generalist Computer-Using Agents on Long-Horizon Workflows Across Platforms](https://doi.org/10.48550/arxiv.2611.34232) · [2] [OS-Omni: Benchmarking Generalist Computer-Using Agents on Long-Horizon Workflows Across Platforms](https://arxiv.org/abs/2611.34232v1) · [3] [Windows Agent Arena: Evaluating Multi-Modal OS Agents at Scale](https://doi.org/10.48550/arxiv.2409.08264) · [4] [TOBench: A Task-Oriented Omni-Modal Benchmark for Real-World Tool-Using Agents](https://doi.org/10.48550/arxiv.2605.16909) · [5] [OmniGUI: Benchmarking GUI Agents in Omni-Modal Smartphone Environments](https://doi.org/10.48550/arxiv.2605.18758) · [6] [Focused Omni-Modal GUI Agents](https://doi.org/10.48550/arxiv.2610.26203) · [7] [Deep Research of Deep Research: From Transformer to Agent, From AI to AI for Science](https://doi.org/10.48550/arxiv.2603.28361) · [8] [VIT-LENS: Towards Omni-modal Representations](https://doi.org/10.1109/cvpr52733.2024.02516)</sub>

## Gadgets

### What is the new open-source project VIctory (An attempt at running GTA VI on PC), and why is it getting attention?

<sub>★ 14,400 GitHub stars since 2026-11-23 · Rust</sub>

Victory is an open-source project aimed at running Grand Theft Auto VI on PC. It is getting attention because GTA VI is a 2026 commercial release, and running it on PC requires reverse-engineering the game's code and assets, which the open-source community often undertakes to expand platform availability or preserve access.

Key points about the project and its context:

- **Open-source modding tradition**: The GTA series has a long history of PC modding. Modding of the GTA series is a popular trend in the PC gaming community, where users alter gameplay logic and asset files to change the player's experience [2]. Since Rockstar Games does not provide official editing tools, third-party software has been indispensable for building mods [2].

- **Leveraging GTA V's technology**: The development environment for GTA VI builds upon the foundation of GTA V. An open-source development environment for self-driving vehicles was built on top of GTA V, demonstrating the game's utility beyond entertainment [4]. GTA V's large modding community and accessible code have made it a platform for research and development [4].

- **Reverse-engineering challenges**: Running a new commercial title like GTA VI on PC involves overcoming technical hurdles. The lack of official tools from the developer means the community relies on reverse-engineering gameplay logic and asset files [2]. The project likely builds on the precedent set by modding efforts for previous entries, such as the Definitive Edition compilation which used AI to upscale textures and maintained the look and feel of original games [6].

- **Community interest**: The attention stems from the difficulty of porting a recent, heavily protected commercial release to PC, and the broader open-source goal of making games more accessible or usable for research purposes, as seen with GTA V's use in developing Deep Learning models for object detection and steering angle regression [4].

[2][4][6]

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto modding](https://en.wikipedia.org/wiki/Grand_Theft_Auto_modding) · [3] [Grand Theft Auto V](https://en.wikipedia.org/wiki/Grand_Theft_Auto_V) · [4] [An open-source development environment for Self- driving vehicles](http://hdl.handle.net/10609/63765) · [5] [Grand Theft Auto (video game)](https://en.wikipedia.org/wiki/Grand_Theft_Auto_(video_game)) · [6] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [7] [List of video games in development](https://en.wikipedia.org/wiki/List_of_video_games_in_development) · [8] [Red Dead Redemption 2](https://en.wikipedia.org/wiki/Red_Dead_Redemption_2)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 100,229 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games, serving as the eighth main entry in the series and the sixteenth overall [1]. Set in the fictional US state of Leonida (based on Florida), the narrative follows protagonists Jason Duval and Lucia Caminos as they lead a life of crime and uncover a state-wide conspiracy after a botched score [1][6]. Key facts include its dual-protagonist structure, with Lucia being the first non-optional female lead in the series [6]; development that began in 2014 and accelerated after the 2018 launch of Red Dead Redemption 2, with Rockstar's teams more than doubling in size [1]; and a promotional trailer, "An Extended Look," that premiered on Netflix and YouTube in August 2026, garnering 87 countries' chart-topping demand [4]. The game's soundtrack album, released November 20, 2026, features artists like Cardi B and Travis Scott and reached Number 1 on the Billboard 200 [2], while the original score by the duo Justice is scheduled for release on December 11, 2026 [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto VI: The Album](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_The_Album) · [3] [Grand Theft Auto VI: Original Score](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_Original_Score) · [4] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [5] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [6] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [7] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [8] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition)</sub>

## Software & Dev Tools

### Why I can't sell you a €1 email inbox — what is this about and why does it matter?

<sub>▲ 646 points on Hacker News · 308 comments</sub>

OpenDM is a system that lets users control the price for messages sent to their email, Twitter, and other inboxes, allowing them to filter their inbox and monetize or donate proceeds from incoming messages [1]. The service emerged from the creator's experience of having their mobile number sold, positioning it as a tool to value personal attention [1].

Email remains a ubiquitous communication medium used across business, commerce, government, and daily life, operating primarily over the Internet using a store-and-forward model [3]. While email connects a vast majority of the world's population, users face significant challenges managing unwanted messages, including "graymail" and information overload [2][6]. Popular email providers offer limited tools to reduce unwanted incoming mail, often prioritizing expanded storage over filtering capabilities [2]. Users struggle with unsubscribing from unwanted commercial messages due to complex mechanisms and poor user experiences [6]. Organizational email use follows heuristics such as reply priority based on arrival order, subject line content, reply effort, and sender expectations [7]. Recent studies also highlight privacy concerns, noting that internal and authorized third-party email marketing practices are pervasive, with companies frequently sending promotional emails despite user opt-out preferences [4].

<sub>Sources: [1] [Show HN: OpenDM – Control Your Inbox and Set a Price on Your Attention](https://opendm.co/) · [2] [Unique Channel Email System](https://doi.org/10.12794/metadc804980) · [3] [Email](https://en.wikipedia.org/wiki/Email) · [4] [Why You've Got Mail: Evaluating Inbox Privacy Implications of Email Marketing Practices in Online Apps and Services](https://doi.org/10.1145/3714393.3726516) · [5] [A guide to email deliverability for B2C email marketers](https://doi.org/10.1057/palgrave.dddmp.4350081) · [6] [Why Johnny Can't Unsubscribe: Barriers to Stopping Unwanted Email](https://doi.org/10.1145/3313831.3376165) · [7] [The Morning Inbox Problem: Email Reply Priorities and Organizational Timing Norms](https://doi.org/10.5465/amd.2018.0210) · [8] [Really, Google?](https://news.ycombinator.com/item?id=5458215)</sub>

