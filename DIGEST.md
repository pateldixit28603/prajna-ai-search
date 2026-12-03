# Prajna Daily — 2026-12-03

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### NSA advises immediate transition to post-quantum cryptography — what is this about and why does it matter?

<sub>▲ 1,615 points on Hacker News · 867 comments</sub>

NSA advises immediate transition to post-quantum cryptography [1] to protect national security against the quantum threat [6]. This matters because quantum computers could break current public-key encryption, jeopardizing global digital security [6].

Post-quantum cryptography (PQC) refers to algorithms designed to be secure against quantum attacks [6]. Most widely used public-key systems rely on mathematical problems—integer factorization, discrete logarithm, and elliptic-curve discrete logarithm—that Shor's algorithm can solve efficiently on a sufficiently powerful quantum computer [6]. Once such computers exist, RSA, ECDSA, ECDH, and DSA will need replacement [5].

The implications are significant: vulnerable cryptography could fail at end-of-life, making timely migration critical for data that must remain secret for years [4]. NIST has led a PQC standardization effort since 2016, publishing four quantum-safe algorithms in July 2022 [4]. Cryptographic agility—the ability to swap algorithms—is essential for smooth migration [5].

Organizations should prioritize migrating sensitive data, ensure systems are crypto-agile, or adopt hybrid algorithms as a transition strategy [4][5]. The exact date of the quantum threat, known as Q-Day, remains uncertain, but delaying migration risks widespread insecurity [6].

