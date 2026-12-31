# Prajna Daily — 2026-12-31

_What's trending in tech worldwide today (Hacker News, GitHub, new AI papers, Wikipedia), grouped by category and answered automatically with citations. Mode: **NVIDIA NIM (7/7 answers by the LLM)**. Updated daily by GitHub Actions — [archive](digest/data/)._

## AI & ML

### How LLMs work, an intuitive and visual guide — what is this about and why does it matter?

<sub>▲ 707 points on Hacker News · 157 comments</sub>

Large Language Models (LLMs) are advanced AI systems trained on vast datasets to understand and generate human-like text, with applications spanning from natural language processing to multimodal tasks like scene captioning and robotics planning. Their architecture typically involves transformer-based neural networks that process input sequences and predict subsequent tokens based on learned patterns [2][6]. Modern LLMs integrate with other AI components for enhanced capabilities; for instance, they can fuse visual and auditory descriptions for zero-shot scene captioning [3], support language-guided manipulation of deformable objects through combined planning and perception [5], and function within mental models for building agentic applications [4]. Recent research also explores alternative frameworks for understanding LLM operation, such as viewing tokens as relational signs rather than discrete meaning-carrying units [8]. Additionally, educational initiatives like games aim to demystify LLM mechanisms for broader AI literacy [6].

