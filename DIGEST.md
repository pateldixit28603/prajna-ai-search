# Prajna Daily — 2026-12-18

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Own Your Phone — what is this about and why does it matter?

<sub>▲ 1,739 points on Hacker News · 501 comments</sub>

"Own Your Phone" refers to the concept of personal agency and responsibility regarding mobile device usage, encompassing how individuals take ownership of their decisions, habits, and the impact of phone use on their lives and relationships. It matters because mobile phones have become central to modern existence, influencing social dynamics, mental health, access to information, and economic opportunity, making intentional use essential.

Key points include:

- **Social and relationship impact**: Partner phubbing (using your phone during interactions with a partner) is negatively related to relationship satisfaction, primarily mediated by feelings of exclusion, reduced perceived partner responsiveness, and less intimacy [2]. However, shared phone use can moderate these adverse effects by informing partners about phone activities, reducing feelings of exclusion [2].
- **Addiction and psychology**: There is a small but significant positive correlation between smartphone addiction and hypnotisability, suggesting that the absorbed, time-distorted state of heavy smartphone use shares characteristics with hypnosis [4]. Targeting these automatic use patterns may promote healthier habits [4].
- **Digital divide and access**: The mass uptake of mobile phones was driven by their necessity during the pandemic for activities like QR code scanning, electronic payments, and staying connected [1]. However, this digitalisation has not disseminated uniformly, creating new forms of social inequality across generations and socio-economic groups [1]. Community Informatics goes beyond the digital divide to make ICT access usable and useful for excluded populations, including the elderly and marginalized groups [1][5].
- **Device distinctions**: Feature phones (or "dumbphones") offer basic functionalities like calling and texting, with limited or no access to apps and social media, making them a growing choice for digital detox due to concerns about smartphone addiction [3].
- **Early adoption and meaning**: Cell phones have become increasingly prevalent in early adolescence, where they are imbued with meanings of connection, autonomy development, and social status [7].

Ultimately, "Own Your Phone" matters because these devices are deeply intertwined with public health, social inequality, relationship quality, and personal well-being. Intentional ownership involves recognizing how phone use shapes daily life, understanding the psychological and social mechanisms at play, and making conscious choices about when and how to use technology.

