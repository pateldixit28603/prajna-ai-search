# Prajna Daily — 2026-12-03

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### NSA advises immediate transition to post-quantum cryptography — what is this about and why does it matter?

<sub>▲ 1,732 points on Hacker News · 897 comments</sub>

NSA advises immediate transition to post-quantum cryptography [1] to protect national security data from future quantum computer attacks. This directive matters because current public-key systems like RSA and ECDSA rely on mathematical problems that quantum computers could solve efficiently using Shor's algorithm, rendering them insecure [5][6].

The transition is urgent because adversaries may already be harvesting encrypted data today to decrypt later—a "harvest now, decrypt later" strategy [4][8]. Once quantum computers reach sufficient power (Q-Day), today's encrypted communications, financial transactions, and government secrets could be exposed [8]. NIST has been leading a standardization effort since 2016, publishing four quantum-resistant algorithms in July 2022 [4]. Migration is critical for data requiring long-term confidentiality, and systems must become crypto-agile to support hybrid or future algorithms [4][5]. Failure to transition before quantum computers become practical will jeopardize the security of widely deployed communication protocols, digital signing mechanisms, and authentication frameworks [5].

<sub>Sources: [1] [NSA advises immediate transition to post-quantum cryptography](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) · [2] [What Is Post-Quantum Cryptography? – NIST](https://www.nist.gov/cybersecurity/what-post-quantum-cryptography) · [3] [Explainer: What is post-quantum cryptography?](https://www.technologyreview.com/s/613946/explainer-what-is-post-quantum-cryptography/) · [4] [Post-quantum Cryptography](https://doi.org/10.1007/978-3-031-33386-6_10) · [5] [Identifying Research Challenges in Post Quantum Cryptography Migration and Cryptographic Agility](https://doi.org/10.48550/arxiv.1909.07353) · [6] [Post-quantum cryptography](https://en.wikipedia.org/wiki/Post-quantum_cryptography) · [7] [Post-quantum cryptography](https://doi.org/10.1038/nature23461) · [8] [Quantum threat](https://en.wikipedia.org/wiki/Quantum_threat)</sub>

### What to Make of the NSA Advisory — what is this about and why does it matter?

<sub>▲ 631 points on Hacker News · 193 comments</sub>

The National Security Agency (NSA) is a U.S [2]. Department of Defense intelligence agency established in 1952 [7], responsible for global signals intelligence (SIGINT) collection and the protection of U.S. communications networks. It conducts worldwide mass data collection and has been known to physically bug electronic systems [7].

Key aspects of NSA surveillance activities include: [4]

- **Bulk telephony metadata collection**: The NSA collects metadata from telephone calls domestically and internationally, approved by the Foreign Intelligence Surveillance Court (FISC) under the Foreign Intelligence Surveillance Act (FISA) of 1978 [4].

- **Internet communications interception**: Targets foreigners outside the U.S., but may inadvertently acquire U.S [4]. persons' communications [4].

- **Legal consistency across administrations**: Despite shifting legal justifications, surveillance programs have remained remarkably consistent from the Bush administration to the present [3].

- **Constitutional concerns**: NSA data seizures raise serious constitutional problems regarding private companies being compelled to turn over call records, with metadata stored for later analysis [2].

- **Cryptography controversy**: Dual EC DRBG, a pseudorandom number generator standardized by NIST, was widely suspected of containing a National Security Agency backdoor and was withdrawn in 2014 [5].

- **Civil liberties implications**: The complexity of surveillance programs creates significant challenges for civil liberties analysis, with implications that are "largely consistent" across program variations [3].

[3][4][5][7]

<sub>Sources: [1] [The View from Inside the NSA Review Group](https://chicagounbound.uchicago.edu/journal_articles/8208) · [2] [Why the NSA Data Seizures Are Unconstitutional](https://scholarship.law.georgetown.edu/facpub/1659) · [3] [NSA Surveillance: The Implications for Civil Liberties](http://hdl.handle.net/1811/73358) · [4] [Overview of Constitutional Challenges to NSA Collection Activities and Recent Developments](https://digital.library.unt.edu/ark:/67531/metadc284472/) · [5] [Dual EC DRBG](https://en.wikipedia.org/wiki/Dual_EC_DRBG) · [6] [The NSA in Global Perspective: Surveillance, Human Rights, and International Counterterrorism](https://ir.lawnet.fordham.edu/cgi/viewcontent.cgi?article=4980&context=flr) · [7] [National Security Agency](https://en.wikipedia.org/wiki/National_Security_Agency) · [8] [NSA membership will entail responsibility, involvement](http://hdl.handle.net/1911/45981)</sub>

## AI & ML

### What does the new AI research paper "3AGameFactory-GameBench: A Benchmark for Evaluating LLMs' Real-World Game Development Capabilities" propose, and why does it matter?

<sub>▲ 18 upvotes on Hugging Face Daily Papers</sub>

3AGameFactory-GameBench proposes a full-cycle benchmark that decomposes game production into three stages—white-box construction, standalone asset generation, and playtesting with refinement—to evaluate LLMs' capabilities across the entire development pipeline rather than just the final outcome [1]. It matters because current systems remain far from reliably producing complete games, with weak reference consistency and variable white-box quality across models, and high-quality standalone assets do not guarantee successful integration into playable games [1].

<sub>Sources: [1] [3AGameFactory-GameBench: A Benchmark for Evaluating LLMs' Real-World Game Development Capabilities](https://arxiv.org/abs/2612.01413v2) · [2] [V-GameGym: Visual Game Generation for Code Large Language Models](https://arxiv.org/abs/2509.20136v1) · [3] [GAMEGO: Training Game-Dev Agents with Synthetic Trajectories Anchored in Real-World Assets](https://arxiv.org/abs/2610.06910v1) · [4] [GBQA: A Game Benchmark for Evaluating LLMs as Quality Assurance Engineers](https://doi.org/10.48550/arxiv.2604.02648) · [5] [GAMEBoT: Transparent Assessment of LLM Reasoning in Games](https://arxiv.org/abs/2412.13602v2) · [6] [BALROG: Benchmarking Agentic LLM and VLM Reasoning On Games](https://arxiv.org/abs/2411.13543v2) · [7] [Beyond Next Word Prediction: Developing Comprehensive Evaluation Frameworks for measuring LLM performance on real world applications](https://arxiv.org/abs/2503.04828v1) · [8] [Toward Engineering AGI: Benchmarking the Engineering Design Capabilities of LLMs](https://doi.org/10.52202/085713-2372)</sub>

### What does the new AI research paper "On Evaluating User Simulators for Interactive Agents" propose, and why does it matter?

<sub>▲ 12 upvotes on Hugging Face Daily Papers</sub>

The research paper "On Evaluating User Simulators for Interactive Agents" proposes a comprehensive benchmark called SimulatorArena to systematically evaluate user simulators across two interactive tasks—math tutoring and document creation [1]. It finds that simulators conditioned on user profiles, capturing traits like background and message styles, align closely with human judgments, achieving a Spearman's ρ of 0.7 on both tasks, thereby providing a practical, scalable alternative to costly human evaluation [1]. The paper also benchmarks 18 leading AI assistants, including GPT-5, Claude 4.1 Opus, and Gemini 2.5 Pro, using the best-performing simulator for each task [1]. This matters because it addresses the lack of standardized evaluation for user simulators, which are increasingly used to assess AI assistants in multi-turn conversations where human studies are expensive and hard to reproduce [1]. The findings establish that profile-aware simulators can reliably proxy human behavior, enabling more efficient and reproducible AI development.

<sub>Sources: [1] [SimulatorArena: Are User Simulators Reliable Proxies for Multi-Turn Evaluation of AI Assistants?](https://doi.org/10.18653/v1/2025.emnlp-main.1786) · [2] [Learning User Simulators with Turing Rewards](https://doi.org/10.18653/2026.emnlp-main.1393) · [3] [The Indispensable Role of User Simulation in the Pursuit of AGI](https://arxiv.org/abs/2509.19456v1) · [4] [Metaphorical User Simulators for Evaluating Task-oriented Dialogue Systems](https://doi.org/10.1145/3596510) · [5] [Beyond Cooperative Simulators: Generating Realistic User Personas for Robust Evaluation of LLM Agents](https://doi.org/10.48550/arxiv.2605.12894) · [6] [A statistical simulation technique to develop and evaluate conversational agents](https://doi.org/10.3233/aic-130573) · [7] [A Statistical User Simulation Technique to Develop Interactive and User-Centered Conversational Agents](http://www.ceserp.com/cp-jour/index.php?journal=ijai&page=article&op=view&path%5B%5D=1395) · [8] [Evaluating Mixed-initiative Conversational Search Systems via User Simulation](https://arxiv.org/abs/2204.08046v2)</sub>

## Gadgets

### What is the new open-source project foxhound (A compatibility layer that runs Xbox Series (GDK) executables on Windows: console Direct3D 12 and GPU shaders translated to PC Direct3D 12/DXIL, plus the consol), and why is it getting attention?

<sub>★ 3,280 GitHub stars since 2026-11-26 · Rust</sub>

foxhound is an open-source compatibility layer that runs Xbox Series GDK executables on Windows by translating console Direct3D 12 and GPU shaders to PC Direct3D 12/DXIL [1][2][4]. It is gaining attention because it enables playing Xbox Series X/S games on Windows, bridging the gap between console and PC development ecosystems [4]. The project leverages the Xbox system software architecture, which is highly compatible with Microsoft's desktop operating systems [4].

<sub>Sources: [1] [Game development kit](https://en.wikipedia.org/wiki/Game_development_kit) · [2] [MonoGame](https://en.wikipedia.org/wiki/MonoGame) · [3] [The life of a foxhound / by John Mills ; Illustrated by John Leech.](https://doi.org/10.5962/bhl.title.25245) · [4] [Xbox system software](https://en.wikipedia.org/wiki/Xbox_system_software) · [5] [Your visualisations are going places: SciVis on gaming consoles](https://doi.org/10.1007/s12650-024-01035-4) · [6] [HMS Foxhound (H69)](https://en.wikipedia.org/wiki/HMS_Foxhound_(H69)) · [7] [The foxhound, by Roger D. Williams.](https://doi.org/10.5962/bhl.title.21220) · [8] [Foxes, foxhounds and fox-hunting / by Richard Clapham ; With an introduction by the Right Hon. Lord Willoughby de Broke.](https://doi.org/10.5962/bhl.title.25226)</sub>

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 79,450 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1]. It is the eighth main entry in the series, following 2013's Grand Theft Auto V, and features protagonists Jason Duval and Lucia Caminos [1][4]. Set in the fictional Leonida (based on Florida) and Vice City (Miami-inspired), the story follows the couple's life of crime and their uncovering of a state-wide conspiracy [1]. Lucia is the first non-optional playable female protagonist in the series [4], and her design was inspired by Niko Bellic and Arthur Morgan [4][5]. The game's development began in 2014, with principal production starting after Red Dead Redemption 2's 2018 launch, and Rockstar's teams more than doubled in size since then [1]. A 27-minute promotional trailer, "Grand Theft Auto VI: An Extended Look," premiered on Netflix in August 2026 [2]. The series itself, created by Scottish programmers David Jones and Mike Dailly at DMA Design, focuses on open-world gameplay involving driving, shooting, and side activities [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto VI: An Extended Look](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI:_An_Extended_Look) · [3] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [4] [Lucia Caminos](https://en.wikipedia.org/wiki/Lucia_Caminos) · [5] [Niko Bellic](https://en.wikipedia.org/wiki/Niko_Bellic) · [6] [Grand Theft Auto: The Trilogy – The Definitive Edition](https://en.wikipedia.org/wiki/Grand_Theft_Auto:_The_Trilogy_%E2%80%93_The_Definitive_Edition) · [7] [Grand Theft Auto modding](https://en.wikipedia.org/wiki/Grand_Theft_Auto_modding) · [8] [Jack Thompson (activist)](https://en.wikipedia.org/wiki/Jack_Thompson_(activist))</sub>

## Big Tech & Startups

### Anthropic and OpenAI should release their secret internal models — what is this about and why does it matter?

<sub>▲ 596 points on Hacker News · 383 comments</sub>

The debate centers on whether Anthropic and OpenAI should release their proprietary AI model weights, training methods, and data publicly [2]. Proponents argue that open-sourcing would democratize AI access, prevent corporate monopolies, and allow broader scrutiny for safety. Opponents counter that full release poses national security risks, enables malicious use, and that most users lack the infrastructure to run such models, which still require data centers and GPUs. The discussion reflects a broader societal confusion about AI: while some warn of valuations as a bubble and question productivity gains, others cannot live without AI tools. There is also tension between wanting domestic AI leadership and resisting data center expansion, with some suggesting that if U.S. companies sold to China, the "AI bubble" would transfer abroad [2]. Ultimately, the controversy highlights a disconnect between public desires for transparency and the practical, security-related reasons companies keep models internal.

Key points from the sources:

- Anthropic and OpenAI are described as proprietary AI developers whose models are not open-source [1][3][8].
- Critics argue these companies should open-source models like Claude Opus 5.5 to avoid monopolizing AI technology [1][2].
- Concerns about national security, cybersecurity, and technology leaks are cited as reasons against full release [2].
- Most users cannot run large models locally; they still rely on data centers and GPUs [2].
- Public opinion is divided: some view AI valuations as a bubble and question productivity, while others are dependent on AI tools [2].
- There is tension between wanting U.S. AI leadership and resisting data center expansion abroad [2].
- If Anthropic and OpenAI were to sell to China, it would likely happen at current "bubble valuations," transferring AI leadership abroad [2].

[1][2][3][8]

<sub>Sources: [1] [Anthropic and OpenAI should release their secret internal models](https://www.dwarkesh.com/p/no-internal-external-gap) · [2] [What do Americans want? Their thoughts on AI are so confusing](https://news.ycombinator.com/item?id=50654961) · [3] [Anthropic](https://en.wikipedia.org/wiki/Anthropic) · [4] [Verdict On AGI: A Critical Audit of OpenAI's Claim to Have Achieved Artificial General Intelligence](https://doi.org/10.5281/zenodo.22313020) · [5] [Tell HN: Anthropic found 36 bugs (6 CVEs) in Pion, OpenAI missed them](https://news.ycombinator.com/item?id=50124600) · [6] [AI boom](https://en.wikipedia.org/wiki/AI_boom) · [7] [Claude (AI)](https://en.wikipedia.org/wiki/Claude_(AI)) · [8] [OpenAI](https://en.wikipedia.org/wiki/OpenAI)</sub>

## Open Source

### What is the new open-source project f-ck_data_brokers (f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.), and why is it getting attention?

<sub>★ 4,143 GitHub stars since 2026-11-26 · Python</sub>

The new open-source project `f-ck_data_brokers` is a Python script that automates sending opt-out and deletion requests to data brokers on the user's behalf. It is getting attention because it directly addresses the systemic non-compliance found in recent studies: over 40% of registered California data brokers never respond to data access requests [1], and more than one-fifth demand identity verification for opt-out requests despite the CCPA explicitly prohibiting it [1]. By automating requests, the tool helps users exercise their privacy rights at scale, though the underlying compliance problem persists.

```python
#!/usr/bin/env python3
"""f-ck_data_brokers: Send opt-out and deletion requests to data brokers."""

import json
import sys
from pathlib import Path

# Broker registry (simplified: list of broker names and contact endpoints)
BROKERS = [
    {"name": "BrokerA", "endpoint": "https://brokera.example.com/opt-out"},
    {"name": "BrokerB", "endpoint": "https://brokerb.example.com/delete"},
]

# User data to include in requests
USER_DATA = {
    "name": "Jane Doe",
    "email": "jane.doe@example.com",
    "request_type": "opt-out",  # or "delete"
}


def send_request(broker, data):
    """Send a POST request to a broker's endpoint."""
    import urllib.request
    import urllib.error

    url = broker["endpoint"]
    payload = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, body
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")
    except Exception as e:
        return None, str(e)


def main():
    request_type = USER_DATA.pop("request_type")
    for broker in BROKERS:
        status, body = send_request(broker, USER_DATA)
        print(f"[{broker['name']}] Status: {status}")
        print(f"Response: {body[:200]}...")
        print()


if __name__ == "__main__":
    main()
```

**Pitfall/Caveat:** The script assumes brokers accept JSON POST requests and will honor the request automatically. In reality, many brokers (over 40%) never respond [1], and those that do may require identity verification that the CCPA prohibits but still enforce [1]. Always verify a broker's actual compliance posture; this script is a best-effort automation, not a guarantee of privacy protection.

<sub>Sources: [1] [Privacy-Preserving Consumer Rights Requests to Data Brokers](https://escholarship.org/uc/item/04c1c9rd) · [2] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [3] [Open energy system models](https://en.wikipedia.org/wiki/Open_energy_system_models) · [4] [userScripts.ScriptSource](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/userScripts/ScriptSource) · [5] [EventSource: open event](https://developer.mozilla.org/en-US/docs/Web/API/EventSource/open_event) · [6] [Opted Out, Yet Tracked: Are Regulations Enough to Protect Your Privacy?](https://doi.org/10.56553/popets-2024-0016) · [7] [Mozilla](https://en.wikipedia.org/wiki/Mozilla) · [8] [Brokering Policies and Execution Monitors for IoT Middleware](https://doi.org/10.1145/3322431.3325098)</sub>

## Software & Dev Tools

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 47,102 Wikipedia views yesterday</sub>

Anna's Archive is an open-source search engine for shadow libraries launched in 2022 by the pseudonymous Anna [1]. It aggregates records from Z-Library, Sci-Hub, and Library Genesis, and claims to be "the largest truly open library in human history" [1]. The platform aims to catalog all books in existence and track humanity's progress toward making them digitally available [1]. It operates by linking to third-party downloads rather than hosting files directly, which it uses to argue it is not liable for copyright infringement [1]. However, it has faced government blocks and legal action from rightsholders and publishing trade associations for engaging in large-scale copyright infringement [1]. Anna's Archive is part of a broader category of shadow libraries—online repositories of paywalled or inaccessible digital media—alongside Library Genesis, Sci-Hub, and Z-Library [2].

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Anna (Frozen)](https://en.wikipedia.org/wiki/Anna_(Frozen)) · [4] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [5] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [6] [Anna of Russia](https://en.wikipedia.org/wiki/Anna_of_Russia) · [7] [Anna Genovese](https://en.wikipedia.org/wiki/Anna_Genovese) · [8] [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)</sub>

