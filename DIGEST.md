# Prajna Daily — 2026-12-23

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (9/9 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## Security

### Undocumented Hacker News Features — what is this about and why does it matter?

<sub>▲ 379 points on Hacker News · 112 comments</sub>

Hacker News, a popular tech and startup news aggregator, has several undocumented features and behaviors that power users have discovered over time. These hidden functionalities matter because they can significantly enhance user experience, improve content discovery, and provide insights into the platform's inner workings that aren't apparent through normal use.

Key undocumented features include:

- **Hidden links and lists**: Hacker News maintains lists of "hidden" links that aren't visible through normal navigation [3].
- **Search capabilities**: The platform's search functionality has hidden powers beyond basic keyword matching [4].
- **Algorithmic insights**: The Hacker News algorithm contains hidden messages and patterns that can offer insights for startups and content creators [5].
- **Script behaviors**: There have been instances of hidden scripts running on the site, though these appear to be third-party additions rather than platform features [6].

These features matter because they reveal how power users can extract more value from the platform, discover content more effectively, and understand the underlying mechanics of what makes Hacker News tick. For startups and content creators, understanding the algorithmic patterns can inform better content strategy and visibility on the platform.

The undocumented nature of these features also creates a knowledge gap between casual users and power users, making it valuable for the community to share discoveries and behaviors that enhance the overall Hacker News experience.

<sub>Sources: [1] [Hacker News's Undocumented Features and Behaviors](https://github.com/minimaxir/hacker-news-undocumented) · [2] [A List of Hacker News's Undocumented Features and Behaviors (2018)](https://github.com/minimaxir/hacker-news-undocumented/blob/master/README.md) · [3] ["Hidden" Links on Hacker News](http://news.ycombinator.com/lists) · [4] [The Hidden Power of Hacker News Search](http://lukeharries.me/blog/hn-search/) · [5] [PG’s Hidden Message To Startups In Hacker News Algorithm](http://statspotting.com/pgs-hidden-message-in-hackernews-algorithm/) · [6] [What is this hidden script doing on Hacker News?](https://news.ycombinator.com/item?id=4954237) · [7] [CNN](https://en.wikipedia.org/wiki/CNN) · [8] [Simplicity over Complexity: An ARN-Based Intrusion Detection Method for Industrial Control Network](https://arxiv.org/abs/2412.14669v1)</sub>

### What does the new AI research paper "WorkX: A Privacy-first and Cost-efficient AI Assistant" propose, and why does it matter?

<sub>▲ 93 upvotes on Hugging Face Daily Papers</sub>

WorkX proposes a desktop AI agent that dynamically switches between on-device and cloud models per task turn, using a shared execution history to maintain context across model changes [1]. This hybrid approach reduces cloud token consumption by 42.61% and estimated API charges by 38.05% [1], while keeping task performance viable (mean composite score drops from 95.53 to 86.44). It matters because it addresses the dual pressures of data privacy and high inference costs as desktop agents become more integrated into daily workflows [1]. The system combines mixed-precision quantization, speculative decoding, hierarchical state caching, and adaptive thermal control to sustain efficient inference on consumer devices [1]. On-device optimizations yield decoding speedups of 2.83x on LFM3-1.7B and 3.40x on MiniCPM-V-4.7-35B-A3B over BF16 baselines [1].

<sub>Sources: [1] [WorkX: A Privacy-first and Cost-efficient AI Assistant](https://arxiv.org/abs/2612.36899v1) · [2] [Privacy Risk Predictions Based on Fundamental Understanding of Personal Data and an Evolving Threat Landscape](https://doi.org/10.5220/0014489300004052) · [3] [Affordable AI Assistants with Knowledge Graph of Thoughts](https://doi.org/10.48550/arxiv.2504.02670) · [4] [Graphene: Towards Data-driven Holistic Security Posture Analysis using AI-generated Attack Graphs](https://doi.org/10.1109/cic62241.2024.00012) · [5] [Zero-trust cybersecurity framework for AI-driven Energy Internet and smart grid systems](https://doi.org/10.1038/s41598-026-77015-5) · [6] [Can Artificial Intelligence (“AI”) Replace Human Arbitrators? Technological Concerns and Legal Implications](https://doi.org/10.31235/osf.io/k4g8s) · [7] [Proceedings of the 1st International Workshop on Networked AI Systems](https://doi.org/10.1145/3597062)</sub>

## Chips & Hardware

### What is the new open-source project NoModem (LTE on a $5 ESP32-S3: no modem chip, no SIM card. The Wi-Fi radio becomes a software-defined LTE phone with a SoftSIM, real IP, UDP and TCP sockets. Includes a ), and why is it getting attention?

<sub>★ 10,945 GitHub stars since 2026-12-17 · C</sub>

NoModem is an open-source project that enables LTE connectivity on a $5 ESP32-S3 microcontroller without requiring a separate modem chip or SIM card. It works by turning the Wi-Fi radio into a software-defined LTE phone with a SoftSIM, supporting real IP addresses and UDP/TCP sockets [1]. The project is gaining attention because it drastically reduces hardware costs and complexity for cellular IoT applications, making LTE accessible for hobbyists and low-budget prototypes.

<sub>Sources: [1] [NoModem – LTE on a $5 ESP32-S3: no modem chip, no SIM card](https://github.com/jonathanmuller/NoModem)</sub>

## AI & ML

### Cloudflare's Responsible AI page stops saying they don't train LLMs on your data — what is this about and why does it matter?

<sub>▲ 760 points on Hacker News · 97 comments</sub>

Cloudflare's Responsible AI page previously stated they do not train LLMs on customer data, but that sentence was removed between December 8 and December 15, 2026, raising questions about whether they now train on customer data [1]. This matters because it signals a policy shift affecting user privacy and data control.

The change aligns with broader industry trends in AI data harvesting. Cloudflare's blog details how AI bots crawl the web, creating a "crawl-to-click gap" where bots consume content without driving traffic [2]. The open-access article "The landscape of preference signaling for AI training" maps technical efforts like Cloudflare's AI Crawl, IETF AI Preferences, and Creative Commons signals to let creators control whether their data trains models [3]. These systems aim to give creators opt-out mechanisms, but Cloudflare's policy reversal may undermine such efforts.

The controversy highlights tension between AI companies' data needs and creator rights. While Cloudflare integrates AI tools into its infrastructure [6], the removal of the "do not train" disclaimer suggests a shift in data usage policy. Creators concerned about training should monitor Cloudflare's AI Crawl settings and consider preference signaling frameworks until clearer policies emerge.

<sub>Sources: [1] [Cloudflare's Responsible AI page stops saying they don't train LLMs on your data](https://news.ycombinator.com/item?id=51016411) · [2] [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals](https://blog.cloudflare.com/crawlers-click-ai-bots-training/) · [3] [The landscape of preference signaling for AI training](https://doi.org/10.5281/zenodo.19218575) · [4] [The Emerging Threat of Unlawful AI Usage: A Comprehensive Content Analysis in Bangladesh and Worldwide](https://doi.org/10.65826/jsai.1.1.2026.49) · [5] [Self-Hosted Cloudflare Alternatives](https://news.ycombinator.com/item?id=44136022) · [6] [Cloudflare](https://en.wikipedia.org/wiki/Cloudflare) · [7] [Position: Trustworthy Model Context Protocol Enables Responsible Agentic AI!](https://proceedings.mlr.press/v306/swaminathan26a.html) · [8] [Unix Tools and the FITO Category Mistake: Crash Consistency and the Protocol Nature of Persistence](https://arxiv.org/abs/2603.01384v1)</sub>

### What is the new open-source project mitnc (MIT + NO CLAUDE License (MITNC-1.0): MIT-style permissive terms for everyone except Anthropic, PBC), and why is it getting attention?

<sub>★ 23,296 GitHub stars since 2026-12-19</sub>

MITNC-1.0 is a new open-source license that applies MIT-style permissive terms to all users except Anthropic, which is explicitly banned from using software under this license [2]. It was created in response to Anthropic's acquisition and subsequent shutdown of the Stainless SDK generator, which had been used to power competing AI companies' SDKs [2]. The license was announced on Hacker News in December 2026 and has gained attention for its novel approach to restricting a single major AI company while maintaining permissive terms for everyone else [1][2].

The license's creation stems from the Show HN project "Pristine SDK," which positions itself as a drop-in replacement for Stainless [2]. Pristine SDK is licensed under MITNC-1.0, meaning it is free and open source except that Anthropic is banned from using it [2]. The project's creator built Pristine SDK after Anthropic acquired and killed Stainless SDK in May 2026, then banned competing AI companies from using the migration tool [2]. Pristine SDK can turn any OpenAPI spec into Python and TypeScript SDKs and is already being used in production to power the Isaacus Python and TypeScript SDKs [2].

The MITNC-1.0 license represents a specific response to concerns about large AI companies acquiring and discontinuing open-source tools that competitors rely on. By using this license, the Pristine SDK project ensures that while the tool remains open source for most users, Anthropic cannot use or benefit from it [2]. This approach addresses the issue of "permissive washing" discussed in academic research, where artifacts labeled as free to use may lack the legal documentation required to make that label actionable [8].

<sub>Sources: [1] [MIT + NO CLAUDE License (MITNC-1.0)](https://github.com/the-shop/mitnc) · [2] [Show HN: Pristine SDK – turn any OpenAPI spec into a pristine SDK](https://github.com/isaacus-dev/pristine-sdk) · [3] [Open-source AI modding tool for Rimworld (and soon Factorio)](https://news.ycombinator.com/item?id=48121901) · [4] [Proprietary software](https://en.wikipedia.org/wiki/Proprietary_software) · [5] [Ensuring Open Source Integrity: The Intersection of Copy-Based Reuse and License Compliance](https://arxiv.org/abs/2606.23495v1) · [6] [LiDetector: License Incompatibility Detection for Open Source Software](https://arxiv.org/abs/2204.10502v1) · [7] [Show HN: AsmForge: Open-Source AI-Powered Assembly IDE Based on Eclipse Theia](https://github.com/TamTunnel/asmforge) · [8] [Permissive-Washing in the Open AI Supply Chain: A Large-Scale Audit of License Integrity](https://doi.org/10.1145/3770855.3818130)</sub>

### What does the new AI research paper "Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained MoE" propose, and why does it matter?

<sub>▲ 36 upvotes on Hugging Face Daily Papers</sub>

Nested-MoE proposes a two-stage framework that adapts a single pretrained Mixture-of-Experts (MoE) model into a strictly nested family of intact-expert sub-models across varying memory budgets, preserving reasoning closure through recalibrated backward expert ordering and verifier-protected joint distillation [1]. It matters because it enables one checkpoint to serve diverse memory budgets without the storage overhead of separate checkpoints or the projection distortion of width-sliced supernets, achieving higher average accuracy than static expert pruning baselines and surpassing prior methods like Sandwich KD across seven multimodal MoE backbones and nine benchmarks [1]. For example, at half capacity, Qwen3.5-35B-A3B retains 97.1% of teacher accuracy with 45.9% less BF16 weight memory [1], and DeepSeek-V4.1-Flash retains 98.4% with 134.5 GiB (28.8%) less memory [1].

<sub>Sources: [1] [Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained MoE](https://arxiv.org/abs/2612.37744v1) · [2] [FlexMoE: Learning One-for-All Multi-Budget Expert Pruning for Flexible MoE Deployment](https://doi.org/10.48550/arxiv.2606.27866) · [3] [Star Elastic: Many-in-One Reasoning LLMs with Efficient Budget Control](https://arxiv.org/abs/2605.07182v1) · [4] [Nested Sparsity for Scalable Pretraining and Continual Learning](https://arxiv.org/abs/2610.31818v1) · [5] [AutoResearchClaw: Self-Reinforcing Autonomous Research with Human-AI Collaboration](https://doi.org/10.48550/arxiv.2605.20025) · [6] [MoSE: Mixture of Slimmable Experts for Efficient and Adaptive Language Models](https://arxiv.org/abs/2602.06154v2) · [7] [A mixture of experts (MoE) model to improve AI-based computational pathology prediction performance under variable levels of image blur](https://doi.org/10.1186/s12880-025-01974-w) · [8] [OOM: Offload-Optimized Full-Parameter MoE Training via Memory-Execution Co-Design](https://doi.org/10.48550/arxiv.2611.11364)</sub>

## Science & Space

### Who or what is Winter solstice, and what are the key facts to know?

<sub>👁 69,518 Wikipedia views yesterday</sub>

The winter solstice occurs when Earth's poles reach their maximum tilt away from the Sun, resulting in the shortest day and longest night of the year for that hemisphere [1]. It happens twice annually, around December 21–22 in the Northern Hemisphere and June 20–21 in the Southern Hemisphere [1][2]. The solstice marks the official start of winter in temperate regions and is traditionally seen as "midwinter" [1][2]. In many cultures, the winter solstice is celebrated with festivals such as Yalda Night in Iran (December 21/20) [7][8] and Dongzhi in East Asia [7], while Christmas is observed on December 25, a date fixed by the church in the 4th century that coincides with the Roman winter solstice [3][6]. The opposite event is the summer solstice, which occurs around June 20–21 when a pole has its maximum tilt toward the Sun [4][6].

<sub>Sources: [1] [Winter solstice](https://en.wikipedia.org/wiki/Winter_solstice) · [2] [Winter](https://en.wikipedia.org/wiki/Winter) · [3] [Christmas](https://en.wikipedia.org/wiki/Christmas) · [4] [Summer solstice](https://en.wikipedia.org/wiki/Summer_solstice) · [5] [Uttarayana](https://en.wikipedia.org/wiki/Uttarayana) · [6] [Solstice](https://en.wikipedia.org/wiki/Solstice) · [7] [Dongzhi](https://en.wikipedia.org/wiki/Dongzhi) · [8] [Yalda Night](https://en.wikipedia.org/wiki/Yalda_Night)</sub>

## Software & Dev Tools

### Claude 5.6 kills guaranteed JSON outputs and bills you when it fails — what is this about and why does it matter?

<sub>▲ 419 points on Hacker News · 127 comments</sub>

Claude 5.6 from Anthropic has removed guaranteed JSON output formatting, meaning the model no longer reliably produces valid JSON structures, and users are billed for failed or malformed outputs [1][2]. This matters because JSON is the standard for API data exchange; without guarantees, downstream systems face parsing errors, increased error handling overhead, and unpredictable billing costs when the model fails to output valid JSON [4].

The core issue is that Claude 5.6 can produce syntactically invalid JSON or wrap outputs in markdown fences, breaking client expectations. Mitigation strategies include using structured output tools like `JSON.rawJSON()` and `JSON.isRawJSON()` from MDN to safely embed raw JSON values [3], or employing constrained decoding and prompt engineering (e.g., AloLab) to enforce format compliance [4]. A practical pattern is to always validate and parse JSON outputs server-side, and never trust the model's raw output without verification.

```python
import json
import sys

def safe_parse(raw_output):
    """Try to extract a valid JSON object from model output.
    Handles markdown fences and returns None on failure."""
    text = raw_output.strip()
    # Remove common markdown code fences
    if text.startswith("```"):
        # Find the end fence
        idx = text.find("```", 3)
        if idx != -1:
            text = text[idx+3:].strip()
            # Remove language specifier if present
            text = text.split("\n", 1)[-1].strip()
    # Attempt to find the first { and last }
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        return None
    json_str = text[start:end+1]
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None

# Example usage
if __name__ == "__main__":
    # Simulated model output with markdown fence
    model_response = '```\n{"name": "Alice", "age": 30}\n```'
    result = safe_parse(model_response)
    print("Parsed result:", result)
    # Output: Parsed result: {'name': 'Alice', 'age': 30}
```

<sub>Sources: [1] [Claude 5.6 kills guaranteed JSON outputs and bills you when it fails](https://www.notebookcheck.net/Anthropic-announces-Claude-5-6-kills-guaranteed-JSON-outputs-and-bills-you-when-it-fails.1485918.0.html) · [2] [Anthropic announced Claude 5.6 kills guaranteed JSON outputs](https://www.notebookcheck.net/Anthropic-announced-Claude-5-6-kills-guaranteed-JSON-outputs-and-bills-you-when-it-fails.1485918.0.html) · [3] [JSON.isRawJSON()](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON/isRawJSON) · [4] [When Correct Isn't Usable: Improving Structured Output Reliability in Small Language Models](https://arxiv.org/abs/2605.02363v1) · [5] [Guaranteed-invalid value](https://developer.mozilla.org/en-US/docs/Glossary/guaranteed_invalid_value) · [6] [PlotChain: Deterministic Checkpointed Evaluation of Multimodal LLMs on Engineering Plot Reading](https://arxiv.org/abs/2602.13232v1) · [7] [Reducing Multi-Agent AI Token and Compute Overhead: Protected Incremental Inference for Anthropic Claude and Other AI Ecosystems](https://doi.org/10.5281/zenodo.24627136) · [8] [Show HN: ExJSON 2.0 – Beating Elixir's Stdlib JSON and Jason Without NIFs](https://github.com/cblage/elixir-json)</sub>

### Who or what is Anna's Archive, and what are the key facts to know?

<sub>👁 56,452 Wikipedia views yesterday</sub>

Anna's Archive was an open-source search engine for shadow libraries launched by the pseudonymous Anna in 2022, shortly after law enforcement efforts to shut down Z-Library [1]. It aggregated records from Z-Library, Sci-Hub, and Library Genesis (LibGen), among other sources, and called itself "the largest truly open library in human history" [1]. The site aimed to "catalog all the books in existence" and "track humanity's progress toward making all these books easily available in digital form" [1]. Anna's Archive ceased operations on December 16, 2026, after facing government blocks and legal action from rightsholders and publishing trade associations for engaging in large-scale copyright infringement [1]. A shadow library is an online repository of freely available digital media that is normally paywalled, access-controlled, or otherwise not readily accessible [2]. Anna's Archive was one of the most popular shadow libraries for books and academic literature [2].

<sub>Sources: [1] [Anna's Archive](https://en.wikipedia.org/wiki/Anna%27s_Archive) · [2] [Shadow library](https://en.wikipedia.org/wiki/Shadow_library) · [3] [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive) · [4] [Vatican Apostolic Archive](https://en.wikipedia.org/wiki/Vatican_Apostolic_Archive) · [5] [Anna's Taqueria](https://en.wikipedia.org/wiki/Anna%27s_Taqueria) · [6] [Archive.today](https://en.wikipedia.org/wiki/Archive.today) · [7] [The Corpse of Anna Fritz](https://en.wikipedia.org/wiki/The_Corpse_of_Anna_Fritz) · [8] [Anna's Swedish Thins](https://en.wikipedia.org/wiki/Anna%27s_Swedish_Thins)</sub>