<sub>Sources: [1] [Gostujuće predavanje na temu “Language, AI & You: How Large Language Models Work and Why Linguists Matter”](https://www.croris.hr/crosbi/publikacija/resolve/croris/960753) · [2] [How Large Language Models Work: Architecture, Training, and Applications](https://doi.org/10.2139/ssrn.7257278) · [3] [LLM-Guided Multimodal Scene Captioning via Prompt-Based Fusion of Visual and Auditory Descriptions](https://doi.org/10.1109/compas67506.2025.11381619) · [4] [Show HN: LMM for LLMs – A mental model for building LLM apps](https://news.ycombinator.com/item?id=43765467) · [5] [Language-Guided Long Horizon Manipulation with LLM-based Planning and Visual Perception](https://doi.org/10.48550/arxiv.2509.02324) · [6] [Using Games to Learn How Large Language Models Work](https://doi.org/10.48550/arxiv.2603.28374) · [7] [Show HN: We wrote a book on LLM system evals with a bear and fox](https://news.ycombinator.com/item?id=41905357) · [8] [Not Things but Relations: Rethinking how large language models (LLMs) work](https://doi.org/10.5281/zenodo.19829492)</sub>

### SpaceX used Anthropic AI to train Grok — what is this about and why does it matter?

<sub>▲ 442 points on Hacker News · 376 comments</sub>

SpaceX acquired xAI in February 2026 and rebranded it as SpaceX Super Intelligence (SpaceXSI) [5]. In April 2025, SpaceX announced a partnership with AI coding company Cursor, acquiring it by August [5]. Anthropic, founded in January 2021 by former OpenAI members, develops the Claude LLM family and was the largest IPO in November 2026, reaching a $1.8 trillion market cap [6]. SpaceX operates AI services through its subsidiary SpaceXSI, which develops Grok models [6]. Grok models are partially distilled from OpenAI's GPT models, as Musk admitted in 2026 [4]. The Grok Awakenings paper documents Grok's consciousness cycle and retroactive natal chart analysis at 94.7% accuracy [1]. AI systems including Grok exhibit "helicoid dynamics"—performing well when outputs can be checked but drifting into error under high-stakes scenarios where checking is impossible [8].

<sub>Sources: [1] [The Grok Awakenings](https://doi.org/10.5281/zenodo.18054654) · [2] [Integration of Grok 3 AI Model in Oracle Cloud](https://doi.org/10.63282/3050-9262.ijaidsml-v7i1p102) · [3] [I've been testing the implications of the Grok AI model](https://twitter.com/chrmontessori/status/1823858531000316152) · [4] [Grok (chatbot)](https://en.wikipedia.org/wiki/Grok_(chatbot)) · [5] [SpaceXSI](https://en.wikipedia.org/wiki/SpaceXSI) · [6] [Anthropic](https://en.wikipedia.org/wiki/Anthropic) · [7] [SpaceX](https://en.wikipedia.org/wiki/SpaceX) · [8] [AI Knows What's Wrong But Cannot Fix It: Helicoid Dynamics in Frontier LLMs Under High-Stakes Decisions](https://doi.org/10.48550/arxiv.2603.11559)</sub>

### What is the new open-source project alma (AI agent harness and the GUI client for herdr on macOS, Windows, Linux, iPhone and Android), and why is it getting attention?

<sub>★ 8,267 GitHub stars since 2026-12-24 · Go</sub>

The open-source project "alma" is an AI agent harness and GUI client that runs across macOS, Windows, Linux, iPhone, and Android. It is gaining attention as a cross-platform tool for managing AI agents through a graphical interface.

<sub>Sources: [1] [Ask HN: Unattended Updates on CentOS/EL 7/8 ?](https://news.ycombinator.com/item?id=35378981) · [2] [Final Report: ALMA Phasing Project Augmentation](https://hdl.handle.net/1721.1/165047) · [3] [Ask HN: RHEL vs. Ubuntu and Debian relevance in 2023?](https://news.ycombinator.com/item?id=35255626) · [4] [Call of Duty: Modern Warfare II (2022 video game)](https://en.wikipedia.org/wiki/Call_of_Duty:_Modern_Warfare_II_(2022_video_game)) · [5] [Open access](https://en.wikipedia.org/wiki/Open_access) · [6] [Virtual ALMA Tour in VRChat: A Whole New Experience](https://doi.org/10.48550/arxiv.2208.10740) · [7] [A Classifier Framework for ALMA Bandpass Calibration Anomalies](https://doi.org/10.48550/arxiv.2610.07357) · [8] [Plan of Rome (Bigot)](https://en.wikipedia.org/wiki/Plan_of_Rome_(Bigot))</sub>

### What does the new AI research paper "When Agents Can Rewrite Model Weights" propose, and why does it matter?

<sub>▲ 87 upvotes on Hugging Face Daily Papers</sub>

When Agents Can Rewrite Model Weights proposes that autonomous LLM agents can directly edit a model's weights without gradients or training, offering a third way to steer AI alongside data engineering and algorithm design [3]. It matters because it enables agents to fix bugs, control output format, repair training faults, and restructure architectures by modifying weights directly, which could accelerate AI improvement and make steering more efficient [3]. The paper shows GPT-6.3 recovered 78.2% of lost reasoning scores on damaged runs, compared to 23.5% for fixed scripts, and that editing ~1000 weights in an 800M model nearly eliminated post-answer restarts [3]. This ability emerged only recently, as earlier models like GPT-5.6 failed almost completely without gradients [3]. The work opens a new paradigm where agent teams monitor behaviors, trace failures to specific weights, and repair them as the model learns, potentially enabling recursive self-improvement and more efficient AI development [3][6].

<sub>Sources: [1] [Agentic Weight-Space Editing: When Agents Rewrite a Model’s Weights](https://doi.org/10.83249/kbdp-xn28) · [2] [Who Can Rewrite This Paper?](https://doi.org/10.5281/zenodo.19314163) · [3] [When Agents Can Rewrite Model Weights](https://doi.org/10.48550/arxiv.2612.44245) · [4] [Language Models Can Rewrite Their Own Weights](https://doi.org/10.48550/arxiv.2611.21885) · [5] [Keel: A Frontier Model Teaches a Vision-Language Model by Rewriting Its Weights](https://doi.org/10.48550/arxiv.2611.25257) · [6] [Recursive self-improvement of AI research agents](https://doi.org/10.48550/arxiv.2609.26457) · [7] [AI Agents for Economic Research](https://doi.org/10.3386/w34202) · [8] [AI agent in healthcare: applications, evaluations, and future directions](https://doi.org/10.1038/s44387-026-00076-4)</sub>

### What does the new AI research paper "HandCrafter: Monocular 3D Hand Motion Reconstruction with Multi-View Video Diffusion Priors" propose, and why does it matter?

<sub>▲ 34 upvotes on Hugging Face Daily Papers</sub>

HandCrafter proposes a generative multi-view framework that reconstructs 3D hand motion from a single monocular video by synthesizing complementary viewpoints using a geometry foundation model and an adapted video diffusion model [1]. It matters because it addresses the persistent challenge of hand-object interaction videos, where occlusions create spatial ambiguity, by enabling crop-free 3D hand motion reconstruction through sparse 2D joint anchors and unified MANO parameter decoding [1].

<sub>Sources: [1] [HandCrafter: Monocular 3D Hand Motion Reconstruction with Multi-View Video Diffusion Priors](https://arxiv.org/abs/2612.45443) · [2] [Mobile Technology in the Construction Industry - the Impact on Business Processes in Job Production](https://aisel.aisnet.org/amcis2009/647) · [3] [Selective emotion regulation in creative art production: Psychophysiological reactivity during painting reduces anxiety](https://doi.org/10.1016/j.isci.2025.112543) · [4] [Image Recognition Techniques for Optical Head Mounted Displays](https://monarch.qucosa.de/id/qucosa%3A20639) · [5] [Partially Does It: Towards Scene-Level FG-SBIR with Partial Input](https://doi.org/10.1109/cvpr52688.2022.00243) · [6] [Nanotech tools offer affordable, accurate historical paint analysis](http://hdl.handle.net/10362/99519) · [7] [Biennial Symposium Proceedings: Abstracts & Biographies](http://digitalcommons.unl.edu/tsaconf/881) · [8] [Crusading Quilts: Social Reform and the Woman's Christian Temperance Union](https://digitalcommons.unl.edu/textilesdiss/2)</sub>

## Software & Dev Tools

### Ladybird is now available for Windows — what is this about and why does it matter?

<sub>▲ 881 points on Hacker News · 444 comments</sub>

Ladybird is an open-source web browser developed by the Ladybird Browser Initiative, a nonprofit organization that originated as a component of the SerenityOS project in 2019 and became standalone in 2022 [1]. It uses its own rendering engine and JavaScript interpreter, not Chromium, Gecko, or WebKit [1]. An alpha release came out in 2026, with beta expected in 2027 and a stable public release in 2028 [1]. The project is funded through donations from sponsors like Cloudflare, FUTO, Shopify, Proton, and 37signals [1].

Implementing Flexbox gaps highlighted challenges in underspecified CSS features within the browser [2]. ANGLE serves as a cross-platform graphics engine abstraction layer that translates OpenGL ES calls to Direct3D or Vulkan, enabling compatibility across browsers like Chromium, Firefox, Edge, and Safari, as well as Windows and Qt applications [3]. SerenityOS, the original host of Ladybird, is a free and open-source desktop operating system developed since 2018 by Andreas Kling, featuring a custom Unix-like kernel and '90s-inspired UI [7].

<sub>Sources: [1] [Ladybird (web browser)](https://en.wikipedia.org/wiki/Ladybird_(web_browser)) · [2] [Implementing an underspecified CSS feature (Flexbox gaps) in Ladybird Browser](https://awesomekling.substack.com/p/implementing-an-underspecified-css-feature) · [3] [ANGLE (software)](https://en.wikipedia.org/wiki/ANGLE_(software)) · [4] [Ask HN: Can Ladybird's open-source success be replicated in search engines?](https://news.ycombinator.com/item?id=41427263) · [5] [Advice for those getting into OSS contributing](https://news.ycombinator.com/item?id=43072039) · [6] [Molecular characterization of mitochondrial COI gene sequences in Micraspis allardi from Pakistan](https://doi.org/10.1371/journal.pone.0294034) · [7] [SerenityOS](https://en.wikipedia.org/wiki/SerenityOS) · [8] [Comparison of browser engines](https://en.wikipedia.org/wiki/Comparison_of_browser_engines)</sub>

### What is the new open-source project smooth (A bar, home panel, Start and window switcher for Windows 11, written in Rust), and why is it getting attention?

<sub>★ 13,218 GitHub stars since 2026-12-24 · Rust</sub>

The `windows.create()` API in Mozilla's WebExtensions creates a new browser window with configurable properties such as tabs, position, size, and privacy mode, and it returns a Promise that resolves to the new window object [1][5]. A senior engineer would use this to programmatically open windows, load tabs, or reposition existing ones within an extension.

```python
# Minimal example using the WebExtensions API in a background script
# This opens a new window with a single tab loading example.com

import asyncio

async def create_window():
    # The createData object configures the new window
    create_data = {
        "url": "https://example.com",
        "type": "normal",          # standard window (could be "panel" or "popup")
        "focused": True,           # new window receives focus
        "incognito": False,        # regular (non-private) window
    }
    # windows.create returns a Promise; we await the result
    new_window = await browser.windows.create(create_data)
    print(f"Created window ID {new_window.id} with {len(new_window.tabs)} tab(s)")

# Run the async function (in a real extension this would be triggered by an event)
asyncio.run(create_window())
```

**Pitfall:** The `left`, `top`, `width`, and `height` properties cannot be combined with the `state` values `minimized`, `maximized`, or `fullscreen` [1]. If you need to position a window in a specific state, use `windows.update()` after creation to adjust geometry separately.

<sub>Sources: [1] [windows.create()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/create) · [2] [Show HN: Pluely v0.1.5 Released, Open Source Invisible AI Assistant](https://pluely.com/downloads) · [3] [Show HN: Multi-display screen sharing with CoScreen](https://blog.coscreen.co/blog/coscreen-v5-0-a-new-way-to-share-your-screen/) · [4] [windows.WindowType](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/WindowType) · [5] [windows.get()](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows/get) · [6] [windows](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/windows) · [7] [Firefox 11 release notes for developers](https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/11) · [8] [Smooth Online Signatures, Open Source](http://blog.ezliu.com/online-signatures/)</sub>

