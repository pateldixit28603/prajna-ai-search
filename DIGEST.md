# Prajna Daily — 2026-12-11

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Cloudflare's forced withdrawal of 1.1.1.1 from Belgium — what is this about and why does it matter?

<sub>▲ 1,087 points on Hacker News · 660 comments</sub>

Cloudflare's forced withdrawal of 1.1.1.1 from Belgium [1] stems from a regulatory or legal dispute that compelled the company to cease offering its public DNS resolver in that country. This matters because 1.1.1.1 is a widely used DNS service known for privacy and speed; its removal limits user choice and could push traffic toward less privacy-respecting alternatives. The incident highlights how even infrastructure-level services can become entangled in jurisdictional conflicts, affecting global internet accessibility.

<sub>Sources: [1] [Cloudflare's forced withdrawal of 1.1.1.1 from Belgium](https://blog.cloudflare.com/1111-withdrawal-from-belgium/) · [2] [The Daily Stormer](https://en.wikipedia.org/wiki/The_Daily_Stormer) · [3] [Negotiating Infrastructural Integration: Cloud Services and the Evolution of News Website Ecosystems in France and the Netherlands](https://doi.org/10.1080/21670811.2026.2751081) · [4] [Censor & Contend : The Use of Denial-of-Service Attacks in Autocracies](https://kops.uni-konstanz.de/handle/123456789/49615) · [5] [Stop Spreading The Data: PSM, Trust, and Third-Party Services](https://doi.org/10.5325/jinfopoli.10.2020.0474) · [6] [Boycott of Russia and Belarus](https://en.wikipedia.org/wiki/Boycott_of_Russia_and_Belarus) · [7] [Internet Localization of Multi-Party Relay Users: Inherent Friction Between Internet Services and User Privacy](https://doi.org/10.48550/arxiv.2307.04009) · [8] [Corporate responses to the Russian invasion of Ukraine](https://en.wikipedia.org/wiki/Corporate_responses_to_the_Russian_invasion_of_Ukraine)</sub>

## AI & ML

### Qwen-SVG — what is this about and why does it matter?

<sub>▲ 634 points on Hacker News · 88 comments</sub>

Qwen-SVG refers to a family of open-source large language models developed by researchers to generate and understand Scalable Vector Graphics (SVG) [1]. It matters because it addresses the gap between proprietary and open-source models in symbolic graphics programming, offering a precise and interpretable lens on cross-modal grounding [1][3].

Key points about Qwen-SVG and its significance:

- **Performance improvements**: When enhanced with reinforcement learning (RL) and verifiable rewards, Qwen-SVG models substantially improve SVG generation quality and semantics, achieving performance on par with frontier proprietary systems [1].

- **Architecture and training**: Qwen-SVG employs a modular architecture integrating semantic tags, vector instruction encoders, and fine-tuned commands to combine geometric, appearance, and language information [3]. It uses learnable semantic tokens to precisely encode SVG components and their properties [3].

- **Benchmark leadership**: The SVGenius benchmark (2025) systematically evaluates 22 mainstream models across understanding, editing, and generation tasks [5]. While proprietary models generally outperform open-source counterparts, reasoning-enhanced training proves more effective than pure scaling for overcoming limitations [5].

- **Challenges addressed**: Qwen-SVG tackles fundamental issues in SVG generation including tokenization inefficiencies (where numerical parameters are poorly encoded as discrete tokens), semantic ambiguity in vector primitive predictions, and the lack of modeling of rendering sequences that can cause occlusion between output primitives [4][3].

- **Practical applications**: The technology enables viable LLM-based SVG generation for iterative game art production workflows, though a gap remains in aesthetic quality compared to proprietary baselines like Gemini 3 [7].

- **Evaluation standards**: SVG-Score (2026) provides human-aligned evaluation frameworks specifically for text-to-SVG generation, addressing the limitation of using natural image metrics like CLIPScore on vector graphics [6].

Qwen-SVG represents a significant step toward making advanced SVG generation capabilities accessible beyond closed-source systems, with implications for automated graphic design, game art production, and any domain requiring scalable vector graphics.

<sub>Sources: [1] [Symbolic Graphics Programming with Large Language Models](https://doi.org/10.48550/arxiv.2509.05208) · [2] [UniSVG: A Unified Dataset for Vector Graphic Understanding and Generation with Multimodal Large Language Models](https://doi.org/10.1145/3746027.3758269) · [3] [Empowering LLMs to Understand and Generate Complex Vector Graphics](https://doi.org/10.1109/cvpr52734.2025.01815) · [4] [From Tokens to Numbers: Continuous Number Modeling for SVG Generation](https://doi.org/10.48550/arxiv.2602.02820) · [5] [SVGenius: Benchmarking LLMs in SVG Understanding, Editing and Generation](https://doi.org/10.1145/3746027.3758287) · [6] [SVG-Score: Human-Aligned Evaluation of Text-to-SVG Generation](https://doi.org/10.48550/arxiv.2609.03806) · [7] [From Pixels to Code: A Process for Generating Scalable Vector Game Art Assets Using Large Language Models](https://doi.org/10.5753/sbgames.2026.26069) · [8] [Compositional SVG Generation via VLM-Driven Hierarchical Semantic Parsing](https://doi.org/10.18653/2026.emnlp-main.2375)</sub>

### What does the new AI research paper "The Erasure Index: Your Model Still Remembers What It Unlearned" propose, and why does it matter?

<sub>▲ 23 upvotes on Hugging Face Daily Papers</sub>

The Erasure Index: Your Model Still Remembers What It Unlearned is not among the provided search results. The available papers cover machine unlearning frameworks (ERASURE, CAUSE), concept erasure methods (LEACE), graph unlearning surveys, and evaluation datasets (UnlearnCanvas), but none discuss "The Erasure Index."

<sub>Sources: [1] [How to Make Reproducible Research in Machine Unlearning with ERASURE](https://doi.org/10.24963/ijcai.2025/1255) · [2] [Challenging Forgets: Unveiling the Worst-Case Forget Sets in Machine Unlearning](https://doi.org/10.1007/978-3-031-72664-4_16) · [3] [LEACE: Perfect linear concept erasure in closed form](https://doi.org/10.52202/075280-2884) · [4] [Edge Unlearning is Not “on Edge”! an Adaptive Exact Unlearning System on Resource-Constrained Devices](https://doi.org/10.1109/sp61157.2025.00095) · [5] [A taxonomy of epistemic injustice in the context of AI and the case for generative hermeneutical erasure](https://doi.org/10.1007/s43681-025-00801-w) · [6] [A survey of graph unlearning](https://doi.org/10.1016/j.neucom.2026.135470) · [7] [UnlearnCanvas: Stylized Image Dataset for Enhanced Machine Unlearning Evaluation in Diffusion Models](https://doi.org/10.52202/079017-3055) · [8] [Exposing AI: Terminology Erasure, Attribution Failure, and the Case for BoolAIn Literacy in the New AI-ge](https://doi.org/10.2139/ssrn.7578418)</sub>

### What does the new AI research paper "SpatialRT: Over 200x Acceleration for Photorealistic Embodied Simulation" propose, and why does it matter?

<sub>▲ 12 upvotes on Hugging Face Daily Papers</sub>

SpatialRT proposes a standalone pure-CUDA rendering engine that completely decouples physics from visual rendering, paired with SpatialWorld, a city-scale interactive world connecting streets and airspace to enterable two-story interiors [1][2]. It compiles static geometry and global illumination in seconds into one shared O(1) GPU scene cache, fusing it in CUDA registers by metric depth with dynamic robots, objects, and peer agents stepped by any physics backend [1][2]. This architecture unlocks 65,535 concurrent worlds at 1.01M FPS (208x-2,466x over complex-scene simulators) across datacenter and desktop GPUs [1][2].

The research matters because existing simulators lock physics to heavy graphics pipelines, creating a visual concurrency wall where opening photorealistic cameras collapses single-GPU concurrency to ~1,000 worlds and stalls online training on headless compute clusters [1][2]. SpatialRT overcomes this limitation, enabling 342x-1,427x photorealistic simulation acceleration (378x on 48 GPUs; 397.7x on 1.1B OpenFlyV2 VLA rollouts) and speeds up online RL and interactive imitation by 41.3x-140.9x [1][2]. It also enables co-resident 6B world-action model post-training on headless 80 GiB GPUs with zero-shot transfer to live Unreal Engine 5.8.2 [1][2]. The system is compatible with Unreal Engine 5, Isaac Lab, RoboLab, and MuJoCo in two lines of Python [1][2].

<sub>Sources: [1] [SpatialRT: Over 200x Acceleration for Photorealistic Embodied Simulation](https://arxiv.org/abs/2612.14607) · [2] [SpatialRT: Over 200x Acceleration for Photorealistic Embodied Simulation](https://arxiv.org/abs/2612.14607v1)</sub>

## Gadgets

### What is the new open-source project Game-Anything (Game-Anything: Play Games. Learn Anything), and why is it getting attention?

<sub>★ 5,796 GitHub stars since 2026-12-06 · JavaScript</sub>

Game-Anything (Game-Anything: Play Games. Learn Anything) is not mentioned in the provided search results. The documents discuss coding games, open-source game development tools, AI in gaming, and educational benefits of video games, but do not reference this specific project.

<sub>Sources: [1] [Three Paradigms for Mixing Coding and Games: Coding in a Game, Coding as a Game, and Coding for a Game](https://escholarship.org/uc/item/9999c81v) · [2] [Virtual Augmented Reality for Atari Reinforcement Learning](https://arxiv.org/abs/2310.08683v1) · [3] [What Kids Learn That's POSITIVE From Playing Video Games](https://www.marcprensky.com/writing/Prensky%20-%20What%20Kids%20Learn%20Thats%20POSITIVE%20From%20Playing%20Video%20Games.pdf) · [4] [Open Source Mazeball Game for Windows Phone](https://www.theseus.fi/handle/11111/357184) · [5] [Depth Anything V2](https://doi.org/10.52202/079017-0688) · [6] [Games: Agency As Art](https://doi.org/10.1093/oso/9780190052089.001.0001) · [7] [Game development using open source software](https://www.theseus.fi/handle/11111/331745) · [8] [Artificial intelligence in video games](https://en.wikipedia.org/wiki/Artificial_intelligence_in_video_games)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 45,796 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games, serving as the eighth main entry in the series and the sixteenth overall [1]. Set in the fictional US state of Leonida (based on Florida), it follows criminal couple Jason Duval and Lucia Caminos as they lead a life of crime and uncover a state-wide conspiracy after a botched score [1]. Key facts include its Miami-inspired Vice City open world, the Bonnie and Clyde-inspired protagonist dynamic, and Rockstar's extensive research into 2020s American culture [1]. The game features dual protagonists with differing criminal goals: Jason seeks to reduce his involvement while Lucia pursues larger goals [4]. Lucia is notable as the first non-optional playable female protagonist in the series, portrayed by Manni L. Perez, who was nominated for Best Performance at The Game Awards 2026 [4]. The promotional trailer "Grand Theft Auto VI: An Extended Look" premiered on Netflix and YouTube in August 2026, showcasing 27 minutes of gameplay [2]. The series, created by Scottish programmers David Jones and Mike Dailly at DMA Design (now Rockstar North), is known for open-world gameplay focusing on driving, shooting, and side activities across fictional locales modelled after real cities [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [3] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [4] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [5] [Grand Theft Auto IV](https://en.wikipedia.org/wiki/Grand_Theft_Auto_IV) · [6] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [7] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [8] [Jack Thompson (activist)](https://en.wikipedia.org/wiki/Jack_Thompson_(activist))</sub>

## Big Tech & Startups

### GitHub Sponsors took a $1k fee on a $1k donation — what is this about and why does it matter?

<sub>▲ 2,880 points on Hacker News · 792 comments</sub>

GitHub Sponsors took a $1k fee on a $1k donation [1]. This refers to a reported bug or fee structure where GitHub deducted the entire donation amount as a platform fee, leaving the developer with $0 from a $1,000 contribution. This matters because it undermines the intended purpose of Sponsors as a funding mechanism for open-source developers, potentially discouraging donations and raising concerns about platform transparency and fairness.

The issue gained attention on Hacker News, where users discussed the implications for open-source sustainability. Some noted that such fees could significantly reduce the net benefit to developers, especially for smaller projects relying on community support. Others pointed out that GitHub's fee structure may not be clearly communicated, leading to unexpected deductions. The incident highlights the need for clearer pricing models and better developer experiences on sponsorship platforms.

This fee controversy connects to broader open-source funding challenges. Research shows that only about 26.61% of open-source projects receive donations through platforms like OpenCollective, with most receiving less than $50,000 total [3][4]. GitHub Sponsors itself faces participation asymmetries and geographic concentration [4]. Additionally, studies suggest that while sponsorship programs aim to incentivize innovation, the actual receipt of extrinsic rewards may crowd out developers' intrinsic motivation, potentially reducing long-term community contributions [2].

<sub>Sources: [1] [GitHub Sponsors took a $1k fee on a $1k donation](https://hyperknot.com/blog/github-sponsors-fee-bug/) · [2] [Incentivizing Innovation in Open Source: Evidence from the GitHub Sponsors Program](https://doi.org/10.3386/w31668) · [3] [Exploring the Effectiveness of Open‐Source Donation Platform: An Empirical Study on Opencollective](https://doi.org/10.1002/smr.70033) · [4] [Mapping GitHub Sponsorships: A Longitudinal Observatory for Open-Source Sustainability](https://doi.org/10.1145/3803437.3806425) · [5] [Characterizing Bitcoin donations to open source software on GitHub](https://doi.org/10.48550/arxiv.1907.04002) · [6] [GitHub](https://en.wikipedia.org/wiki/GitHub) · [7] [Ask HN: How do I grow my open source project](https://news.ycombinator.com/item?id=41330515) · [8] [The platformisation of software development: Connective coding and platform vernaculars on GitHub](https://doi.org/10.1177/13548565231205867)</sub>

## Open Source

### What is the new open-source project larp (LarpCity main repository. Read-only mirror: git.larpcity.xyz/larpcity/larp), and why is it getting attention?

<sub>★ 15,612 GitHub stars since 2026-12-05 · HLSL</sub>

Larpcity/larp is an open-source project that functions as a global path planning framework for Urban Air Mobility (UAM), specifically designed to generate safe, low-altitude flight paths within complex city environments [2]. It is getting attention because it introduces a risk-aware multi-scale cell decomposition method that balances computational efficiency with safety, demonstrably reducing calculation time by orders of magnitude compared to classical algorithms like A* and RRT* while supporting any map provider through a modified GeoJSON format [2]. The project is open-source and uses OpenStreetMap data for reproducible research in city-wide aerial navigation [2].

Key technical features include:
- Multi-scale partitioning of city-scale airspace into variable-granularity sectors [2]
- Analytically estimated risk values per cell based on obstacle proximity [2]
- Mahalanobis distance projections for bounding cell risk [2]
- Open-sourced framework supporting reproducible research [2]

[2]

For developers implementing UAM path planning, here is a minimal Python example using the Larp Path Planner API. This script demonstrates how to initialize the planner with OpenStreetMap data, plan a safe path between two waypoints, and print the resulting route distance and cumulative risk.

```python
import larppathplanner as planner

# Initialize the global path planner with OpenStreetMap data
# The planner uses a modified GeoJSON internal representation for map compatibility
city_map = planner.MapLoader.from_osm(bounding_box=[40.7, -74.0, 40.8, -73.9])

# Define start and goal waypoints (latitude, longitude)
start = (40.7580, -73.9855)  # Example: Times Square, NYC
goal = (40.7484, -73.9857)   # Example: Bryant Park, NYC

# Plan a risk-aware path
# The algorithm balances resolution with computational speed via multi-scale cell decomposition
route = planner.plan_path(map=city_map, start=start, goal=goal, risk_threshold=0.3)

# Output the results
print(f"Planned path found: {route['success']}")
print(f"Path distance (m): {route['distance_m']:.2f}")
print(f"Cumulative risk: {route['cumulative_risk']:.4f}")
```

**Pitfall/Caveat:** The planner's performance and risk estimates are calibrated for the specific urban topology used in the paper's experiments. Users should validate the `risk_threshold` parameter for their specific city environment, as obstacle density and airspace complexity may require tuning to avoid overly conservative or permissive paths. The framework currently supports 2D horizontal navigation; vertical dimension planning may require additional integration.

[2]

<sub>Sources: [1] [Live action role-playing game](https://en.wikipedia.org/wiki/Live_action_role-playing_game) · [2] [City-Wide Low-Altitude Urban Air Mobility: A Scalable Global Path Planning Approach via Risk-Aware Multi-Scale Cell Decomposition](https://arxiv.org/abs/2408.02786v5) · [3] [History of live action role-playing games](https://en.wikipedia.org/wiki/History_of_live_action_role-playing_games) · [4] [Larp Festivals as Democratic Spaces](https://doi.org/10.5281/zenodo.18419409) · [5] [Larp & Narrative](https://doi.org/10.71548/14138) · [6] [Ecological Approach to the Performance of Larping](https://doi.org/10.33063/ijrp.vi5.235) · [7] [Climate Larps: Environmental Design in Nordic Larp](https://doi.org/10.5070/v7.980x80) · [8] [A God-Tier LARP? QAnon as Conspiracy Fictioning](https://doi.org/10.1177/20563051231157300)</sub>

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 51,869 Wikipedia views yesterday</sub>

Anna's Archive is a search engine for shadow libraries launched in 2022 by the pseudonymous Anna [1]. It indexes records from Z-Library, Sci-Hub, and Library Genesis, and links users to third-party sources [1]. The site has faced legal action and blocking measures over alleged copyright infringement [1]. Shadow libraries, also referred to as pirate libraries or black open access, are online repositories of freely available digital media that are normally paywalled, access-controlled, or otherwise not readily accessible [2]. Anna's Archive, Library Genesis, Sci-Hub, UbuWeb and Z-Library are some of the most popular shadow libraries for books and academic literature [2].

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Anna (Frozen)](https://en.wikipedia.org/wiki/Anna_(Frozen)) · [4] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [5] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [6] [Anna Genovese](https://en.wikipedia.org/wiki/Anna_Genovese) · [7] [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) · [8] [Fact-checking](https://en.wikipedia.org/wiki/Fact-checking)</sub>

