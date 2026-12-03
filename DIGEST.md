# Prajna Daily — 2026-12-03

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### NSA advises immediate transition to post-quantum cryptography — what is this about and why does it matter?

<sub>▲ 1,541 points on Hacker News · 851 comments</sub>

NSA advises immediate transition to post-quantum cryptography to protect national security data from future quantum computer attacks [1]. This directive matters because current public-key systems like RSA and ECDSA rely on mathematical problems that quantum computers could solve using Shor's algorithm, rendering them insecure [5][6]. The transition is critical for data requiring long-term confidentiality, as "Q-Day"—the point when quantum computers can break existing encryption—could arrive without warning [8]. NIST has been leading a standardization effort since 2016, publishing four quantum-safe algorithms in July 2022 [4]. Migration requires cryptographic agility—the ability to swap algorithms seamlessly—and hybrid approaches during transition [4][5]. Failure to transition before quantum computers reach sufficient power will jeopardize communication protocols, digital signing, and authentication frameworks globally [5].

<sub>Sources: [1] [NSA advises immediate transition to post-quantum cryptography](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) · [2] [What Is Post-Quantum Cryptography? – NIST](https://www.nist.gov/cybersecurity/what-post-quantum-cryptography) · [3] [Explainer: What is post-quantum cryptography?](https://www.technologyreview.com/s/613946/explainer-what-is-post-quantum-cryptography/) · [4] [Post-quantum Cryptography](https://doi.org/10.1007/978-3-031-33386-6_10) · [5] [Identifying Research Challenges in Post Quantum Cryptography Migration and Cryptographic Agility](https://doi.org/10.48550/arxiv.1909.07353) · [6] [Post-quantum cryptography](https://en.wikipedia.org/wiki/Post-quantum_cryptography) · [7] [Post-quantum cryptography](https://doi.org/10.1038/nature23461) · [8] [Quantum threat](https://en.wikipedia.org/wiki/Quantum_threat)</sub>

### What to Make of the NSA Advisory — what is this about and why does it matter?

<sub>▲ 495 points on Hacker News · 147 comments</sub>

The National Security Agency (NSA) is a U.S [2]. Department of Defense intelligence agency established in 1952 [7]. It conducts global signals intelligence (SIGINT) collection and has been involved in controversial surveillance programs, including bulk telephony metadata collection and Internet interception [4][3]. The agency's activities have faced significant constitutional challenges regarding civil liberties [3][4]. Additionally, the NSA was implicated in the Dual EC DRBG cryptographic standard, which contained a potential backdoor later withdrawn in 2014 [5].

Key points about NSA surveillance and related issues:

- **Surveillance Programs**: The NSA approved two main collection activities by the Foreign Intelligence Surveillance Court: bulk collection of telephony metadata for domestic and international calls, and interception of Internet-based communications targeting foreigners (which may incidentally collect U.S [4]. persons' communications) [4].

- **Constitutional Challenges**: Critics argue NSA data seizures are unconstitutional because the agency demands private companies turn over records of every phone call, storing metadata on supercomputers for later analysis [2]. The legal rationales for these programs have shifted over time, though the actual surveillance practices have remained largely consistent from the Bush administration onward [3].

- **Cryptography Concerns**: Dual EC DRBG, a NIST-standardized random number generator, was widely suspected of containing an NSA-placed backdoor, raising concerns about intentional vulnerabilities in cryptographic standards [5].

- **Civil Liberties Implications**: The massive surveillance programs revealed by Edward Snowden have created complex legal and ethical questions about the balance between national security and individual rights [3].

| Aspect | Details |
|--------|---------|
| **Agency** | NSA (U.S. Department of Defense) |
| **Established** | 1952 [7] |
| **Employees** | ~32,000 [7] |
| **Budget** | CIA larger at $14.7 billion (2013) [7] |
| **Key Programs** | Bulk metadata collection, Internet interception [4] |
| **Legal Status** | FISC approval under FISA [4] |
| **Controversies** | Constitutional challenges, potential cryptographic backdoors [2][5] |

<sub>Sources: [1] [The View from Inside the NSA Review Group](https://chicagounbound.uchicago.edu/journal_articles/8208) · [2] [Why the NSA Data Seizures Are Unconstitutional](https://scholarship.law.georgetown.edu/facpub/1659) · [3] [NSA Surveillance: The Implications for Civil Liberties](http://hdl.handle.net/1811/73358) · [4] [Overview of Constitutional Challenges to NSA Collection Activities and Recent Developments](https://digital.library.unt.edu/ark:/67531/metadc284472/) · [5] [Dual EC DRBG](https://en.wikipedia.org/wiki/Dual_EC_DRBG) · [6] [The NSA in Global Perspective: Surveillance, Human Rights, and International Counterterrorism](https://ir.lawnet.fordham.edu/cgi/viewcontent.cgi?article=4980&context=flr) · [7] [National Security Agency](https://en.wikipedia.org/wiki/National_Security_Agency) · [8] [NSA membership will entail responsibility, involvement](http://hdl.handle.net/1911/45981)</sub>

## AI & ML

### What does the new AI research paper "Visual In-Context Reinforcement Learning with General-Purpose Pretrained Regressors" propose, and why does it matter?

<sub>▲ 15 upvotes on Hugging Face Daily Papers</sub>

The search results do not contain a paper titled "Visual In-Context Reinforcement Learning with General-Purpose Pretrained Regressors." None of the provided results [1]-[8] match this title or describe its specific proposals. 

However, the results cover related AI research topics:

- **Affordance-guided RL** ([1]): KAGI uses vision-language models to define dense rewards for autonomous robotic learning, improving sample efficiency on manipulation tasks in 30K fine-tuning steps.
- **Persistent exploration in visual search** ([2]): A reinforcement learning method that guides models to continue exploring after failed attempts, improving accuracy on hard VisualProbe problems from 50.0% to 66.0%.
- **Multi-task RL with context representations** ([3]): Uses metadata and composable representations for knowledge transfer across 50 robotic manipulation tasks in Meta-World.
- **Multimodal in-context learning** ([4]): Addresses the inductive gap in VLMs through visual token compression, dynamic attention rebalancing, and chain-of-thought reasoning.
- **Human-guided RL with explanations** ([5]): EXPAND method uses visual explanations to encourage encoding of task-relevant features through context-aware data augmentation.
- **Curiosity-driven RL for visual paragraphs** ([6]): Enhances diversity and accuracy of generated paragraphs by modeling captioning as long-term decision-making with intrinsic rewards.
- **UniVG-R1: Reasoning-guided visual grounding** ([7]): Uses rule-based RL to encourage correct reasoning chains, achieving state-of-the-art performance on MIG-Bench with 9.1% improvement.

These papers collectively advance reinforcement learning in robotic manipulation, visual reasoning, and multimodal learning, but none propose the specific "Visual In-Context Reinforcement Learning with General-Purpose Pretrained Regressors" framework.

<sub>Sources: [1] [Affordance-Guided Reinforcement Learning via Visual Prompting](https://arxiv.org/abs/2407.10341v6) · [2] [Learning to Persist in Visual Search](https://arxiv.org/abs/2611.36436v1) · [3] [Multi-Task Reinforcement Learning with Context-based Representations](https://doi.org/10.48550/arxiv.2102.06177) · [4] [Enhancing Multimodal In-Context Learning via Inductive-Deductive Reasoning](https://arxiv.org/abs/2605.02378v1) · [5] [Widening the Pipeline in Human-Guided Reinforcement Learning with Explanation and Context-Aware Data Augmentation](https://arxiv.org/abs/2006.14804v5) · [6] [Curiosity-driven Reinforcement Learning for Diverse Visual Paragraph Generation](https://arxiv.org/abs/1908.00169v2) · [7] [UniVG-R1: Reasoning Guided Universal Visual Grounding with Reinforcement Learning](https://arxiv.org/abs/2505.14231v1) · [8] [Learning and Planning with a Semantic Model](https://arxiv.org/abs/1809.10842v1)</sub>

### What does the new AI research paper "Agentic Group Evolution For Frontier Scientific Discovery" propose, and why does it matter?

<sub>▲ 11 upvotes on Hugging Face Daily Papers</sub>

Agentic Group Evolution For Frontier Scientific Discovery proposes Group Evolution, a multi-agent system where agents propose results, peer-review each other, and only accepted results enter a shared library that all agents build upon [1]. It matters because with ten agents on a public API, it ranked first on TCSExam-Lite and discovered a transaction scheduling program with better makespan than any published result [1]. Most significantly, it designed an algorithm for adversarial bandits with polylogarithmic memory that passed the Lean kernel check, directly resolving a frontier learning theory open problem listed at SODA 2026 [1]. This was achieved in a single 15.6-hour run, while no baseline—including GPT-6 Astra with Codex—reached this bound within 24 hours [1].

<sub>Sources: [1] [Agentic Group Evolution For Frontier Scientific Discovery](https://arxiv.org/abs/2612.00750v1) · [2] [From AI for Science to Agentic Science: A Survey on Autonomous Scientific Discovery](https://doi.org/10.48550/arxiv.2508.14111) · [3] [EvoSci: A Bio-Inspired Multi-Agent Framework for the Evolution of Scientific Discovery](https://doi.org/10.18653/v1/2026.acl-long.447) · [4] [SAGE: A Quantitative Evaluation of Socialized Evolution in Agent Ecosystems](https://arxiv.org/abs/2606.03544v1) · [5] [CORAL: Towards Autonomous Multi-Agent Evolution for Open-Ended Discovery](https://doi.org/10.48550/arxiv.2604.01658) · [6] [Accelerating scientific discovery with Co-Scientist](https://doi.org/10.1038/s41586-026-10644-y) · [7] [AlphaEvolve: A coding agent for scientific and algorithmic discovery](https://doi.org/10.48550/arxiv.2506.13131) · [8] [Photonics-GCCE: group collaborative-competitive evolution multi-agent framework for universal and autonomous optical design](https://arxiv.org/abs/2609.28045v1)</sub>

## Gadgets

### What is the new open-source project foxhound (A compatibility layer that runs Xbox Series (GDK) executables on Windows: console Direct3D 12 and GPU shaders translated to PC Direct3D 12/DXIL, plus the consol), and why is it getting attention?

<sub>★ 3,258 GitHub stars since 2026-11-26 · Rust</sub>

The new open-source project named "foxhound" is a compatibility layer that runs Xbox Series (GDK) executables on Windows by translating console Direct3D 12 and GPU shaders to PC Direct3D 12/DXIL. It is getting attention because it enables playing Xbox Series games on Windows platforms, expanding gaming accessibility.

<sub>Sources: [1] [The life of a foxhound / by John Mills ; Illustrated by John Leech.](https://doi.org/10.5962/bhl.title.25245) · [2] [HMS Foxhound (H69)](https://en.wikipedia.org/wiki/HMS_Foxhound_(H69)) · [3] [The foxhound, by Roger D. Williams.](https://doi.org/10.5962/bhl.title.21220) · [4] [Foxes, foxhounds and fox-hunting / by Richard Clapham ; With an introduction by the Right Hon. Lord Willoughby de Broke.](https://doi.org/10.5962/bhl.title.25226) · [5] [Transmission of Equine Influenza Virus to English Foxhounds](https://doi.org/10.3201/eid1403.070643) · [6] [Metal Gear (video game)](https://en.wikipedia.org/wiki/Metal_Gear_(video_game)) · [7] [FP-tracer: Fine-grained Browser Fingerprinting Detection via Taint-tracking and Entropy-based Thresholds](https://doi.org/10.56553/popets-2024-0092) · [8] [Hounds / by Frank Townend Barton.](https://doi.org/10.5962/bhl.title.28541)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 79,450 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1]. It is the eighth main entry in the series, following 2013's Grand Theft Auto V, and the sixteenth overall [1]. Set in the fictional US state of Leonida (based on Florida), the story follows Jason Duval and Lucia Caminos as they lead a life of crime to secure a better future for themselves and their son [1]. After a botched score, they uncover a state-wide criminal conspiracy and are forced to flee police persecution as fugitives [1]. The game's open world allows players to roam Leonida and its Miami-inspired Vice City, and it parodies Floridian and 2020s American culture [1]. Preliminary work began in 2014 after the release of Grand Theft Auto V; principal production began after the 2018 launch of Red Dead Redemption 2, and Rockstar's global development teams had more than doubled since then [1]. The protagonists' dynamic is inspired by Bonnie and Clyde [1]. In November 2026, GTA VI earned US$3.79 billion in day-one sales [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [3] [2026 in video games](https://en.wikipedia.org/wiki/2026_in_video_games) · [4] [Pirate Shop Token](https://en.wikipedia.org/wiki/Pirate_Shop_Token) · [5] [List of best-selling video games](https://en.wikipedia.org/wiki/List_of_best-selling_video_games) · [6] [List of video games listed among the best](https://en.wikipedia.org/wiki/List_of_video_games_listed_among_the_best) · [7] [List of best-selling video games in the United States by year](https://en.wikipedia.org/wiki/List_of_best-selling_video_games_in_the_United_States_by_year) · [8] [VanossGaming](https://en.wikipedia.org/wiki/VanossGaming)</sub>

## Big Tech & Startups

### Anthropic and OpenAI should release their secret internal models — what is this about and why does it matter?

<sub>▲ 485 points on Hacker News · 313 comments</sub>

The debate centers on whether Anthropic and OpenAI should release their proprietary AI model weights, training methods, and data publicly [2]. Proponents argue that open-sourcing would democratize access, foster transparency, and prevent dangerous concentration of power. Critics counter that full release poses national security risks, enables malicious use, and that most users lack the infrastructure to run such models without data centers [1][2].

Anthropic and OpenAI are both American AI public benefit corporations developing proprietary large language models [3]. Anthropic's flagship is Claude, offered in tiers including Opus and Sonnet, while OpenAI's key products are the GPT series and ChatGPT [3][8]. Both companies have faced criticism for not open-sourcing their technology, with some arguing they should share model weights, training methods, and data to avoid monopolizing AI [2][3].

The AI boom, ongoing since the early 2020s, has seen rapid growth in proprietary models from US companies and open-weights releases from Chinese firms [6]. Controversies include environmental impact, copyright issues, cybersecurity threats, and the risk of an economic bubble [6]. The concentration of advanced AI capabilities in a few closed models raises concerns about accountability and equitable access [2].

Releasing internal models could accelerate research and allow broader scrutiny of safety properties, but would also expose potentially dangerous capabilities and training data. The tension between openness and responsibility reflects broader societal confusion about AI's role, valuation, and future development trajectory [2][4].

<sub>Sources: [1] [Anthropic and OpenAI should release their secret internal models](https://www.dwarkesh.com/p/no-internal-external-gap) · [2] [What do Americans want? Their thoughts on AI are so confusing](https://news.ycombinator.com/item?id=50654961) · [3] [Anthropic](https://en.wikipedia.org/wiki/Anthropic) · [4] [Verdict On AGI: A Critical Audit of OpenAI's Claim to Have Achieved Artificial General Intelligence](https://doi.org/10.5281/zenodo.22313020) · [5] [Tell HN: Anthropic found 36 bugs (6 CVEs) in Pion, OpenAI missed them](https://news.ycombinator.com/item?id=50124600) · [6] [AI boom](https://en.wikipedia.org/wiki/AI_boom) · [7] [Claude (AI)](https://en.wikipedia.org/wiki/Claude_(AI)) · [8] [OpenAI](https://en.wikipedia.org/wiki/OpenAI)</sub>

## Open Source

### What is the new open-source project f-ck_data_brokers (f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.), and why is it getting attention?

<sub>★ 4,103 GitHub stars since 2026-11-26 · Python</sub>

f-ck_data_brokers is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf [1][2]. It is getting attention because it addresses the systemic non-compliance found in privacy regulations: over 40% of registered California data brokers never respond to data access requests [1], and more than one-fifth demand identity verification for opt-out requests despite CCPA prohibitions [1]. The script likely automates the exercise of consumer rights that regulators struggle to enforce.

<sub>Sources: [1] [Privacy-Preserving Consumer Rights Requests to Data Brokers](https://escholarship.org/uc/item/04c1c9rd) · [2] [Opted Out, Yet Tracked: Are Regulations Enough to Protect Your Privacy?](https://doi.org/10.56553/popets-2024-0016) · [3] [DuckDuckGo](https://en.wikipedia.org/wiki/DuckDuckGo) · [4] [Facebook](https://en.wikipedia.org/wiki/Facebook) · [5] [Mozilla](https://en.wikipedia.org/wiki/Mozilla) · [6] [List of The Daily Show episodes (2025)](https://en.wikipedia.org/wiki/List_of_The_Daily_Show_episodes_(2025)) · [7] [Brokering Policies and Execution Monitors for IoT Middleware](https://doi.org/10.1145/3322431.3325098) · [8] [OpenAI](https://en.wikipedia.org/wiki/OpenAI)</sub>

## Software & Dev Tools

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 47,102 Wikipedia views yesterday</sub>

Anna's Archive is an open-source search engine for shadow libraries launched in 2022 by the pseudonymous Anna [1]. It aggregates records from Z-Library, Sci-Hub, and Library Genesis, and claims to be "the largest truly open library in human history," aiming to catalog all books in existence [1]. Shadow libraries are online repositories of paywalled or access-controlled digital media, and Anna's Archive is one of the most popular alongside Library Genesis, Sci-Hub, and Z-Library [2]. The platform does not host files directly but links to third-party downloads, which has led to government blocks and legal action from rightsholders and publishing trade associations for large-scale copyright infringement [1].

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Anna (Frozen)](https://en.wikipedia.org/wiki/Anna_(Frozen)) · [4] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [5] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [6] [Anna of Russia](https://en.wikipedia.org/wiki/Anna_of_Russia) · [7] [Anna Genovese](https://en.wikipedia.org/wiki/Anna_Genovese) · [8] [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)</sub>

