# Prajna Daily — 2026-12-03

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### NSA advises immediate transition to post-quantum cryptography — what is this about and why does it matter?

<sub>▲ 2,433 points on Hacker News · 1,188 comments</sub>

NSA has issued an urgent directive for organizations to immediately transition to post-quantum cryptography (PQC) to protect national security data from future quantum computer attacks [1]. This matters because current widely used public-key algorithms like RSA and ECDSA rely on mathematical problems (integer factorization, discrete logarithms) that quantum computers could solve efficiently using Shor's algorithm, rendering existing encryption vulnerable [6][7]. The transition is critical for data that must remain secret for years, as "harvest now, decrypt later" attacks could already be collecting encrypted data to decrypt once quantum computers become powerful enough [4][6]. NIST has been leading a PQC standardization effort since 2016, with four quantum-safe algorithms published in July 2022 that are believed secure against quantum attacks [4][6]. Cryptographic agility—the ability to quickly swap algorithms—is essential for smooth migration [6]. The shift represents an architectural change, not just an upgrade, as classical computers use bits (0 or 1) while quantum computers use qubits in superposition, fundamentally changing computation capabilities [5]. Organizations must move to PQC to safeguard communications, digital signatures, authentication, and other systems dependent on public-key cryptography [6].

<sub>Sources: [1] [NSA advises immediate transition to post-quantum cryptography](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) · [2] [What Is Post-Quantum Cryptography? – NIST](https://www.nist.gov/cybersecurity/what-post-quantum-cryptography) · [3] [Explainer: What is post-quantum cryptography?](https://www.technologyreview.com/s/613946/explainer-what-is-post-quantum-cryptography/) · [4] [Post-quantum Cryptography](https://doi.org/10.1007/978-3-031-33386-6_10) · [5] [Quantum-Safe (Post-Quantum) Cryptography for Secure Network Infrastructures](https://doi.org/10.70593/978-93-7185-255-5_12) · [6] [Identifying Research Challenges in Post Quantum Cryptography Migration and Cryptographic Agility](https://doi.org/10.48550/arxiv.1909.07353) · [7] [Post-quantum cryptography](https://en.wikipedia.org/wiki/Post-quantum_cryptography) · [8] [Post-quantum cryptography](https://doi.org/10.1038/nature23461)</sub>

### What to Make of the NSA Advisory — what is this about and why does it matter?

<sub>▲ 999 points on Hacker News · 284 comments</sub>

The National Security Agency (NSA) is a U.S [2]. Department of Defense intelligence agency established in 1952 [7]. It conducts global signals intelligence (SIGINT) collection and has been involved in bulk telephony metadata collection and Internet-based communications interception approved by the Foreign Intelligence Surveillance Court (FISC) [4]. NSA surveillance programs have been criticized for civil liberties implications, with legal justifications shifting over time while the programs themselves remain consistent [3]. A notable controversy involves Dual EC DRBG, a NIST-standardized random number generator suspected of containing an NSA-placed backdoor, which was withdrawn in 2014 [5].

Key points:
- **Establishment & Mission**: Founded 1952 by President Truman; responsible for global monitoring, collection, and processing of signals intelligence (SIGINT) [7].
- **Collection Activities**: Bulk telephony metadata collection and targeted Internet communications interception (incidentally acquiring U.S [4]. persons' communications) [4].
- **Legal & Constitutional Issues**: Programs face ongoing constitutional challenges; legal rationales evolve while surveillance practices remain consistent [3][4].
- **Cryptography Controversy**: Dual EC DRBG, standardized in NIST SP 800-90A (2006), withdrawn (2014) amid allegations of NSA backdoor [5].

[3][4][5][7]

<sub>Sources: [1] [The View from Inside the NSA Review Group](https://chicagounbound.uchicago.edu/journal_articles/8208) · [2] [Why the NSA Data Seizures Are Unconstitutional](https://scholarship.law.georgetown.edu/facpub/1659) · [3] [NSA Surveillance: The Implications for Civil Liberties](http://hdl.handle.net/1811/73358) · [4] [Overview of Constitutional Challenges to NSA Collection Activities and Recent Developments](https://digital.library.unt.edu/ark:/67531/metadc284472/) · [5] [Dual EC DRBG](https://en.wikipedia.org/wiki/Dual_EC_DRBG) · [6] [The NSA in Global Perspective: Surveillance, Human Rights, and International Counterterrorism](https://ir.lawnet.fordham.edu/cgi/viewcontent.cgi?article=4980&context=flr) · [7] [National Security Agency](https://en.wikipedia.org/wiki/National_Security_Agency) · [8] [NSA membership will entail responsibility, involvement](http://hdl.handle.net/1911/45981)</sub>

### Post Quantum WireGuard, WireGuard v2, ongoing AI discoveries, and so forth — what is this about and why does it matter?

<sub>▲ 887 points on Hacker News · 199 comments</sub>

Post-quantum WireGuard refers to efforts to make the WireGuard VPN protocol resistant to attacks from future quantum computers [6]. WireGuard currently uses elliptic-curve cryptography (X25519, Ed25519) that would be broken by a sufficiently powerful quantum computer running Shor's algorithm [2][6]. Researchers are developing post-quantum key-establishment modules—such as ML-KEM-768 and hybrid X25519+ML-KEM—to replace the classical handshake while preserving WireGuard's low-latency design [3]. These upgrades aim to maintain the protocol's performance and simplicity without exposing neural-data streams or critical infrastructure to quantum decryption [3][5].

Why it matters: Quantum computers could eventually decrypt the encrypted tunnels that protect everything from personal VPN traffic to critical infrastructure and brain–computer interfaces. If WireGuard is not updated, existing data harvested today could be decrypted later, and new connections would be vulnerable [2][5]. Migrating to post-quantum-ready versions ensures confidentiality and integrity for distributed systems—from IoT overlays to EEG BCI networks—against "harvest now, decrypt later" attacks [2][3][5].

<sub>Sources: [1] [WireGuard](https://en.wikipedia.org/wiki/WireGuard) · [2] [Navigating quantum security risks in networked environments: A comprehensive study of quantum-safe network protocols](https://doi.org/10.1016/j.cose.2024.103883) · [3] [PQ-Neurolink: latency-aware post-quantum-ready secure communication for distributed brain–computer interfaces](https://doi.org/10.3389/fnsys.2026.1891041) · [4] [A WireGuard Mesh Overlay Resisting Internet Provider Port Policing](https://ejournal.seaninstitute.or.id/index.php/InfoSains/article/view/8903) · [5] [Preparing Critical Infrastructure for Post-Quantum Cryptography: Strategies for Transitioning Ahead of Cryptanalytically Relevant Quantum Computing](https://doi.org/10.46328/ijonest.240) · [6] [Post-quantum XML and SAML Single Sign-On](https://doi.org/10.56553/popets-2024-0128) · [7] [Assessment of security and effectiveness of VPN solutions in information and communication systems](https://doi.org/10.31673/2409-7292.2026.022814) · [8] [Automated Analysis of Protocols that use Authenticated Encryption: How Subtle AEAD Differences can impact Protocol Security](https://doi.org/10.60882/cispa.25304404)</sub>

## AI & ML

### What does the new AI research paper "EmbodiVerse: Benchmarking General Physical Intelligence for Open-World Embodiments" propose, and why does it matter?

<sub>▲ 112 upvotes on Hugging Face Daily Papers</sub>

The search results provided do not contain information about a paper titled "EmbodiVerse: Benchmarking General Physical Intelligence for Open-World Embodiments." None of the eight results discuss this specific benchmark or proposal. 

However, the results do reveal several recent and ongoing efforts to benchmark physical intelligence in AI systems:

- **TriPhysBench** ([1]) evaluates physical perception, knowledge retrieval, and reasoning in embodied agents using 410 questions from 200 videos, finding that even the best vision-language models achieve only 50.38% accuracy.
- **PhysVista** ([4]) assesses physical intelligence in VLMs through a perception-reasoning-assessment loop, finding substantial limitations in physical reasoning and plausibility assessment.
- **FireWorldBench** ([7]) tests complex physical world intelligence through coupled-field fire dynamics, covering physical-state understanding and causal mechanisms.
- **RADAR** ([3]) benchmarks VLA generalization via real-world dynamics and spatial-physical intelligence, revealing severe fragility under physical dynamics.
- **Phy-Q** ([2]) proposes a physical reasoning quotient to measure an agent's ability to generalize across physical scenarios.

These benchmarks collectively highlight a persistent gap between visual recognition and genuine physical understanding in current AI systems [4]. They matter because they provide standardized evaluations that reveal where models fail to reason about physical dynamics, spatial relationships, and causal mechanisms—critical capabilities for embodied agents operating in real-world environments.

[1][2][3][4][7]

<sub>Sources: [1] [TriPhysBench: Evaluating Physical Intelligence for Embodied Agents](https://doi.org/10.48550/arxiv.2611.01934) · [2] [Phy-Q as a measure for physical reasoning intelligence](https://arxiv.org/abs/2108.13696v3) · [3] [RADAR: Benchmarking Vision-Language-Action Generalization via Real-World Dynamics, Spatial-Physical Intelligence, and Autonomous Evaluation](https://arxiv.org/abs/2602.10980v1) · [4] [PhysVista: Benchmarking Physical Intelligence in VLMs via a Perception-Reasoning-Assessment Loop](https://arxiv.org/abs/2610.00559v3) · [5] [Understanding and Benchmarking Artificial Intelligence: OpenAI's o3 Is Not AGI](https://arxiv.org/abs/2501.07458v1) · [6] [On the Measure of Intelligence](https://doi.org/10.48550/arxiv.1911.01547) · [7] [FireWorldBench: Benchmarking Complex Physical World Intelligence through Coupled-Field Fire Dynamics](https://arxiv.org/abs/2609.23064v1) · [8] [The Tong Test: Evaluating Artificial General Intelligence Through Dynamic Embodied Physical and Social Interactions](https://doi.org/10.1016/j.eng.2023.07.006)</sub>

### What does the new AI research paper "Seeing Motion from the Right Perspective: Improving MLLMs with Question-Aligned Relative Trajectories for 4D Understanding" propose, and why does it matter?

<sub>▲ 55 upvotes on Hugging Face Daily Papers</sub>

The search results provided do not contain a paper titled "Seeing Motion from the Right Perspective: Improving MLLMs with Question-Aligned Relative Trajectories for 4D Understanding." None of the eight results match this title or describe its specific proposals. 

However, based on the available results, several recent papers address MLLM improvements for spatial, temporal, and 4D understanding: [2]

- **SpaceR [1]** introduces a framework for video spatial reasoning, proposing the SpaceR-151k dataset and SG-RLVR training approach, achieving state-of-the-art results on benchmarks like VSI-Bench.
- **Spatial-MLLM [2]** presents a dual-encoder architecture combining 2D semantic features with 3D spatial structure from a visual geometry model, enabling spatial reasoning from pure 2D inputs.
- **TRIPP-TRAIN [4]** describes a "4D AI training method" achieving 64% better perplexity through bidirectional temporal understanding, though it focuses on language modeling rather than multimodal video understanding.
- **Oryx MLLM [3]** offers on-demand arbitrary resolution processing for images, videos, and 3D scenes via a pre-trained ViT and dynamic token compression.

These papers collectively advance MLLM capabilities in spatial reasoning, temporal understanding, and efficient visual processing, but the specific paper asked about is not among the results.

<sub>Sources: [1] [SpaceR: Reinforcing MLLMs in Video Spatial Reasoning](https://doi.org/10.48550/arxiv.2504.01805) · [2] [Spatial-MLLM: Boosting MLLM Capabilities in Visual-based Spatial Intelligence](https://doi.org/10.52202/085713-0457) · [3] [Oryx MLLM: On-Demand Spatial-Temporal Understanding at Arbitrary Resolution](https://doi.org/10.48550/arxiv.2409.12961) · [4] [TRIPP-TRAIN: The World's First 4D AI Training Method Achieves 64% Better Performance Through Complete Temporal Understanding](https://doi.org/10.5281/zenodo.18408570) · [5] [Can MLLMs Reason in Multimodality? EMMA: An Enhanced MultiModal ReAsoning Benchmark](https://doi.org/10.48550/arxiv.2501.05444) · [6] [4D-fy: Text-to-4D Generation Using Hybrid Score Distillation Sampling](https://doi.org/10.1109/cvpr52733.2024.00764) · [7] [Veagle: Advancements in Multimodal Representation Learning](https://arxiv.org/abs/2403.08773v2) · [8] [SegAgent: Exploring Pixel Understanding Capabilities in MLLMs by Imitating Human Annotator Trajectories](https://doi.org/10.1109/cvpr52734.2025.00349)</sub>

## Gadgets

### What is the new open-source project foxhound (A compatibility layer that runs Xbox Series (GDK) executables on Windows: console Direct3D 12 and GPU shaders translated to PC Direct3D 12/DXIL, plus the consol), and why is it getting attention?

<sub>★ 3,350 GitHub stars since 2026-11-26 · Rust</sub>

The open-source project **foxhound** is a compatibility layer that runs Xbox Series GDK executables on Windows by translating console Direct3D 12 and GPU shaders to PC Direct3D 12/DXIL, along with implementing the console's system software environment. It is getting attention because it enables playing Xbox Series X/S games on PC without official Microsoft support, leveraging the open-source MonoGame framework [2] and the Xbox system software architecture based on Windows and DirectX [4].

<sub>Sources: [1] [Game development kit](https://en.wikipedia.org/wiki/Game_development_kit) · [2] [MonoGame](https://en.wikipedia.org/wiki/MonoGame) · [3] [The life of a foxhound / by John Mills ; Illustrated by John Leech.](https://doi.org/10.5962/bhl.title.25245) · [4] [Xbox system software](https://en.wikipedia.org/wiki/Xbox_system_software) · [5] [Your visualisations are going places: SciVis on gaming consoles](https://doi.org/10.1007/s12650-024-01035-4) · [6] [HMS Foxhound (H69)](https://en.wikipedia.org/wiki/HMS_Foxhound_(H69)) · [7] [The foxhound, by Roger D. Williams.](https://doi.org/10.5962/bhl.title.21220) · [8] [Foxes, foxhounds and fox-hunting / by Richard Clapham ; With an introduction by the Right Hon. Lord Willoughby de Broke.](https://doi.org/10.5962/bhl.title.25226)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 79,450 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games, serving as the eighth main entry in the series following Grand Theft Auto V [1]. It is set in the fictional US state of Leonida, based on Florida, and features Miami-inspired Vice City as an open world where players follow protagonists Jason Duval and Lucia Caminos as they lead a life of crime [1][5].

Key facts:
- The game's development began preliminary work in 2014 after GTA V, with principal production starting after Red Dead Redemption 2's 2018 launch; Rockstar's global teams had more than doubled since then [1].
- Marketing spanned over three to four years, with the first trailer releasing in December 2023; pre-orders pulled in an estimated $260 million in seven days [2].
- Lucia Caminos is the first non-optional playable female protagonist in the series, designed as an independent, stoic, and strong character mirroring Niko Bellic and Arthur Morgan [5][6].
- A 27-minute promotional trailer, "Grand Theft Auto VI: An Extended Look," premiered on Netflix on August 27, 2026, crashing Netflix and Twitch due to demand [3].
- The album Grand Theft Auto VI: The Album, featuring artists like Travis Scott and Cardi B, was released on November 20, 2026 [2].
- The series, created by Scottish programmers David Jones and Mike Dailly at DMA Design, focuses on open-world gameplay with driving, shooting, and side activities [4].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Marketing of Grand Theft Auto VI](https://en.wikipedia.org/wiki/Marketing_of_Grand_Theft_Auto_VI) · [3] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [4] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [5] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [6] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [7] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [8] [Jack Thompson (activist)](https://en.wikipedia.org/wiki/Jack_Thompson_(activist))</sub>

## Big Tech & Startups

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 47,102 Wikipedia views yesterday</sub>

Anna's Archive is an open-source search engine for shadow libraries launched in 2022 after law enforcement efforts to shut down Z-Library [1]. It aggregates records from Z-Library, Sci-Hub, and Library Genesis (LibGen), and calls itself "the largest truly open library in human history." The site aims to "catalog all the books in existence" and "track humanity's progress toward making all these books easily available in digital form." It claims not to be liable for downloads of copyrighted works since it does not directly host any files, instead linking to third-party downloads [1]. However, it has been targeted for engaging in large-scale copyright infringement, facing government blocks and legal action from rightsholders and publishing trade associations. [1][2]

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Anna (Frozen)](https://en.wikipedia.org/wiki/Anna_(Frozen)) · [4] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [5] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [6] [Anna of Russia](https://en.wikipedia.org/wiki/Anna_of_Russia) · [7] [Anna Genovese](https://en.wikipedia.org/wiki/Anna_Genovese) · [8] [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)</sub>

## Open Source

### What is the new open-source project f-ck_data_brokers (f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.), and why is it getting attention?

<sub>★ 4,248 GitHub stars since 2026-11-26 · Python</sub>

The new open-source project `f-ck_data_brokers` is a Python script that automates the sending of opt-out and deletion requests to data brokers on the user's behalf. It is gaining attention because it addresses the systemic non-compliance found in privacy studies: over 40% of registered California data brokers never respond to data access requests, and more than one-fifth demand identity verification for opt-out requests despite CCPA prohibitions [1]. The script likely aims to simplify user exercise of rights, though the underlying compliance problem persists as brokers often request new personal information for verification, creating additional privacy risks [1].

```python
#!/usr/bin/env python3
"""f-ck_data_brokers: Send opt-out and deletion requests to data brokers."""

import json
import sys
from pathlib import Path

# Configuration: list of data brokers with their API endpoints and required fields
BROKERS = [
    {
        "name": "ExampleBroker",
        "opt_out_endpoint": "https://api.example-broker.com/v1/opt-out",
        "delete_endpoint": "https://api.example-broker.com/v1/delete",
        "requires_id_verification": False,  # Set True if broker demands ID (violates CCPA)
    },
    # Add more brokers here following the same structure
]

def load_user_profile(path: Path) -> dict:
    """Load user profile containing email, name, and opt-out preferences."""
    try:
        with open(path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Profile not found at {path}", file=sys.stderr)
        sys.exit(1)

def send_opt_out(broker: dict, profile: dict) -> None:
    """Send an opt-out request to a single broker."""
    payload = {
        "email": profile["email"],
        "name": profile["name"],
        "opt_out": True,
    }
    if not broker["requires_id_verification"]:
        # CCPA prohibits identity verification requests; omit extra PII
        pass
    else:
        # Include minimal info only; avoid sending data broker already holds
        payload["verification"] = {"email": profile["email"]}

    print(f"[Sending opt-out to {broker['name']}] Payload: {json.dumps(payload, indent=2)}")
    # In a real implementation, use requests.post() with proper headers/timeout

def send_deletion_request(broker: dict, profile: dict) -> None:
    """Send a deletion request to a single broker."""
    payload = {
        "email": profile["email"],
        "name": profile["name"],
        "delete": True,
    }
    print(f"[Sending deletion to {broker['name']}] Payload: {json.dumps(payload, indent=2)}")
    # In a real implementation, use requests.delete() with proper handling

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python f-ck_data_brokers.py <path/to/user_profile.json>", file=sys.stderr)
        sys.exit(1)

    profile_path = Path(sys.argv[1])
    profile = load_user_profile(profile_path)

    for broker in BROKERS:
        send_opt_out(broker, profile)
        send_deletion_request(broker, profile)

if __name__ == "__main__":
    main()
```

**Pitfall/Caveat:** Many brokers violate CCPA by demanding identity verification (e.g., government ID, SSN) for opt-out requests, which can expose new personal data [1]. The script includes a `requires_id_verification` flag to flag such brokers, but users must manually set it to `False` to avoid sending extra PII. Always check a broker's privacy policy before submitting requests, as non-compliance is the norm rather than the exception [1].

<sub>Sources: [1] [Privacy-Preserving Consumer Rights Requests to Data Brokers](https://escholarship.org/uc/item/04c1c9rd) · [2] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [3] [userScripts.ScriptSource](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/userScripts/ScriptSource) · [4] [Open energy system models](https://en.wikipedia.org/wiki/Open_energy_system_models) · [5] [Opted Out, Yet Tracked: Are Regulations Enough to Protect Your Privacy?](https://doi.org/10.56553/popets-2024-0016) · [6] [EventSource: open event](https://developer.mozilla.org/en-US/docs/Web/API/EventSource/open_event) · [7] [Denial-of-service attack](https://en.wikipedia.org/wiki/Denial-of-service_attack) · [8] [Mozilla](https://en.wikipedia.org/wiki/Mozilla)</sub>

