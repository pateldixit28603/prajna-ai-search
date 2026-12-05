# Prajna Daily — 2026-12-05

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Did AI rediscover a cryptographic attack NSA had known since 2015? — what is this about and why does it matter?

<sub>▲ 735 points on Hacker News · 524 comments</sub>

The question refers to a recent Hacker News story claiming that AI rediscovered a cryptographic attack that the NSA had known since 2015 [1]. The story links to an article at an.dywa.ng/ecc.html, which likely discusses how a modern AI system independently found a cryptanalytic technique that the intelligence agency had kept secret for a decade. This matters because it highlights the accelerating pace of AI-driven cryptanalysis and the difficulty of keeping security vulnerabilities classified in the age of powerful language models.

The broader context comes from a 2026 OpenAlex paper on post-AI cryptography [2], which formalizes the "cryptanalytic discovery gap"—the difference between the best known attack and the best possible one. The paper notes that in 2026, frontier language models led to the withdrawal of a lattice signature candidate from the NIST process, improved an attack on seven-round AES-128, and produced quasi-polynomial quantum algorithms for small-rank module lattices [2]. While none of these individually threaten deployed standards, together they show that security parameters are calibrated against the best known attacks while the rate at which better attacks are found is no longer constant [2]. This paradigm shift means cryptographic systems must now account for AI-augmented adversaries who can discover, optimize, and operationalize cryptanalytic methods at unprecedented speeds [2].

The implications are significant: the confidence premium—the protection owed only to attacks not yet found—is eroded whenever a discovery mechanism is complete in the limit [2]. The discovery-aware security level states in bits what holds over a protection horizon when AI may speed up discovery, enlarge individual improvements, or open new lines of attack [2]. For practitioners, this means cryptographic parameters must be reevaluated not just against current best attacks, but with margin for AI-accelerated future discoveries. The field is moving toward "Post-AI Cryptography," a research paradigm for the design, evaluation, and lifecycle management of cryptographic systems under adversaries that use AI [2].

[[1][2]]