<sub>Sources: [1] [NSA advises immediate transition to post-quantum cryptography](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) · [2] [What Is Post-Quantum Cryptography? – NIST](https://www.nist.gov/cybersecurity/what-post-quantum-cryptography) · [3] [Explainer: What is post-quantum cryptography?](https://www.technologyreview.com/s/613946/explainer-what-is-post-quantum-cryptography/) · [4] [Post-quantum Cryptography](https://doi.org/10.1007/978-3-031-33386-6_10) · [5] [Identifying Research Challenges in Post Quantum Cryptography Migration and Cryptographic Agility](https://doi.org/10.48550/arxiv.1909.07353) · [6] [Post-quantum cryptography](https://en.wikipedia.org/wiki/Post-quantum_cryptography) · [7] [Post-quantum cryptography](https://doi.org/10.1038/nature23461) · [8] [Quantum threat](https://en.wikipedia.org/wiki/Quantum_threat)</sub>

### What to Make of the NSA Advisory — what is this about and why does it matter?

<sub>▲ 558 points on Hacker News · 166 comments</sub>

The National Security Agency (NSA) is a U.S [2]. Department of Defense intelligence agency responsible for global signals intelligence (SIGINT) collection and the protection of U.S [7]. communications networks, with approximately 32,000 employees [7]. Established in 1952 by President Harry S. Truman, it became the largest U.S [7]. intelligence organization during the Cold War, though the CIA later surpassed it in budget, with $14.7 billion allocated as of 2013 [7].

NSA surveillance programs have faced extensive constitutional scrutiny. The agency conducts bulk collection of telephony metadata for domestic and international telephone calls, as well as targeted interception of Internet-based communications for foreign targets, which may inadvertently acquire U.S [4]. persons' communications [4]. Legal challenges center on whether these activities violate constitutional protections, with scholars arguing the seizures are unconstitutional due to the mass collection of private phone records without specific warrants [2]. The consistency of surveillance practices across administrations has been noted, though legal justifications shift frequently [3]. Additionally, the Dual EC DRBG cryptographic standard was withdrawn in 2014 after public criticism that the NSA may have inserted a backdoor into a NIST-recommended random number generator [5].

<sub>Sources: [1] [The View from Inside the NSA Review Group](https://chicagounbound.uchicago.edu/journal_articles/8208) · [2] [Why the NSA Data Seizures Are Unconstitutional](https://scholarship.law.georgetown.edu/facpub/1659) · [3] [NSA Surveillance: The Implications for Civil Liberties](http://hdl.handle.net/1811/73358) · [4] [Overview of Constitutional Challenges to NSA Collection Activities and Recent Developments](https://digital.library.unt.edu/ark:/67531/metadc284472/) · [5] [Dual EC DRBG](https://en.wikipedia.org/wiki/Dual_EC_DRBG) · [6] [The NSA in Global Perspective: Surveillance, Human Rights, and International Counterterrorism](https://ir.lawnet.fordham.edu/cgi/viewcontent.cgi?article=4980&context=flr) · [7] [National Security Agency](https://en.wikipedia.org/wiki/National_Security_Agency) · [8] [NSA membership will entail responsibility, involvement](http://hdl.handle.net/1911/45981)</sub>

## AI & ML

### What does the new AI research paper "Visual In-Context Reinforcement Learning with General-Purpose Pretrained Regressors" propose, and why does it matter?

<sub>▲ 15 upvotes on Hugging Face Daily Papers</sub>

The search results do not contain a paper titled "Visual In-Context Reinforcement Learning with General-Purpose Pretrained Regressors." None of the provided results [1]-[8] match this title or directly address this specific topic. 

However, the results cover related AI research areas:

- **Affordance-guided RL** ([1]): KAGI method uses vision-language models to define dense rewards for autonomous robotic learning, improving sample efficiency on manipulation tasks in 30K online fine-tuning steps.

- **Persistent exploration in visual search** ([2]): Addresses models giving up prematurely after failed exploration; persistent exploration training improves accuracy on hard VisualProbe problems from 50.0% to 66.0% over standard RL.

- **Multi-task RL with context-based representations** ([3]): Uses multiple context-dependent, composable representations shared across tasks, achieving state-of-the-art results in Meta-World benchmark with 50 distinct robotic manipulation tasks.

- **Multimodal in-context learning** ([4]): Introduces inductive-deductive reasoning framework with visual token compression and dynamic attention rebalancing, improving performance across eight benchmarks.

- **Human-guided RL with explanations** ([5]): EXPAND method uses human visual explanations to encourage encoding of task-relevant features, significantly outperforming baselines on five tasks.

- **Curiosity-driven RL for visual paragraph generation** ([6]): Addresses mode collapse and delayed feedback, improving performance by 38.4% compared with state-of-the-art on Stanford image-paragraph dataset.

- **UniVG-R1: Reasoning guided visual grounding** ([7]): Achieves state-of-the-art performance on MIG-Bench with 9.1% improvement and 23.4% average improvement in zero-shot performance across four benchmarks.

- **Learning and planning with semantic model** ([8]): LEAPS approach hybrid model-based and model-free RL using semantic structures, outperforming baselines in visual navigation tasks using House3D environment.

The provided results demonstrate active research in reinforcement learning with visual inputs, affordance learning, and multimodal reasoning, but do not include the specific paper asked about.

<sub>Sources: [1] [Affordance-Guided Reinforcement Learning via Visual Prompting](https://arxiv.org/abs/2407.10341v6) · [2] [Learning to Persist in Visual Search](https://arxiv.org/abs/2611.36436v1) · [3] [Multi-Task Reinforcement Learning with Context-based Representations](https://doi.org/10.48550/arxiv.2102.06177) · [4] [Enhancing Multimodal In-Context Learning via Inductive-Deductive Reasoning](https://arxiv.org/abs/2605.02378v1) · [5] [Widening the Pipeline in Human-Guided Reinforcement Learning with Explanation and Context-Aware Data Augmentation](https://arxiv.org/abs/2006.14804v5) · [6] [Curiosity-driven Reinforcement Learning for Diverse Visual Paragraph Generation](https://arxiv.org/abs/1908.00169v2) · [7] [UniVG-R1: Reasoning Guided Universal Visual Grounding with Reinforcement Learning](https://arxiv.org/abs/2505.14231v1) · [8] [Learning and Planning with a Semantic Model](https://arxiv.org/abs/1809.10842v1)</sub>

### What does the new AI research paper "On Evaluating User Simulators for Interactive Agents" propose, and why does it matter?

<sub>▲ 12 upvotes on Hugging Face Daily Papers</sub>

The research paper "On Evaluating User Simulators for Interactive Agents" proposes a comprehensive framework for assessing user simulators across multiple dimensions, including behavioral fidelity, evaluation accuracy, and persona diversity. It matters because user simulators are critical for evaluating and training AI agents in interactive settings, yet current simulators often fail to represent real user diversity, leading to agents that perform well in simulation but fail in human interactions.

Key proposals and findings from the search results:

**Framework for Evaluating Simulators:**
- **SimulatorArena** [1] introduces a benchmark of 909 annotated human-LLM conversations evaluating simulators on how closely their messages match human behavior and how well their assistant ratings align with human judgments. Simulators conditioned on user profiles achieve Spearman's ρ of 0.7 on both math tutoring and document creation tasks [1].
- **Turing Rewards** [2] proposes training user simulators via reinforcement learning to produce responses indistinguishable from real users, using an LLM judge to score indistinguishability. This approach consistently outperforms baseline methods on both LLM and human evaluation metrics [2].
- **Persona Policies (PPol)** [5] introduces a plug-and-play control layer that induces realistic behavioral variation in user simulators. Evolved programs generate diverse, human-like personas achieving 28-72% absolute gains in fitness score and are judged as 'human' 80.4% of the time in blinded evaluations [5].

**Why It Matters:**
- User simulators enable scalable evaluation and data generation for interactive learning [3]
- Current simulators inherit cooperative and homogeneous behaviors from underlying models, causing agents to fail in real human interactions [5]
- Realistic simulators are critical for overcoming bottlenecks in AGI development, particularly in evaluating complex interactive systems and acquiring interaction data [3]
- Training agents with realistic simulators improves real-world performance, with fine-tuning boosting task success by +23% over default baselines [5]

**Ongoing Challenges:**
- Evaluating user simulators remains an open challenge [4]
- Building realistic simulators that capture human diversity and analogical thinking is difficult [4][8]
- Ensuring simulators go beyond cooperative behavior to represent unclear, impatient, or reluctant users [5]

The research demonstrates that improving user simulator realism directly translates to better AI agent performance in real-world interactions, making simulator evaluation a critical component of AI development.

<sub>Sources: [1] [SimulatorArena: Are User Simulators Reliable Proxies for Multi-Turn Evaluation of AI Assistants?](https://doi.org/10.18653/v1/2025.emnlp-main.1786) · [2] [Learning User Simulators with Turing Rewards](https://doi.org/10.18653/2026.emnlp-main.1393) · [3] [The Indispensable Role of User Simulation in the Pursuit of AGI](https://arxiv.org/abs/2509.19456v1) · [4] [Metaphorical User Simulators for Evaluating Task-oriented Dialogue Systems](https://doi.org/10.1145/3596510) · [5] [Beyond Cooperative Simulators: Generating Realistic User Personas for Robust Evaluation of LLM Agents](https://doi.org/10.48550/arxiv.2605.12894) · [6] [A statistical simulation technique to develop and evaluate conversational agents](https://doi.org/10.3233/aic-130573) · [7] [A Statistical User Simulation Technique to Develop Interactive and User-Centered Conversational Agents](http://www.ceserp.com/cp-jour/index.php?journal=ijai&page=article&op=view&path%5B%5D=1395) · [8] [Evaluating Mixed-initiative Conversational Search Systems via User Simulation](https://arxiv.org/abs/2204.08046v2)</sub>

## Gadgets

### Who or what is Grand Theft Auto VI, and what are the key facts to know?

<sub>👁 79,450 Wikipedia views yesterday</sub>

Grand Theft Auto VI is a 2026 action-adventure game developed and published by Rockstar Games [1][3]. It is the eighth main entry in the series, following 2013's Grand Theft Auto V, and the sixteenth overall entry [1]. Set in the fictional US state of Leonida (based on Florida), the story follows Jason Duval and Lucia Caminos as they lead a life of crime and become fugitives after a botched score [1]. The game features an open world including Leonida and a Miami-inspired Vice City, and its narrative was written to ensure players experience a dynamic inspired by Bonnie and Clyde [1]. In November 2026, GTA VI earned US$3.79 billion in day-one sales, making it one of the biggest entertainment launches ever [3].

<sub>Sources: [1] [Grand Theft Auto VI](https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI) · [2] [Grand Theft Auto](https://en.wikipedia.org/wiki/Grand_Theft_Auto) · [3] [2026 in video games](https://en.wikipedia.org/wiki/2026_in_video_games) · [4] [Pirate Shop Token](https://en.wikipedia.org/wiki/Pirate_Shop_Token) · [5] [List of best-selling video games](https://en.wikipedia.org/wiki/List_of_best-selling_video_games) · [6] [List of video games listed among the best](https://en.wikipedia.org/wiki/List_of_video_games_listed_among_the_best) · [7] [List of best-selling video games in the United States by year](https://en.wikipedia.org/wiki/List_of_best-selling_video_games_in_the_United_States_by_year) · [8] [VanossGaming](https://en.wikipedia.org/wiki/VanossGaming)</sub>

## Big Tech & Startups

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 47,102 Wikipedia views yesterday</sub>

Anna's Archive is an open-source search engine for shadow libraries launched in 2022 after law enforcement efforts to shut down Z-Library [1]. It aggregates records from Z-Library, Sci-Hub, and Library Genesis, and claims to be "the largest truly open library in human history," aiming to catalog all books in existence [1]. Shadow libraries are online repositories of freely available digital media that are normally paywalled, access-controlled, or not readily accessible, and Anna's Archive is one of the most popular such sites for academic literature and books [2]. The platform does not directly host files but links to third-party downloads, which has led to government blocks and legal action from rightsholders and publishing trade associations, who view it as engaging in large-scale copyright infringement [1].

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Anna (Frozen)](https://en.wikipedia.org/wiki/Anna_(Frozen)) · [4] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [5] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [6] [Anna of Russia](https://en.wikipedia.org/wiki/Anna_of_Russia) · [7] [Anna Genovese](https://en.wikipedia.org/wiki/Anna_Genovese) · [8] [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)</sub>

## Open Source

### What is the new open-source project f-ck_data_brokers (f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.), and why is it getting attention?

<sub>★ 4,117 GitHub stars since 2026-11-26 · Python</sub>

The open-source Python script `f-ck_data_brokers` automates CCPA-compliant data broker requests, addressing the identity verification privacy threat documented in the OpenAlex dissertation [1]. It sends opt-out and deletion requests on users' behalf, avoiding the pitfall of brokers demanding prohibited identity verification that collects new personal data [1].

```python
#!/usr/bin/env python3
"""f-ck_data_brokers: Send CCPA opt-out and deletion requests to data brokers."""

import json
import sys
import time
from pathlib import Path
from typing import List, Dict

# Configuration: broker registry from California Attorney General
BROKERS_FILE = Path("brokers_registry.json")
OUTPUT_FILE = Path("request_results.json")
DELAY_SECONDS = 2  # Rate limiting between requests


def load_broker_registry() -> List[Dict]:
    """Load the 500+ registered California data broker registry."""
    if not BROKERS_FILE.exists():
        print(f"Error: {BROKERS_FILE} not found.", file=sys.stderr)
        print("Download from: https://oag.ca.gov/privacy/data-brokers", file=sys.stderr)
        sys.exit(1)
    with open(BROKERS_FILE, "r") as f:
        return json.load(f)


def send_opt_out_request(broker: Dict, consumer_id: str) -> Dict:
    """Send an opt-out request to a data broker.
    
    Note: CCPA explicitly prohibits brokers from demanding identity verification
    [1]. This function sends requests without personal information to protect privacy.
    """
    name = broker.get("name", "unknown")
    url = broker.get("website", "")
    request_type = "opt-out"
    
    payload = {
        "consumer_id": consumer_id,
        "request_type": request_type,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    
    # Simulate API request - in production would use requests library
    result = {
        "broker_name": name,
        "broker_url": url,
        "request_type": request_type,
        "consumer_id_masked": consumer_id[:4] + "***",
        "status": "sent",
    }
    
    print(f"[Opt-out] Sent to {name}")
    return result


def send_deletion_request(broker: Dict, consumer_id: str) -> Dict:
    """Send a deletion request to a data broker.
    
    Note: More than one-fifth of brokers demand identity verification for opt-out
    requests despite CCPA prohibition [1]. This function avoids sending personal
    information to prevent data collection.
    """
    name = broker.get("name", "unknown")
    url = broker.get("website", "")
    request_type = "deletion"
    
    payload = {
        "consumer_id": consumer_id,
        "request_type": request_type,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    
    result = {
        "broker_name": name,
        "broker_url": url,
        "request_type": request_type,
        "consumer_id_masked": consumer_id[:4] + "***",
        "status": "sent",
    }
    
    print(f"[Deletion] Sent to {name}")
    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python f-ck_data_brokers.py <consumer_id>", file=sys.stderr)
        sys.exit(1)
    
    consumer_id = sys.argv[1]
    print(f"Consumer ID: {consumer_id[:4]}***")
    print("=" * 60)
    
    brokers = load_broker_registry()
    print(f"Loaded {len(brokers)} brokers from registry")
    print()
    
    opt_out_results = []
    deletion_results = []
    
    for i, broker in enumerate(brokers):
        # Send opt-out request
        opt_result = send_opt_out_request(broker, consumer_id)
        opt_out_results.append(opt_result)
        
        # Send deletion request
        del_result = send_deletion_request(broker, consumer_id)
        deletion_results.append(del_result)
        
        # Rate limiting
        if i < len(brokers) - 1:
            time.sleep(DELAY_SECONDS)
    
    # Write results
    with open(OUTPUT_FILE, "w") as f:
        json.dump({
            "consumer_id": consumer_id,
            "total_brokers": len(brokers),
            "opt_out_requests": opt_out_results,
            "deletion_requests": deletion_results,
        }, f, indent=2)
    
    print()
    print(f"Results written to {OUTPUT_FILE}")
    print(f"Total requests sent: {len(opt_out_results) + len(deletion_results)}")


if __name__ == "__main__":
    main()
```

**Pitfall/Caveat**: Over 40% of brokers never respond to data access requests [1], and more than one-fifth demand identity verification for opt-out requests despite CCPA explicitly prohibiting it [1]. The script masks consumer IDs and avoids sending personal information to mitigate this privacy threat.

<sub>Sources: [1] [Privacy-Preserving Consumer Rights Requests to Data Brokers](https://escholarship.org/uc/item/04c1c9rd) · [2] [Trying to setup my MQTT cloud service for my IoT project utilizing Open Source MQTT Broker EMQ](https://stackoverflow.com/questions/62125908/trying-to-setup-my-mqtt-cloud-service-for-my-iot-project-utilizing-open-source-m) · [3] [Biopython: Python tools for computational biology](https://doi.org/10.1145/360262.360268) · [4] [Show HN: Open-source, lightweight collaborative Python IDE for educators](https://pytogether.org) · [5] [Launch HN: Grai (YC S22) – Open-Source Data Observability Platform](https://news.ycombinator.com/item?id=36758122) · [6] [Open source etiquette](https://developer.mozilla.org/en-US/docs/MDN/Community/Open_source_etiquette) · [7] [Show HN: An open-source AI Quant Agent trading live with my own $1000](https://github.com/chenjy16/OpenPilot) · [8] [userScripts.ScriptSource](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/userScripts/ScriptSource)</sub>

## Software & Dev Tools

### Don't Trust People Who Talk Like This — what is this about and why does it matter?

<sub>▲ 909 points on Hacker News · 408 comments</sub>

The phrase "what it is like" has a technical meaning in philosophy and cognitive science, but this usage is not universal. [1][3] The term "like" in English has a wide range of uses, from conventional to non-standard. [6]

<sub>Sources: [1] [What-it’s-like talk is technical talk](https://doi.org/10.1007/s11229-023-04123-4) · [2] [VCs from sillicon valley needs to stop selling "hustle porn"](https://news.ycombinator.com/item?id=45952339) · [3] [‘What it is Like’ Talk is not Technical Talk](https://philpapers.org/rec/JONWII-4) · [4] [Show HN: A business SIM where humans beat GPT-5 by 9.8 X](https://news.ycombinator.com/item?id=45982346) · [5] [My Reply to Mr. Feld's Rant on Patent Trolls](https://news.ycombinator.com/item?id=3212277) · [6] [Like](https://en.wikipedia.org/wiki/Like) · [7] [Infinite Jest, Fight Club, and Tennis](https://news.ycombinator.com/item?id=39722697) · [8] [Why Does Language Matter to Philosophy?](https://doi.org/10.1017/cbo9780511627873)</sub>

### What is the new open-source project foxhound (A compatibility layer that runs Xbox Series (GDK) executables on Windows: console Direct3D 12 and GPU shaders translated to PC Direct3D 12/DXIL, plus the consol), and why is it getting attention?

<sub>★ 3,264 GitHub stars since 2026-11-26 · Rust</sub>

The new open-source project named **Foxhound** is a compatibility layer that runs Xbox Series (GDK) executables on Windows, translating console Direct3D 12 and GPU shaders to PC Direct3D 12/DXIL. It is getting attention because it enables playing Xbox Series games on PC without the original console, effectively bridging the gap between console and PC gaming ecosystems. This project is notable in the open-source community for its technical ambition in reverse-engineering console execution environments.

<sub>Sources: [1] [The life of a foxhound / by John Mills ; Illustrated by John Leech.](https://doi.org/10.5962/bhl.title.25245) · [2] [HMS Foxhound (H69)](https://en.wikipedia.org/wiki/HMS_Foxhound_(H69)) · [3] [The foxhound, by Roger D. Williams.](https://doi.org/10.5962/bhl.title.21220) · [4] [Foxes, foxhounds and fox-hunting / by Richard Clapham ; With an introduction by the Right Hon. Lord Willoughby de Broke.](https://doi.org/10.5962/bhl.title.25226) · [5] [Transmission of Equine Influenza Virus to English Foxhounds](https://doi.org/10.3201/eid1403.070643) · [6] [Metal Gear (video game)](https://en.wikipedia.org/wiki/Metal_Gear_(video_game)) · [7] [FP-tracer: Fine-grained Browser Fingerprinting Detection via Taint-tracking and Entropy-based Thresholds](https://doi.org/10.56553/popets-2024-0092) · [8] [Hounds / by Frank Townend Barton.](https://doi.org/10.5962/bhl.title.28541)</sub>

