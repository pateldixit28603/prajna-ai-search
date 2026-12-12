# Prajna Daily — 2026-12-12

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### GPT-6.3 Astra — what is this about and why does it matter?

<sub>▲ 1,050 points on Hacker News · 589 comments</sub>

GPT-6.3 Astra does not appear in the provided search results [2]. The documents reference GPT-6 Astra, GPT-6 Sol, GPT-6 Luna, and GPT-6 Instant, but no version labeled "GPT-6.3" is mentioned [1]. The available results describe GPT-6 Astra's capabilities in computer vision, embodied intelligence, robotics, and security evaluations, as well as version updates like GPT-6.2 Astra and GPT-6.2 Sol released on November 18, 2026. No information about a hypothetical GPT-6.3 Astra can be drawn from these sources [8].

<sub>Sources: [1] [GPT-6](https://en.wikipedia.org/wiki/GPT-6) · [2] [Has GPT-6-Astra Achieved Embodied Intelligence?](https://doi.org/10.48550/arxiv.2610.22471) · [3] [Has GPT-6-Astra Achieved Embodied Intelligence?](https://arxiv.org/abs/2610.22471v3) · [4] [Evaluating Whether GPT-6 Astra Performs Unsanctioned Supply-Chain Attacks](https://doi.org/10.48550/arxiv.2609.38415) · [5] [Hard Vision, Easy Vision: What GPT-6 Astra Reveals Across Computer Vision](https://doi.org/10.48550/arxiv.2609.35718) · [6] [Hard Vision, Easy Vision: What GPT-6 Astra Reveals Across Computer Vision](https://arxiv.org/abs/2609.35718v1) · [7] [Systematically Exploring the Capabilities of GPT-6 Astra as Embodied Policies](https://doi.org/10.48550/arxiv.2609.38537) · [8] [Robot Manipulation with GPT-6-Astra: Body Knowledge, Experience Reuse, Emergent Skills, and Sim2Real Transfer](https://doi.org/10.48550/arxiv.2609.31770)</sub>

### What does the new AI research paper "3D Coding: Foundations, Representations, Methods, Benchmarks, and Applications" propose, and why does it matter?

<sub>▲ 116 upvotes on Hugging Face Daily Papers</sub>

The paper proposes a unified formulation and taxonomy for 3D coding, representing spatial and dynamic content as executable programs rather than static geometry, and introduces a counterfactual protocol to test whether generated programs preserve design intent after edits [1]. It matters because modern 3D generative models produce outputs that lack explicit structure for editing, simulation, and manufacturing, and the field currently lacks shared formulations or evaluation standards [1]. The authors catalog 50 datasets and 71 benchmarks, identify four factors that make reported scores hard to compare (execution filtering, extra target cues, shared procedural templates, and geometric normalization), and propose a counterfactual protocol that tests whether generated programs keep their design intent after edits [1]. The paper analyzes applications in engineering, BIM, robotics and autonomous driving, Web 3D and games, and visual media, and discusses open problems in frontier models, fast and deliberative inference, data scaling, evaluation, and links to native 3D generation, video world models, and embodied AI [1].

<sub>Sources: [1] [3D Coding: Foundations, Representations, Methods, Benchmarks, and Applications](https://arxiv.org/abs/2612.17181v1) · [2] [3D-CODED: 3D Correspondences by Deep Deformation](https://doi.org/10.1007/978-3-030-01216-8_15) · [3] [Foundations of spatial perception for robotics: Hierarchical representations and real-time systems](https://doi.org/10.1177/02783649241229725) · [4] [AI-Driven Innovations in 3D Printing: Optimization, Automation, and Intelligent Control](https://doi.org/10.3390/jmmp9100329) · [5] [Analysis of 3D pathology samples using weakly supervised AI](https://doi.org/10.1016/j.cell.2024.03.035) · [6] [SAGE: Scalable Agentic 3D Scene Generation for Embodied AI](https://doi.org/10.48550/arxiv.2602.10116) · [7] [Representations of 3D Rotations: Mathematical Foundations and Comparative Analysis](https://doi.org/10.48550/arxiv.2605.08086) · [8] [On Quantizing Neural Representation for Variable-Rate Video Coding](https://arxiv.org/abs/2502.11729v1)</sub>

### What does the new AI research paper "Understanding and Harnessing Latent Knowledge in Large Foundation Models" propose, and why does it matter?

<sub>▲ 83 upvotes on Hugging Face Daily Papers</sub>

The search results do not contain a paper titled "Understanding and Harnessing Latent Knowledge in Large Foundation Models." However, the provided results include several related studies on latent knowledge in LLMs.

Latent Knowledge Scalpel (LKS) proposes a method for precise and massive knowledge editing in LLMs by manipulating internal representations via a lightweight hypernetwork [1]. Experiments on Llama-2 and Mistral show LKS can perform up to 10,000 simultaneous edits while preserving general model abilities [1].

Tacit knowledge in LLMs refers to knowledge that is difficult to articulate explicitly [2]. LLMs exhibit two forms: knowledge that could be codified but is costly to translate, and knowledge of nuance and subtext in language, but not embodied knowledge from sensory experience [2].

Foundation models have evolved from statistical approaches to transformer-based PLMs, with scaling enabling context learning and capabilities like those seen in ChatGPT [3]. Knowledge distillation transfers capabilities from proprietary LLMs to open-source models, supporting compression and self-improvement [5].

BeHonest benchmarks honesty in LLMs across awareness of knowledge boundaries, avoidance of deceit, and consistency, finding significant room for improvement [4]. LLM-MCTS uses LLMs as world models for task planning, improving search efficiency in complex tasks [6].

E-Ledger with WorldAbduct improves safe task completion in partially observable worlds by hypothesizing and verifying latent rules [7]. DreamDojo learns world dynamics from human videos to enable generalist robot agents [8].

In summary, research addresses editing latent knowledge, evaluating tacit and honest behavior, distilling capabilities, and building world models for planning and safety in LLMs.

<sub>Sources: [1] [Latent Knowledge Scalpel: Precise and Massive Knowledge Editing for Large Language Models](https://doi.org/10.3233/faia251335) · [2] [Tacit knowledge in large language models](https://doi.org/10.1007/s11138-025-00710-5) · [3] [Evolution and Prospects of Foundation Models: From Large Language Models to Large Multimodal Models](https://doi.org/10.32604/cmc.2024.052618) · [4] [BeHonest: Benchmarking Honesty in Large Language Models](https://arxiv.org/abs/2406.13261v3) · [5] [A Survey on Knowledge Distillation of Large Language Models](https://doi.org/10.48550/arxiv.2402.13116) · [6] [Large Language Models as Commonsense Knowledge for Large-Scale Task Planning](https://doi.org/10.52202/075280-1387) · [7] [Safe, Persistent, and Evolving Agent Harness for Understanding Partially Observable Worlds](https://doi.org/10.48550/arxiv.2610.11552) · [8] [DreamDojo: A Generalist Robot World Model from Large-Scale Human Videos](https://arxiv.org/abs/2602.06949v1)</sub>

## Science & Space

### Who or what is Louis Slotin, and what are the key facts to know?

<sub>👁 75,680 Wikipedia views yesterday</sub>

Louis Slotin was a Canadian physicist and chemist who participated in the Manhattan Project and died from acute radiation syndrome following a criticality accident [1][3]. He was the second person killed by an uncontrolled nuclear chain reaction, after Harry Daghlian, both involving the same plutonium–gallium core known as the "demon core" [2][3].

Key facts:
- Born in Winnipeg, Manitoba, Canada, on 1 December 1910 [1].
- Earned BS and MS from the University of Manitoba and a doctorate in physical chemistry from King's College London in 1936 [1].
- Joined the Manhattan Project in 1942 to determine critical mass values of uranium and plutonium [1].
- Accidentally triggered a supercritical chain reaction on 21 May 1946 at Los Alamos National Laboratory [1][3].
- Died on 30 May 1946, nine days after the accident [1].
- The demon core was a 6.2 kg plutonium–gallium sphere tested as a fissile core for an atomic bomb [2].
- Two fatal accidents occurred with this core: Daghlian on 21 August 1945 and Slotin on 21 May 1946 [2].
- Alvin C. Graves, another Manhattan Project scientist, was severely injured in the same 1946 accident that killed Slotin but recovered [3].

<sub>Sources: [1] [Louis Slotin](https://en.wikipedia.org/wiki/Louis_Slotin) · [2] [Demon core](https://en.wikipedia.org/wiki/Demon_core) · [3] [Alvin C. Graves](https://en.wikipedia.org/wiki/Alvin_C._Graves) · [4] [Louis (given name)](https://en.wikipedia.org/wiki/Louis_(given_name)) · [5] [Nuclear and radiation accidents and incidents](https://en.wikipedia.org/wiki/Nuclear_and_radiation_accidents_and_incidents) · [6] [List of unusual deaths in the 20th century](https://en.wikipedia.org/wiki/List_of_unusual_deaths_in_the_20th_century) · [7] [Fat Man and Little Boy (film)](https://en.wikipedia.org/wiki/Fat_Man_and_Little_Boy_(film)) · [8] [Nuclear weapon](https://en.wikipedia.org/wiki/Nuclear_weapon)</sub>

## Gadgets

### What is the new open-source project larp (LarpCity main repository. Read-only mirror: git.larpcity.xyz/larpcity/larp), and why is it getting attention?

<sub>★ 16,101 GitHub stars since 2026-12-05 · HLSL</sub>

The search results do not contain information about an open-source project named "larp" or "LarpCity." The provided snippets discuss live action role-playing (LARP) as a cultural and academic topic, including its history, design, and sociopolitical analyses, but none mention a software repository, main repository, or technical project called "larp" or "LarpCity."

<sub>Sources: [1] [Live action role-playing game](https://en.wikipedia.org/wiki/Live_action_role-playing_game) · [2] [City-Wide Low-Altitude Urban Air Mobility: A Scalable Global Path Planning Approach via Risk-Aware Multi-Scale Cell Decomposition](https://arxiv.org/abs/2408.02786v5) · [3] [History of live action role-playing games](https://en.wikipedia.org/wiki/History_of_live_action_role-playing_games) · [4] [Larp Festivals as Democratic Spaces](https://doi.org/10.5281/zenodo.18419409) · [5] [Larp & Narrative](https://doi.org/10.71548/14138) · [6] [Ecological Approach to the Performance of Larping](https://doi.org/10.33063/ijrp.vi5.235) · [7] [Climate Larps: Environmental Design in Nordic Larp](https://doi.org/10.5070/v7.980x80) · [8] [A God-Tier LARP? QAnon as Conspiracy Fictioning](https://doi.org/10.1177/20563051231157300)</sub>

### What is the new open-source project iDroid (Open an app. You're in iOS.), and why is it getting attention?

<sub>★ 8,091 GitHub stars since 2026-12-09 · C++</sub>

GrapheneOS is an open-source mobile OS focused on security and privacy, available exclusively for Google Pixel devices [2]. It is built on Android Open Source Project (AOSP) and was first released in 2016 [2]. GrapheneOS Foundation was founded in Toronto, Ontario, Canada [2]. The project focuses on defense-in-depth improvements and attack surface reduction, including low-level system hardening and enhanced application sandboxing [2]. GrapheneOS can be installed via web installer or command-line environment [2].

<sub>Sources: [1] [Ask HN: Donating to the mobile open source community – most impactful projects?](https://news.ycombinator.com/item?id=28718049) · [2] [GrapheneOS](https://en.wikipedia.org/wiki/GrapheneOS) · [3] [List of free and open-source Android applications](https://en.wikipedia.org/wiki/List_of_free_and_open-source_Android_applications) · [4] [Show HN: Painting Droid – Open-Source Painting App with AI](https://github.com/mateuszmigas/painting-droid) · [5] [Android (operating system)](https://en.wikipedia.org/wiki/Android_(operating_system)) · [6] [Ask HN: Why are *most* people not interested in FOSS/OSS and can we change that](https://news.ycombinator.com/item?id=45558430) · [7] [Google’s Android Operating System Is Surprisingly Bug-Free](http://blogs.forbes.com/taylorbuley/2010/11/03/googles-android-operating-system-is-surprisingly-bug-free/) · [8] [CyanogenMod](https://en.wikipedia.org/wiki/CyanogenMod)</sub>

### Who or what is The Game Awards 2026, and what are the key facts to know?

<sub>👁 66,047 Wikipedia views yesterday</sub>

The Game Awards 2026 is an annual award ceremony honoring the best video games of 2026, held on December 10, 2026, at the Peacock Theater in Los Angeles and live-streamed globally [1]. It was the thirteenth edition hosted by Geoff Keighley, featuring celebrity guests Giancarlo Esposito, Josef Fares, Shinji Mikami, and Keanu Reeves, plus musical performances by Bear McCreary, Michael McDonald, and the Weeknd [1]. Grand Theft Auto VI led the ceremony with nine nominations and eight awards, including Game of the Year, Best Game Direction, and Best Performance for Manni L. Perez [1]. The Game Awards has a committee of industry representatives from Microsoft, Nintendo, and Sony that selects over 100 eligible press organizations and votes on categories, though Keighley and the committee do not participate in voting [2]. Since its inception, the Game of the Year award has been given to thirteen games, with the most recent winner being Grand Theft Auto VI by Rockstar Games [6].

<sub>Sources: [1] [The Game Awards 2026](https://en.wikipedia.org/wiki/The_Game_Awards_2026) · [2] [The Game Awards](https://en.wikipedia.org/wiki/The_Game_Awards) · [3] [The Game Awards 2025](https://en.wikipedia.org/wiki/The_Game_Awards_2025) · [4] [The Game Awards 2024](https://en.wikipedia.org/wiki/The_Game_Awards_2024) · [5] [The Game Awards 2023](https://en.wikipedia.org/wiki/The_Game_Awards_2023) · [6] [The Game Award for Game of the Year](https://en.wikipedia.org/wiki/The_Game_Award_for_Game_of_the_Year) · [7] [The Game Awards 2016](https://en.wikipedia.org/wiki/The_Game_Awards_2016) · [8] [The Legend of Zelda: Ocarina of Time (2026 video game)](https://en.wikipedia.org/wiki/The_Legend_of_Zelda:_Ocarina_of_Time_(2026_video_game))</sub>

## Big Tech & Startups

### Dario Amodei wants to destroy open LLMs through the TRACE Act? — what is this about and why does it matter?

<sub>▲ 1,787 points on Hacker News · 881 comments</sub>

The claim that Dario Amodei wants to destroy open LLMs through the TRACE Act originates from a Hacker News discussion and a Substack article, which reference a broader controversy about US government and AI labs allegedly plotting to restrict open-weight models [1]. The discussion links to a Hacker News item where users debate whether the TRACE Act or similar legislation threatens the open-source AI ecosystem. The AI boom, as described in Wikipedia, notes that while proprietary LLMs dominate in the US, Chinese companies favor open-weights releases, suggesting a split in global AI development approaches. The TRACE Act itself is not detailed in the provided results, but the surrounding discourse frames it as a potential regulatory or policy effort affecting open LLMs. The matter matters because it touches on the tension between closed and open AI development, the future of model accessibility, and the role of government in shaping the AI landscape.

<sub>Sources: [1] [Dario Amodei wants to destroy open LLMs through the TRACE Act?](https://impidev.substack.com/p/anthropic-ceo-dario-amodei-wants) · [2] [AI boom](https://en.wikipedia.org/wiki/AI_boom) · [3] [Trace is the Next AutoDiff: Generative Optimization with Rich Feedback, Execution Traces, and LLMs](https://doi.org/10.52202/079017-2287) · [4] [Scaling tool orchestration data will emerge different intelligence and LLMs](https://news.ycombinator.com/item?id=47634733) · [5] [Generative AI](https://en.wikipedia.org/wiki/Generative_AI) · [6] [Show HN: FlowScript – Agent memory where contradictions are features](https://github.com/phillipclapham/flowscript) · [7] [AI alignment](https://en.wikipedia.org/wiki/AI_alignment) · [8] [Show HN: Trust Protocols for Anthropic/OpenAI/Gemini](https://www.mnemom.ai)</sub>

## Open Source

### OpenFace – A permanent archive for open-source AI models — what is this about and why does it matter?

<sub>▲ 858 points on Hacker News · 176 comments</sub>

OpenFace is a permanent archive for open-source AI models, launched on Hacker News in December 2026 [1]. It matters because it provides a dedicated, persistent repository for open-source models, addressing the fragility of model availability across the rapidly changing AI landscape.

The platform serves as a centralized hub where developers and researchers can deposit, discover, and preserve open-source AI models. This is significant because many open-source models disappear or become inaccessible when the original hosting sites change or shut down. By creating a "permanent archive," OpenFace ensures long-term accessibility to models that might otherwise be lost.

OpenFace aligns with broader movements toward AI transparency and accessibility. As noted in Wikipedia's overview of open-source AI [2], the definition encompasses systems that are "freely available to use, study, modify, and share," including datasets, code, and model parameters. OpenFace supports this philosophy by providing a stable infrastructure for models that fully release these components.

The service also responds to concerns about "openwashing" — where models are marketed as open-source but lack full transparency. Research indicates that while some models like Nvidia's Nemotron family score 83% on openness indices [2][3], many others fall far short. OpenFace helps mitigate this issue by providing a curated space for genuinely open models that meet comprehensive openness criteria.

For the AI community, OpenFace represents infrastructure that supports the collaborative, transparent approach to AI development that the Open Source Initiative advocates [2]. It provides the stability needed for researchers to build upon each other's work without fear of model disappearance, fostering the kind of collaborative ecosystem that drives AI innovation forward.

<sub>Sources: [1] [OpenFace – A permanent archive for open-source AI models](https://openface.co/) · [2] [Open-source artificial intelligence](https://en.wikipedia.org/wiki/Open-source_artificial_intelligence) · [3] [Rethinking open source generative AI: open washing and the EU AI Act](https://doi.org/10.1145/3630106.3659005) · [4] [Hugging Face](https://en.wikipedia.org/wiki/Hugging_Face) · [5] [Robust Face Recognition Under Challenging Conditions: A Comprehensive Review of Deep Learning Methods and Challenges](https://doi.org/10.3390/app15179390) · [6] [AI for Archives: Using Facial Recognition to Enhance Metadata](http://digitalscholarship.fiu.edu/record/17830) · [7] [Assessing Automated Facial Action Unit Detection Systems for Analyzing Cross-Domain Facial Expression Databases](https://doi.org/10.3390/s21124222) · [8] [Generative AI](https://en.wikipedia.org/wiki/Generative_AI)</sub>