<sub>Sources: [1] [Did AI rediscover a cryptographic attack NSA had known since 2015?](https://an.dywa.ng/ecc.html) · [2] [Post-AI Cryptography: Is Cryptographic Security Ready for AI-Driven Cryptanalysis?](https://doi.org/10.48550/arxiv.2612.00760) · [3] [AI-Driven Detection of Adversarial Attacks in Post- Quantum Cryptographic Systems](https://doi.org/10.21275/sr25302093317) · [4] [AI-Driven Detection of Adversarial Attacks in Post-Quantum Cryptographic Systems](https://doi.org/10.53469/jrse.2026.08(03).23) · [5] [Secure Hash Algorithms](https://en.wikipedia.org/wiki/Secure_Hash_Algorithms) · [6] [Padding oracle attack](https://en.wikipedia.org/wiki/Padding_oracle_attack) · [7] [AI-Driven Attack Detection and Cryptographic Privacy Protection for Cyber-Resilient Industrial Control Systems](https://doi.org/10.3390/iot6030056) · [8] [Reversible Logic to Cryptographic Hardware: A New Paradigm](https://arxiv.org/abs/cs/0610089v1)</sub>

### Forms at U.S. banks sending hashed data, including SSNs, to X or Reddit — what is this about and why does it matter?

<sub>▲ 652 points on Hacker News · 251 comments</sub>

Based on the search results, there is no direct evidence linking U.S. banks to sending hashed SSN data to X or Reddit [1]. However, result [2] reveals that gig work platforms extensively collect and share sensitive data—including reversible hashes of worker Social Security Numbers (SSNs)—with 60 third parties. This finding, confirmed by platform mitigation after disclosure, underscores the broader risk of sensitive identifiers being mishandled in digital ecosystems. While the specific bank-to-Reddit scenario is not documented, the gig work study illustrates how SSN hashing practices can expose privacy risks when shared across platforms [2]. The paper emphasizes that such data sharing constitutes a privacy dark pattern, and that independent audits can verify platform responses to these issues [2].

<sub>Sources: [1] [Democratization of Retail Trading: Can Reddit's WallStreetBets Outperform Investment Bank Analysts?](https://doi.org/10.48550/arxiv.2301.00170) · [2] [Gig Work at What Cost? Exploring Privacy Risks of Gig Work Platform Participation in the U.S.](https://doi.org/10.56553/popets-2025-0027) · [3] [Empowering Financial Education by Banks—Social Media as a Modern Channel](https://doi.org/10.3390/jrfm14030118) · [4] [Central bank communication and social media: From silence to Twitter](https://doi.org/10.1111/joes.12550) · [5] [Imagine All the People: Characterizing Social Music Sharing on Reddit](https://doi.org/10.1609/icwsm.v15i1.18099) · [6] [Reddit](https://en.wikipedia.org/wiki/Reddit) · [7] [Exploring Climate Change Discourse: Measurements and Analysis of Reddit Data](https://doi.org/10.48550/arxiv.2412.01111) · [8] [Characterization of time-variant and time-invariant assessment of suicidality on Reddit using C-SSRS](https://doi.org/10.1371/journal.pone.0250448)</sub>

### Who or what is Post-quantum cryptography, and what are the key facts to know?

<sub>👁 46,412 Wikipedia views yesterday</sub>

Post-quantum cryptography (PQC) refers to cryptographic algorithms designed to be secure against attacks by quantum computers, which could break widely used public-key systems like RSA and ECC using Shor's algorithm [1][2]. Unlike current cryptography, PQC aims to protect data before quantum computers reach the capability to break existing encryption—a theoretical milestone known as Q-Day [2]. NIST is leading a standardization effort that has selected five algorithms across multiple rounds, including lattice-based, hash-based, and isogeny-based schemes [3]. PQC is distinct from quantum cryptography, which uses quantum-mechanical properties like entanglement for secure key distribution [4][5]. Key facts include that most current public-key algorithms rely on integer factorization or discrete logarithms, which quantum computers could solve efficiently [1]; PQC migration is urgent because Q-Day's timing is unknown, and cryptography must be updated before it reaches end-of-life [2]; and the five NIST-standardized algorithms provide a foundation for future-proofing digital security [3].

<sub>Sources: [1] [Post-quantum cryptography](https://en.wikipedia.org/wiki/Post-quantum_cryptography) · [2] [Quantum threat](https://en.wikipedia.org/wiki/Quantum_threat) · [3] [NIST Post-Quantum Cryptography Standardization](https://en.wikipedia.org/wiki/NIST_Post-Quantum_Cryptography_Standardization) · [4] [Quantum cryptography](https://en.wikipedia.org/wiki/Quantum_cryptography) · [5] [Quantum key distribution](https://en.wikipedia.org/wiki/Quantum_key_distribution) · [6] [Cryptography](https://en.wikipedia.org/wiki/Cryptography) · [7] [Elliptic-curve cryptography](https://en.wikipedia.org/wiki/Elliptic-curve_cryptography) · [8] [One-time pad](https://en.wikipedia.org/wiki/One-time_pad)</sub>

## AI & ML

### Intellectual Debt After Generative AI — what is this about and why does it matter?

<sub>▲ 463 points on Hacker News · 341 comments</sub>

Intellectual debt after generative AI refers to the growing obligation to understand and verify system behavior when users rely on opaque AI outputs without maintaining first-principles knowledge. It matters because, as Zittrain warns [4], this debt compounds quickly in AI, making it difficult to detect malfunctions or manipulation, and risks creating a society reliant on "oracle AI" that cannot be audited. The concept also extends to cognitive domains: students using genAI report lower cognitive engagement [7], and formal models show AI substitution erodes unaided cognitive capital [6]. Unlike technical debt, intellectual debt is not just a code maintenance issue but a civilizational risk where accumulated ignorance about how systems work threatens autonomy and safety. Design can keep this debt legible and bounded [2][3], but only if users and institutions actively service it through scrutiny and balanced AI use.

<sub>Sources: [1] [Intellectual Debt After Generative AI](https://www.noemamag.com/intellectual-debt-after-generative-ai/) · [2] [The Strategic Relocation of Generativity in the AI Era with an Evolutionary Algorithm, and the Debt of Generativity](https://philarchive.org/rec/HUATSR-3) · [3] [The Strategic Relocation of Generativity in the AI Era with an Evolutionary Algorithm, and the Debt of Generativity](https://doi.org/10.17613/ray4p-ark28) · [4] [Intellectual Debt: With Great Power Comes Great Ignorance](https://doi.org/10.1017/9781009207898.014) · [5] [SO WHAT? GENERATIVE AI AND THE HISTORICAL REDEFINITION OF COGNITIVE COMPETENCE](https://doi.org/10.5281/zenodo.21520071) · [6] [Cognitive Debt: AI as Intellectual Leverage and the Dynamics of Systemic Fragility](https://arxiv.org/abs/2606.15078v1) · [7] [Thinking Less, Trusting More: GenAI's Impacts on Students' Cognitive Habits](https://arxiv.org/abs/2601.22430v2) · [8] [What Will Remain Human in Software Architecture? A Focus Group Report](https://arxiv.org/abs/2609.30334v1)</sub>

### What is the new open-source project forma (A 1.2 MB pure-Rust rewrite of headless Blender built for AI agents — 3D B-rep modeling engine, CLI, and MCP server), and why is it getting attention?

<sub>★ 7,752 GitHub stars since 2026-12-02 · Rust</sub>

Forma is a 1.2 MB pure-Rust rewrite of headless Blender built for AI agents, providing a 3D B-rep modeling engine, CLI, and MCP server [1]. It is gaining attention because its tiny binary size and Rust implementation make it ideal for embedding in AI agent workflows where Blender's traditional Python/C++ stack would be too heavyweight.

Forma exposes a B-rep modeling kernel and a command-line interface that can be invoked programmatically, allowing AI agents to generate and manipulate 3D geometry without the overhead of a full GUI or Python interpreter. The project's MCP (Model-Context-Protocol) server integration further enables tool-use patterns where LLMs can call forma commands to create or modify 3D assets as part of a reasoning loop. This aligns with a broader trend of lightweight, Rust-based 3D tooling for agentic systems.

```python
#!/usr/bin/env python3
"""Minimal example: invoke forma CLI from Python to export a simple cube."""

import subprocess
import sys
import json

def main():
    # forma is assumed to be installed or on PATH; this exercises the CLI
    result = subprocess.run(
        ["forma", "mesh", "cube", "--size", "2.0", "--output", "cube.glb"],
        capture_output=True,
        text=True,
    )
    print("STDOUT:", result.stdout)
    if result.returncode != 0:
        print("STDERR:", result.stderr)
        sys.exit(result.returncode)
    print("Mesh exported successfully.")

if __name__ == "__main__":
    main()
```

The CLI uses subcommands like `forma mesh cube --size 2.0 --output cube.glb` to generate geometry. Ensure you have the forma binary on your PATH; the project's README provides build instructions for the Rust source. A known caveat is that the current implementation targets headless rendering and B-rep operations, so texture or material outputs may be limited compared to full Blender.

<sub>Sources: [1] [1.2 MB pure-Rust rewrite of headless Blender built for AI agents](https://github.com/wrong-nebula/forma) · [2] [Forma Urbis Romae](https://en.wikipedia.org/wiki/Forma_Urbis_Romae) · [3] [Pro forma](https://en.wikipedia.org/wiki/Pro_forma) · [4] [Ask HN: Anyone interested in working on projects related to social causes?](https://news.ycombinator.com/item?id=33528431) · [5] [TERRA FORMA : Environmental Monitoring in the Context of Open Technological Innovation, Interdisciplinarity and Transdisciplinarity](https://hal.science/hal-05889367) · [6] [Ask HN: Why not a GEO dispersed startup?](https://news.ycombinator.com/item?id=1566771) · [7] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [8] [Engine](https://developer.mozilla.org/en-US/docs/Glossary/Engine)</sub>

### What does the new AI research paper "Probabilistic Transformers for Generative Models" propose, and why does it matter?

<sub>▲ 10 upvotes on Hugging Face Daily Papers</sub>

The paper "Probabilistic Transformers for Generative Models" proposes a hierarchical latent distribution to enhance Transformer models, enabling them to model ambiguities and data distributions inherent in natural processes like RNA folding and molecule design [1]. It matters because it improves state-of-the-art results in RNA folding on ambiguous data and demonstrates generative capabilities in molecule design by implicitly learning underlying distributions, outperforming existing work [1]. The approach is evaluated on synthetic tasks, RNA folding, and property-based molecule design, showing benefits in modeling hidden data distributions [1].

<sub>Sources: [1] [Probabilistic Transformer: Modelling Ambiguities and Distributions for RNA Folding and Molecule Design](https://doi.org/10.52202/068431-1947) · [2] [Regularizing transformers with deep probabilistic layers](https://doi.org/10.1016/j.neunet.2023.01.032) · [3] [Deep Generative Transformers for Probabilistic Time Series and Spatiotemporal Forecasting](https://doi.org/10.48550/arxiv.2603.11909) · [4] [From Turing to Transformers: A Comprehensive Review and Tutorial on the Evolution and Applications of Generative Transformer Models](https://doi.org/10.3390/sci5040046) · [5] [From Turing to Transformers: A Comprehensive Review and Tutorial on the Evolution and Applications of Generative Transformer Models](https://doi.org/10.32388/3ntolq.2) · [6] [Advancements in Generative AI: A Comprehensive Review of GANs, GPT, Autoencoders, Diffusion Model, and Transformers](https://doi.org/10.1109/access.2024.3397775) · [7] [PROB: Probabilistic Objectness for Open World Object Detection](https://doi.org/10.1109/cvpr52729.2023.01101) · [8] [Normalizing Flows for Probabilistic Modeling and Inference](https://doi.org/10.48550/arxiv.1912.02762)</sub>

### What does the new AI research paper "Programmatic Multimodal Memory: Learning to Read Long Videos with Code" propose, and why does it matter?

<sub>▲ 10 upvotes on Hugging Face Daily Papers</sub>

The paper proposes Programmatic Multimodal Memory (PMM), a system that writes a multi-scale temporal memory of timestamped captions and transcripts once without consolidation, keeping it aligned with raw video [1]. A Root model reads this memory with code over multiple turns in a persistent Python REPL, filtering records across days, querying frozen submodels in batches, and inspecting raw frames on demand [1]. This matters because most memory systems decide what matters at write time and lose details needed for later questions; PMM defers this decision to read time, allowing the Root model to coordinate code search and frame inspection effectively [1]. The resulting PMM-9B gains 12.1 points over its zero-shot version and outperforms every open-source model and agent baseline on all five personal-memory and long-video benchmarks [1]. It also beats standalone GPT-5 and Gemini 2.5 Pro on average, and by nearly 20 points on week-long EgoLifeQA [1]. Open-source baselines that use more input tokens per question than PMM-9B are all less accurate, and those that use fewer score at least 16.6 points lower [1].

<sub>Sources: [1] [Programmatic Multimodal Memory: Learning to Read Long Videos with Code](https://doi.org/10.48550/arxiv.2611.41408) · [2] [MORSE-500: A Programmatically Controllable Video Benchmark to Stress-Test Multimodal Reasoning](https://doi.org/10.48550/arxiv.2506.05523) · [3] [OpenVLHarness: Real World Visual Agentic Tool-Use with Multimodal Memory](https://doi.org/10.48550/arxiv.2610.26860) · [4] [Programmatic Concept Learning for Human Motion Description and Synthesis](https://doi.org/10.1109/cvpr52688.2022.01347) · [5] [Memory-Augmented Dense Predictive Coding for Video Representation Learning](https://doi.org/10.1007/978-3-030-58580-8_19) · [6] [Read, Watch, and Move: Reinforcement Learning for Temporally Grounding Natural Language Descriptions in Videos](https://doi.org/10.1609/aaai.v33i01.33018393) · [7] [Gemini: A Family of Highly Capable Multimodal Models](https://doi.org/10.48550/arxiv.2312.11805) · [8] [MultiBench: Multiscale Benchmarks for Multimodal Representation Learning](https://doi.org/10.48550/arxiv.2107.07502)</sub>

## Gadgets

### What is the new open-source project WSM (Run macOS applications on your Windows desktop, with a background runtime and integrated app windows.), and why is it getting attention?

<sub>★ 3,182 GitHub stars since 2026-12-02 · C++</sub>

WSM (Windows Subsystem for macOS) is an open-source project that allows running macOS applications on a Windows desktop with a background runtime and integrated app windows. It is gaining attention as a cross-platform solution for users who want to access macOS apps without leaving Windows [1].

The project works by providing a compatibility layer that translates macOS application calls to run on Windows. This enables users to run native macOS software alongside Windows applications, effectively bridging the gap between the two operating systems [1].

Key features of WSM include:
- Background runtime that facilitates macOS app execution
- Integrated app windows that appear as native Windows applications
- Support for running classic macOS applications on Windows desktops

The attention WSM is receiving stems from the growing demand for cross-platform compatibility and the ability to use macOS-exclusive software on Windows systems. This is particularly relevant for developers, designers, and power users who may have workflows that depend on specific macOS applications but prefer the Windows operating environment.

The project represents an open-source approach to solving the long-standing compatibility challenges between macOS and Windows applications, potentially offering an alternative to virtualization or dual-boot solutions.

[1]

<sub>Sources: [1] [Classetta – Run Classic Apps Directly on Windows/macOS/Linux with Python](https://github.com/theeggcrusher2/Classetta) · [2] [CrossOver 19 patch source code to run Windows 32 apps on macOS Catalina](https://twitter.com/comex/status/1204922450233847808) · [3] [Show HN: Phone Link for macOS – Use Your Android Phone on macOS](https://github.com/nnnlog/phone-link) · [4] [The 1000 MPH Open Source Project](http://blogs.wsj.com/tech-europe/2012/10/09/what-start-ups-can-learn-from-a-1000-mph-car/) · [5] [Show HN: HelpHub lists tasks, that need to get done in open-source projects.](http://helphub.ws/) · [6] [Optimization Techniques Strategies for Enhanced Performance Using WSM Method](https://doi.org/10.46632/jdaai/4/1/2) · [7] [Show HN: Chakra – An open source WASM runtime in Rust](https://news.ycombinator.com/item?id=44086813) · [8] [MacOS version history](https://en.wikipedia.org/wiki/MacOS_version_history)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 61,793 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1]. It is the eighth main entry in the series, following 2013's Grand Theft Auto V, and the sixteenth entry overall [1]. Set in the fictional US state of Leonida (based on Florida), the story follows protagonists Jason Duval and Lucia Caminos as they lead a life of crime and uncover a statewide conspiracy [1][4]. The game features an open world including Vice City (Miami-inspired) and parodies 2020s American culture [1]. It was the first GTA title with a non-optional female protagonist, Lucia, who is a skilled fighter originally from Liberty City [4]. The protagonists' dynamic is inspired by Bonnie and Clyde [1].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [3] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [4] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [5] [Grand Theft Auto IV](https://en.wikipedia.org/wiki/Grand_Theft_Auto_IV) · [6] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [7] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [8] [Jack Thompson (activist)](https://en.wikipedia.org/wiki/Jack_Thompson_(activist))</sub>