<sub>Sources: [1] [Mobile Phones: Sick of Your Phone yet? The Infectiousness of Mobile Phone Usage During the Pandemic and the Generational Divide](https://doi.org/10.31273/reinvention.v16i2.1391) · [2] [Partner phubbing: Why using your phone during interactions with your partner can be detrimental for your relationship](https://doi.org/10.1016/j.chb.2021.106932) · [3] [Feature phone](https://en.wikipedia.org/wiki/Feature_phone) · [4] [Hypnotised by Your Phone? Smartphone Addiction Correlates With Hypnotisability](https://doi.org/10.3389/fpsyt.2020.00578) · [5] [What is Community Informatics (and Why Does It Matter)?](https://doi.org/10.48550/arxiv.0712.3220) · [6] [Do You Own Your Practice? Owning Your Decisions and Actions](https://doi.org/10.1097/jat.0000000000000001) · [7] [“The Only 13-Year-Old on Planet Earth Without a Cell Phone”: Meanings of Cell Phones in Early Adolescents’ Everyday Lives](https://doi.org/10.1177/0743558410371127) · [8] [Smartphone](https://en.wikipedia.org/wiki/Smartphone)</sub>

### Bill C-22's passage is a generational mistake — what is this about and why does it matter?

<sub>▲ 1,233 points on Hacker News · 347 comments</sub>

Bill C-22, the Lawful Access Act, has passed the Canadian Senate and received royal assent, making it law [3][2]. The legislation compels electronic service providers to assist law enforcement in providing data without a warrant when individuals are under reasonable suspicion of criminal activity [2]. Canadian VPN provider Windscribe has announced it is pulling out of Canada rather than complying with the bill's requirements [1]. The law allows the government to order digital services to build surveillance tools into their products without judicial authorization, potentially enabling location tracking, interaction monitoring, and app usage data collection for up to 6 months [1]. Tailscale, as a Canadian company, faces potential risk under this new law [3].

<sub>Sources: [1] [Tell HN: Canada just passed privacy-destroying Bill C-22, companies are leaving](https://news.ycombinator.com/item?id=50927980) · [2] [Lawful Access Act](https://en.wikipedia.org/wiki/Lawful_Access_Act) · [3] [Canadian Bill C-22 (Lawful Access Act): Is Tailscale at Risk?](https://news.ycombinator.com/item?id=50926740) · [4] [Bill C-59 and the Former Bill C-22: Compromised Oversight and Continuing Threats to Non-Derogable Rights](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3183313) · [5] [From Bill C-27 to Bill C-36: Why Canada Decoupled AI Regulation from Privacy Law](https://doi.org/10.2139/ssrn.7251720) · [6] [Reviewing Bill C-59, An Act Respecting National Security Matters 2017: What’s new, what’s out, and what’s different from Bill C-51, A National Security Act 2015?](https://doi.org/10.55016/ojs/sppp.v13i1.69409) · [7] [What Bill C-32 Misses: Copyright in academic life...](https://ir.lib.uwo.ca/lawpres/42) · [8] [Millennials](https://en.wikipedia.org/wiki/Millennials)</sub>

## AI & ML

### What does the new AI research paper "Beyond Trial and Error: A Paradigm Shift toward Reliable Omni-Modal Video Generation" propose, and why does it matter?

<sub>▲ 54 upvotes on Hugging Face Daily Papers</sub>

The paper proposes PixVerse-Omni, a video generation model that natively creates 90-second 2K videos using a single backbone for text, images, and multimodal references, supported by the OmniCore engine and Flow-Adaptive Sparse Attention [1]. It matters because it achieves state-of-the-art rankings on Artificial Analysis leaderboards, ranks first across all V-Pitfalls dimensions for physical plausibility and causal progression, and reduces serving compute costs by ~60% through hardware-native sparse kernels and NVFP4 expert execution [1][2].

<sub>Sources: [1] [Beyond Trial and Error: A Paradigm Shift toward Reliable Omni-Modal Video Generation](https://arxiv.org/abs/2612.25958) · [2] [Beyond Trial and Error: A Paradigm Shift toward Reliable Omni-Modal Video Generation](https://arxiv.org/abs/2612.25958v1) · [3] [Omni-Video: Democratizing Unified Video Understanding and Generation](https://doi.org/10.48550/arxiv.2507.06119) · [4] [LynnReal-Omni: Native multi-modal Video Generation for Agentic Visual Workflows](https://doi.org/10.48550/arxiv.2609.15863) · [5] [Omni-Video 2: Scaling MLLM-Conditioned Diffusion for Unified Video Generation and Editing](https://doi.org/10.48550/arxiv.2602.08820) · [6] [A Benchmark for Omni-Modal Reasoning in Long Videos](https://doi.org/10.48550/arxiv.2512.16978) · [7] [Ming-Omni: A Unified Multimodal Model for Perception and Generation](https://doi.org/10.48550/arxiv.2506.09344) · [8] [Mogao: An Omni Foundation Model for Interleaved Multi-Modal Generation](https://doi.org/10.48550/arxiv.2505.05472)</sub>

### What does the new AI research paper "Harmonizing Past and Present: Streaming Video Understanding via Complementary On-Policy Self-Distillation" propose, and why does it matter?

<sub>▲ 42 upvotes on Hugging Face Daily Papers</sub>

The paper proposes **StreamDuo**, a complementary on-policy self-distillation framework for streaming video understanding that constructs two views of privileged information: a History teacher using compact semantic captions for explicit past recall, and a Realtime teacher using recent frames for focused present perception [1]. It then distills their specialized guidance into a unified student via evidence-based routing [1][2]. This matters because streaming video understanding (SVU) requires multimodal large language models to answer queries over unbounded video streams under fixed memory budgets, and StreamDuo addresses the intrinsic conflict between retaining visual history (which improves long-term recall) and real-time perception (which benefits from raw recent frames) [1][2]. Experiments show StreamDuo substantially outperforms state-of-the-art recent-frame baselines, streaming memory models, and online video agents on OVO-Bench and StreamingBench [1][2].

<sub>Sources: [1] [Harmonizing Past and Present: Streaming Video Understanding via Complementary On-Policy Self-Distillation](https://arxiv.org/abs/2612.26075) · [2] [Harmonizing Past and Present: Streaming Video Understanding via Complementary On-Policy Self-Distillation](https://arxiv.org/abs/2612.26075v1) · [3] [EGSD: Event-Grounded Self-Distillation for Streaming Video Understanding](https://doi.org/10.48550/arxiv.2609.36803) · [4] [EGSD: Event-Grounded Self-Distillation for Streaming Video Understanding](https://arxiv.org/abs/2609.36803v3) · [5] [StreamOPD: A Post-Training Recipe with Spatio-Temporal Cue Gating for Streaming Video Understanding](https://arxiv.org/abs/2608.16320v1) · [6] [StreamAPD: Self-Improving Offline Video LLMs for Online Interaction via Agentic Policy Distillation](https://arxiv.org/abs/2612.11333v2) · [7] [Self-Supervised On-Policy Distillation for Omni-Modal Video Captioning](https://doi.org/10.18653/2026.emnlp-main.651) · [8] [Self-Supervised On-Policy Distillation for Omni-Modal Video Captioning](https://arxiv.org/abs/2611.36990v1)</sub>

## Science & Space

### Who or what is Raoni Metuktire, and what are the key facts to know?

<sub>👁 43,523 Wikipedia views yesterday</sub>

Raoni Metuktire (c. 1932–2026) was an indigenous Brazilian leader and environmentalist who served as a chief of the Kayapó people from the Mato Grosso and Pará regions south of the Amazon River [1]. He became internationally known in the 1980s for his efforts alongside musician Sting to promote the demarcation of Kayapó territory [1][8]. Raoni embarked on global tours advocating for indigenous rights and the protection of the Amazon rainforest, and was recognized for his lip plate and status as a symbol of Amazon preservation [1]. He died on 14 December 2026, and was regarded as one of the world's leading living indigenous representatives at the time of his death [1][3].

<sub>Sources: [1] [Raoni Metuktire](https://en.wikipedia.org/wiki/Raoni_Metuktire) · [2] [Raoni (given name)](https://en.wikipedia.org/wiki/Raoni_(given_name)) · [3] [Deaths in 2026](https://en.wikipedia.org/wiki/Deaths_in_2026) · [4] [Jean-Pierre Dutilleux](https://en.wikipedia.org/wiki/Jean-Pierre_Dutilleux) · [5] [List of organisms named after famous people (born 1925–1949)](https://en.wikipedia.org/wiki/List_of_organisms_named_after_famous_people_(born_1925%E2%80%931949)) · [6] [Anitta (singer)](https://en.wikipedia.org/wiki/Anitta_(singer)) · [7] [Dilma Rousseff](https://en.wikipedia.org/wiki/Dilma_Rousseff) · [8] [Sting (musician)](https://en.wikipedia.org/wiki/Sting_(musician))</sub>

## Big Tech & Startups

### Internet Friends — what is this about and why does it matter?

<sub>▲ 1,764 points on Hacker News · 352 comments</sub>

Internet Friends refers to online connections formed through digital platforms, which can serve as social support but may also contribute to loneliness or superficial relationships depending on usage patterns. The phenomenon matters because it reflects broader shifts in how humans maintain relationships, spend leisure time, and consume content in the digital age.

Key points from the search results:

- **Social impact & loneliness**: Early research found that increased Internet use correlates with keeping up with fewer friends, less family time, more daily stressors, and higher loneliness, even when communication was the primary reason for going online [3][4]. Later studies present a more complex picture: while there is no evidence that online relationships displace face-to-face ones, people with online friends tend to be lonelier than those without [2].
- **Cultural & community aspects**: Online forums and social networks enable the formation of niche communities, including pro-anorexia ("pro-ana") groups that connect individuals around shared behaviors, illustrating how "friends" online can reinforce harmful norms [4].
- **Commercial & licensing value**: The TV show "Friends" remains a high-value licensed property; Netflix paid $100 million for a one-year streaming license, a $70 million increase from the prior year, demonstrating the show's enduring cultural and commercial significance [5].
- **Quality vs. quantity**: Having many online connections does not guarantee informational or emotional benefits; content relevance and meaningful interaction matter more than friend counts [6].

In summary, Internet Friends can offer connection and support but also carry risks of displacement, loneliness, and exposure to problematic communities. The impact depends on how these relationships are formed, maintained, and valued alongside offline ties.

<sub>Sources: [1] [What do they say about “Friends”? A cross-cultural study on Internet discussion forum](https://doi.org/10.1016/j.chb.2007.04.001) · [2] [The Internet, Social Networks and Loneliness](https://digitalcommons.calpoly.edu/mgmt_fac/3) · [3] [Social impact of the Internet: what does it mean?](https://doi.org/10.1145/290133.290140) · [4] [Friends of virtual Ana--the phenomenon of pro-anorexia in the Internet](https://pubmed.ncbi.nlm.nih.gov/21452504) · [5] [IT DOES MATTER WHO YOUR FRIENDS ARE: A CASE STUDY OF NETFLIX AND “FRIENDS” LICENSING](https://doi.org/10.47177/gjbp.04.01.2020.006) · [6] [Ask HN: Social Networks as Informational Hunger Companions](https://news.ycombinator.com/item?id=4423673) · [7] [What you need, my friend, is an Internet Online Website](http://asides.bmannconsulting.com/what-you-need-my-friend-is-an-internet-online-0) · [8] [Cyberpeace: Why Internet Governance Matters for Global Peace and Stability](https://doi.org/10.1111/pech.12373)</sub>

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 174,912 Wikipedia views yesterday</sub>

Anna's Archive was an open-source search engine for shadow libraries launched by the pseudonymous Anna in 2022, shortly after law enforcement efforts to shut down Z-Library [1]. It aggregated records from Z-Library, Sci-Hub, and Library Genesis (LibGen), among other sources, and called itself "the largest truly open library in human history" [1]. The site aimed to "catalog all the books in existence" and "track humanity's progress toward making all these books easily available in digital form" [1]. Anna's Archive claimed not to be liable for downloads of copyrighted works since it did not directly host any files, instead linking to third-party downloads [1]. The platform ceased operation on December 16, 2026, after facing government blocks and legal action from rightsholders and publishing trade associations for engaging in large-scale copyright infringement [1]. Shadow libraries, also referred to as pirate libraries or black open access, are online repositories of freely available digital media that are normally paywalled, access-controlled, or otherwise not readily accessible [2]. Library Genesis, Sci-Hub, UbuWeb and Z-Library are some of the most popular shadow libraries for books and academic literature, as was Anna's Archive prior to its closure in 2026 [2].

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Anna (Frozen)](https://en.wikipedia.org/wiki/Anna_(Frozen)) · [4] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [5] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [6] [Anna Genovese](https://en.wikipedia.org/wiki/Anna_Genovese) · [7] [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) · [8] [Fact-checking](https://en.wikipedia.org/wiki/Fact-checking)</sub>

## Open Source

### What is the new open-source project freefall (The #1 open-source alternative to OpenAI Skydive. Talk, it clicks. Voice + screen agent for macOS that works with any model.), and why is it getting attention?

<sub>★ 25,919 GitHub stars since 2026-12-15 · Python</sub>

Freefall is an open-source project positioned as the #1 alternative to OpenAI's Skydive [1]. It functions as a voice and screen agent for macOS, designed to work with any AI model. The project is gaining attention because it offers a free, open-source alternative to proprietary AI agents, appealing to users who prioritize transparency and model flexibility. [2][1]

<sub>Sources: [1] [Freefall – Open-source alternative to OpenAI Skydive](https://github.com/walidboulanouar/freefall) · [2] [The #1 open-source alternative to OpenAI Skydive. Talk, it clicks](https://ranker.flisk.si/walidboulanouar/freefall) · [3] [Introduction: Public Communication in Freefall](https://doi.org/10.1007/978-3-031-83364-9_1) · [4] [Freefall 3050 A.D.](https://en.wikipedia.org/wiki/Freefall_3050_A.D.) · [5] [Freefall: America, Free Markets, and the Sinking of the World Economy](https://en.wikipedia.org/wiki/Freefall:_America,_Free_Markets,_and_the_Sinking_of_the_World_Economy) · [6] [After the Uprisings: The Arab World in Freefall, Fragmentation or Reconfiguration?](http://hdl.handle.net/10938/21224) · [7] [Quantitative model of record stratospheric freefall](https://doi.org/10.1088/0143-0807/34/4/841) · [8] [Supersonic freefall—a modern adventure as a topic for the physics class](https://doi.org/10.1088/0031-9120/48/2/150)</sub>

### What is the new open-source project opensky (The best open-source alternative to OpenAI Skydive for macOS, Windows and Linux. Control your desktop by voice or text with ChatGPT or Gemini Live, or run offli), and why is it getting attention?

<sub>★ 4,817 GitHub stars since 2026-12-14 · JavaScript</sub>

OpenSky is an open-source project described as an alternative to OpenAI Skydive, available for macOS, Windows, and Linux [1]. It allows users to control their desktop using voice or text with ChatGPT or Gemini Live, or run offline [1]. The project is gaining attention because it provides a local, open-source option for desktop control, addressing privacy and accessibility concerns associated with cloud-based AI assistants.

<sub>Sources: [1] [Opensky – Open-source alternative to OpenAI Skydive](https://github.com/saadkamal/opensky) · [2] [[Poster] Improving light aviation safety through traffic sharing and OpenSky ADS-B feed](https://doi.org/10.59490/joas.2023.7221) · [3] [OpenSky Report 2024: Analysis of Global Flight Contrail Formation and Mitigation Potential](https://resolver.tudelft.nl/85b301d9-4753-428d-a720-c49a37bb8de9) · [4] [Ask HN: How do you find contributors to your open source projects?](https://news.ycombinator.com/item?id=37855184) · [5] [Optimising the OpenSky network](https://ora.ox.ac.uk/objects/uuid:cfe52abf-7b6a-4d91-9be3-5ad68a97d2de/files/mfb7b8da6c28a0337073f536fa972bca5) · [6] [Integrating the OpenSky Network into GNSS-R Climate Monitoring Research](https://doi.org/10.3390/proceedings2020059011) · [7] [Scaling the Timing-Based Detection of Anomalies in Real-World Aircraft Trajectories](https://doi.org/10.59490/joas.2023.7205) · [8] [Evaluation of the Sequencing and Merging Procedures at Three European Airports Using Opensky Data](https://doi.org/10.3390/engproc2021013013)</sub>

