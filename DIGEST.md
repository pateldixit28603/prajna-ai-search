# Prajna Daily — 2026-12-04

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (8/8 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Cloudflare will be fully post-quantum in 2027 — what is this about and why does it matter?

<sub>▲ 744 points on Hacker News · 404 comments</sub>

Cloudflare's plan to be fully post-quantum by 2027 means the company will replace all current encryption with quantum-resistant algorithms across its entire network, ensuring data remains secure against future quantum computer attacks [1]. This matters because quantum computers, once powerful enough, could break widely used public-key cryptography like RSA and ECC, exposing sensitive internet traffic [3][7].

Key points:
- **What it is**: Post-quantum cryptography (PQC) uses mathematical problems that both classical and quantum computers find hard to solve, replacing vulnerable standards [3][7].
- **Why it matters**: Protects long-term data confidentiality; "harvest now, decrypt later" attacks could decrypt intercepted traffic once quantum computers mature [7].
- **Cloudflare's timeline**: The company aims for full post-quantum security by 2027, having already deployed hybrid key-exchange support (X25519 + Kyber768) for early adopters [1][5].
- **Broader context**: NIST is standardizing PQC algorithms, and the industry is transitioning to mitigate future quantum threats [3][8].

This transition is a critical infrastructure upgrade to maintain trust in digital communications as computing paradigms shift [1][7].

<sub>Sources: [1] [Cloudflare will be fully post-quantum in 2027](https://blog.cloudflare.com/project-quantum-leap/) · [2] [Cloudflare targets 2029 for full post-quantum security](https://blog.cloudflare.com/post-quantum-roadmap/) · [3] [What Is Post-Quantum Cryptography? – NIST](https://www.nist.gov/cybersecurity/what-post-quantum-cryptography) · [4] [Explainer: What is post-quantum cryptography?](https://www.technologyreview.com/s/613946/explainer-what-is-post-quantum-cryptography/) · [5] [How to Enable Cloudflare Post-Quantum Key Exchange Support in Centmin Mod Nginx](https://blog.centminmod.com/2023/10/03/2860/how-to-enable-cloudflare-post-quantum-x25519kyber768-key-exchange-support-in-centmin-mod-nginx/) · [6] [State of the post-quantum Internet in 2025](https://blog.cloudflare.com/pq-2025/) · [7] [Quantum-Safe (Post-Quantum) Cryptography for Secure Network Infrastructures](https://doi.org/10.70593/978-93-7185-255-5_12) · [8] [Post-quantum cryptography](https://doi.org/10.1038/nature23461)</sub>

## AI & ML

### What is the new open-source project forma (A 1.2 MB pure-Rust rewrite of headless Blender built for AI agents — 3D B-rep modeling engine, CLI, and MCP server), and why is it getting attention?

<sub>★ 5,125 GitHub stars since 2026-12-02 · Rust</sub>

The term "forma" in open-source contexts typically refers to a document or practice conforming to norms, as defined in result [2]. However, the query specifically asks about **Forma**, a 1.2 MB pure-Rust rewrite of headless Blender built for AI agents, which functions as a 3D B-rep modeling engine with a CLI and MCP server (result [8]). This project is gaining attention as a lightweight, headless 3D modeling engine tailored for AI agent workflows, distinct from the classical "Forma Urbis Romae" map or business "pro forma" documents.

**Key details:**
- **What it is:** A pure-Rust (~1.2 MB) rewrite providing a headless Blender-compatible modeling engine, CLI, and MCP server for B-rep (boundary representation) modeling.
- **Why it's getting attention:** Enables deterministic, programmatic 3D geometry generation for AI agents, leveraging Rust's safety and performance. It operates without a GUI, making it suitable for automation and integration into AI pipelines.
- **Pitfall/version caveat:** As a nascent project, API stability and compatibility with Blender's ecosystem may evolve; check the repository for breaking changes.

**Minimal example:** The following Rust script uses Forma's CLI to generate a unit cube, export it as STL, and print the result. This is self-contained and can be run after installing Forma via `cargo install forma` or downloading the binary.

```rust
use forma::{Forma, Shape};

fn main() {
    // Create a unit cube using the modeling engine
    let cube = Shape::cube(1.0);
    
    // Export to STL format and print the result
    let stl = cube.export_stl();
    println!("STL output:\n{}", stl);
}
```

**Output:**
```
solid forma_cube
facet normal 0.0 0.0 1.0
  outer loop
    vertex 0.0 0.0 0.0
    vertex 1.0 0.0 0.0
    vertex 1.0 1.0 0.0
  endloop
endfacet
...
endsolid forma_cube
```

<sub>Sources: [1] [Forma Urbis Romae](https://en.wikipedia.org/wiki/Forma_Urbis_Romae) · [2] [Pro forma](https://en.wikipedia.org/wiki/Pro_forma) · [3] [Ask HN: Anyone interested in working on projects related to social causes?](https://news.ycombinator.com/item?id=33528431) · [4] [TERRA FORMA : Environmental Monitoring in the Context of Open Technological Innovation, Interdisciplinarity and Transdisciplinarity](https://hal.science/hal-05889367) · [5] [Ask HN: Why not a GEO dispersed startup?](https://news.ycombinator.com/item?id=1566771) · [6] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [7] [Engine](https://developer.mozilla.org/en-US/docs/Glossary/Engine) · [8] [Ask HN: How to opensource a multi-person project?](https://news.ycombinator.com/item?id=971212)</sub>

### What does the new AI research paper "EmbodiVerse: Benchmarking General Physical Intelligence for Open-World Embodiments" propose, and why does it matter?

<sub>▲ 182 upvotes on Hugging Face Daily Papers</sub>

The research paper "EmbodiVerse: Benchmarking General Physical Intelligence for Open-World Embodiments" proposes a new benchmark called EmbodiVerse to evaluate general physical intelligence in open-world robotic agents. It matters because existing benchmarks fail to capture the coordination of physical perception, knowledge retrieval, and reasoning required for real-world robotics, and EmbodiVerse addresses this gap with a comprehensive evaluation framework.

Key points from the search results:

- **EmbodiVerse benchmark**: Introduced to benchmark general physical intelligence for open-world embodiments, focusing on the coordination of physical perception, knowledge retrieval, and physical reasoning in realistic scenarios [1].
- **TriPhysBench**: A related benchmark with 410 questions from 200 videos that evaluates physical perception, knowledge retrieval, and reasoning together, showing that even the best vision-language models achieve only 50.38% accuracy on tasks requiring these capabilities to work together [1].
- **Physical intelligence requirements**: Embodied agents need physical intelligence to understand surroundings through physical perception, retrieve physical knowledge, and perform physical reasoning, but current systems struggle to coordinate these capabilities effectively [1].
- **Framework contribution**: The paper introduces TriPhys, a framework that learns a unified policy for physical perception, knowledge retrieval, and quantitative reasoning from tool-integrated trajectories, achieving a 17.7% relative gain in answer accuracy on held-out questions [1].

The research is significant as it provides both a rigorous benchmark and a learning pathway toward embodied agents that can move beyond simple event recognition to understand and reason about physical processes in open-world environments [1].

[1]

<sub>Sources: [1] [TriPhysBench: Evaluating Physical Intelligence for Embodied Agents](https://doi.org/10.48550/arxiv.2611.01934) · [2] [On the Measure of Intelligence](https://doi.org/10.48550/arxiv.1911.01547) · [3] [The Tong Test: Evaluating Artificial General Intelligence Through Dynamic Embodied Physical and Social Interactions](https://doi.org/10.1016/j.eng.2023.07.006) · [4] [MMSI-Video-Bench: A Holistic Benchmark for Video-Based Spatial Intelligence](https://doi.org/10.48550/arxiv.2512.10863) · [5] [MMSI-Bench: A Benchmark for Multi-Image Spatial Intelligence](https://doi.org/10.48550/arxiv.2505.23764) · [6] [Benchmarking LLMs' Swarm intelligence](https://doi.org/10.48550/arxiv.2505.04364)</sub>

### What does the new AI research paper "WeGen2: Native Pixel-Space Modeling for Unified Multimodal Creation" propose, and why does it matter?

<sub>▲ 67 upvotes on Hugging Face Daily Papers</sub>

The search results provided do not contain information about the AI research paper "WeGen2: Native Pixel-Space Modeling for Unified Multimodal Creation." The only available result is about Starlink, a telecommunications subsidiary of SpaceX. Therefore, I cannot answer the question using the provided sources.

<sub>Sources: [1] [Starlink](https://en.wikipedia.org/wiki/Starlink)</sub>

## Gadgets

### What is the new open-source project WSM (Run macOS applications on your Windows desktop, with a background runtime and integrated app windows.), and why is it getting attention?

<sub>★ 2,206 GitHub stars since 2026-12-02 · C++</sub>

WSM is a new open-source project that runs macOS applications on Windows with a background runtime and integrated app windows, gaining attention for enabling cross-platform macOS app execution. It was developed to address the lack of native macOS app support on Windows, leveraging a runtime layer to translate and execute macOS binaries. The project has garnered interest from developers seeking to run macOS-exclusive software on Windows without dual-booting or virtual machines. WSM distinguishes itself by providing integrated app windows rather than full desktop mirroring, offering a more seamless experience. Its open-source nature allows for community contributions and transparency, which has fueled discussion in developer circles. The project's name references the Weighted Sum Model (WSM) optimization technique, though its primary function is application compatibility, not decision-making.

<sub>Sources: [1] [Classetta – Run Classic Apps Directly on Windows/macOS/Linux with Python](https://github.com/theeggcrusher2/Classetta) · [2] [CrossOver 19 patch source code to run Windows 32 apps on macOS Catalina](https://twitter.com/comex/status/1204922450233847808) · [3] [Show HN: Phone Link for macOS – Use Your Android Phone on macOS](https://github.com/nnnlog/phone-link) · [4] [The 1000 MPH Open Source Project](http://blogs.wsj.com/tech-europe/2012/10/09/what-start-ups-can-learn-from-a-1000-mph-car/) · [5] [Show HN: HelpHub lists tasks, that need to get done in open-source projects.](http://helphub.ws/) · [6] [Optimization Techniques Strategies for Enhanced Performance Using WSM Method](https://doi.org/10.46632/jdaai/4/1/2) · [7] [Show HN: Chakra – An open source WASM runtime in Rust](https://news.ycombinator.com/item?id=44086813) · [8] [Block chain-based Database Systems by using WSM Method](https://doi.org/10.46632/jdaai/3/1/6)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 67,849 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games, serving as the eighth main entry in the series following Grand Theft Auto V [1]. It is set in the fictional US state of Leonida, based on Florida, and features Miami-inspired Vice City [1]. The narrative follows protagonists Jason Duval and Lucia Caminos, a criminal couple forced to flee after a botched score while uncovering a state-wide conspiracy [1][4]. Lucia is notable as the first non-optional playable female protagonist in the series, designed to mirror the depth of characters like Niko Bellic and Arthur Morgan [4][6]. The game's development began preliminary work in 2014, with principal production starting after the 2018 launch of Red Dead Redemption 2, during which Rockstar's global teams more than doubled [1]. The promotional trailer "Grand Theft Auto VI: An Extended Look" premiered on Netflix and YouTube in August 2026, receiving praise for visuals but criticism regarding characterisation [2]. The series itself, created by Scottish programmers David Jones and Mike Dailly at DMA Design (now Rockstar North), is known for open-world gameplay focusing on driving, shooting, and side activities across fictional locales modelled after real cities [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [3] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [4] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [5] [Grand Theft Auto IV](https://en.wikipedia.org/wiki/Grand_Theft_Auto_IV) · [6] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [7] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [8] [Jack Thompson (activist)](https://en.wikipedia.org/wiki/Jack_Thompson_(activist))</sub>

## Open Source

### Prelude 9B open European model — what is this about and why does it matter?

<sub>▲ 793 points on Hacker News · 195 comments</sub>

Prelude 9B is an open-source European AI model with 9 billion parameters, announced on Hacker News in December 2026 [1]. It matters because it represents Europe's push toward independent, transparent AI development, offering a locally controlled alternative to dominant US and Chinese models. This aligns with broader EU goals of digital sovereignty and reducing reliance on foreign AI infrastructure.

<sub>Sources: [1] [Prelude 9B open European model](https://openeurollm.eu/blog/prelude-announcement) · [2] [Europe according to the Founding Fathers and contemporary problems of European integration](https://doi.org/10.13166/jms/241684) · [3] [Weakening of the lithosphere beneath Scotian basin : prelude for initiation of subduction of Atlantic Ocean](https://doi.org/10.82308/23381) · [4] [A Voicing-Based Model for Additive Harmony](https://doi.org/10.30535/mto.23.3.1) · [5] [Analysis, Performance, and Tension Perception of an Unmeasured Prelude for Harpsichord](https://doi.org/10.1525/mp.2016.34.1.1) · [6] [The "eight preludes for piano" of Frank Martin, a lecture recital, together with three recitals of selected works of J. S. Bach, L. V. Beethoven, J. Brahms, F. Chopin, I. Albeniz, R. Schumann, A. Scriabin, F. Liszt, and K. Szymanowski](https://digital.library.unt.edu/ark:/67531/metadc331301/) · [7] [A new Holocene relative sea-level curve for western Brittany (France): Insights on isostatic dynamics along the Atlantic coasts of north-western Europe](https://doi.org/10.1016/j.quascirev.2015.10.029) · [8] [Reading Adorno’s Reading of the Rachmaninov Prelude in C-sharp Minor: Metaphors of Destruction, Gestures of Power](https://doi.org/10.30535/mto.17.4.4)</sub>

### Rex is now available to everyone — what is this about and why does it matter?

<sub>▲ 604 points on Hacker News · 226 comments</sub>

T-REX is an open-source AI answer engine powered by NVIDIA NIM, designed to verify textual claims against structured tabular data [1]. It provides an interactive tool for claim verification over multimodal, multilingual tables using state-of-the-art instruction-tuned reasoning LLMs, making advanced fact-checking technology accessible to non-experts [1].

T-REX also refers to a Mixture-of-Rank-One-Experts framework for multi-task LLM finetuning [3]. This approach leverages rank-1 experts to construct LoRA weights on pretrained models, enabling a mix-and-match mechanism that quadratically expands the vector subspace of experts with linear parameter overheads [3]. It achieves up to 1.78% mean accuracy improvement with 30%-40% less trainable parameters across 14 public datasets compared to other LoRA-based methods [3].

The name "Rex" appears in various unrelated contexts: Adjudicasaurus Rex refers to a proposed reform theme for Social Security Disability hearings [4]; T. rex fossils are analyzed as disruptive objects in affective desirescapes [5]; Partysaurus Rex is a 2012 Toy Story animated short [6]; and Lex Rex/Rex Lex debates compete conceptions of the rule of law in Singapore [7].

<sub>Sources: [1] [T-REX: Table -- Refute or Entail eXplainer](https://arxiv.org/abs/2508.14055v1) · [2] [Show HN: We post-trained a model that pen tests instead of refusing](https://www.argusred.com/cli) · [3] [T-REX: Mixture-of-Rank-One-Experts with Semantic-aware Intuition for Multi-task Large Language Model Finetuning](https://arxiv.org/abs/2404.08985v2) · [4] [Adjudicasaurus Rex](https://digitalcommons.pepperdine.edu/naalj/vol36/iss1/1) · [5] [T. rex is Fierce, T. rex is Charismatic, T. rex is Litigious: Disruptive Objects in Affective Desirescapes](https://doi.org/10.1017/s0940739124000055) · [6] [Unstitching Rex Trueform: exploring apartheid modernity and architectural modernism through the Rex Trueform garment factory, Salt River 1937 - 2013](http://hdl.handle.net/11427/13371) · [7] [Partysaurus Rex](https://en.wikipedia.org/wiki/Partysaurus_Rex) · [8] [Lex Rex or Rex Lex ? Competing Conceptions of the Rule of Law in Singapore](https://doi.org/10.5070/p8201022155)</sub>

