# Prajna — Open-Source AI Answer Engine (powered by NVIDIA NIM)

Prajna (Sanskrit: *wisdom*) is a Perplexity-style AI search engine. You ask a question in any of 6 languages. Prajna searches open data sources, ranks the passages with NVIDIA NeMo Retriever models and streams back a grounded answer, with a numbered citation on every claim.

[![CI](https://github.com/pateldixit28603/prajna-ai-search/actions/workflows/ci.yml/badge.svg)](https://github.com/pateldixit28603/prajna-ai-search/actions/workflows/ci.yml)
[![Daily](https://github.com/pateldixit28603/prajna-ai-search/actions/workflows/daily.yml/badge.svg)](https://github.com/pateldixit28603/prajna-ai-search/actions/workflows/daily.yml)
![nvidia](https://img.shields.io/badge/AI-NVIDIA%20NIM%20%2B%20NeMo%20Retriever-76b900) ![data](https://img.shields.io/badge/data-100%25%20open-blue) ![license](https://img.shields.io/badge/license-MIT-lightgrey)

### 🔴 Live: **[prajna-ai-search-l11b.onrender.com](https://prajna-ai-search-l11b.onrender.com)**. Ask it anything in English, Chinese, Hindi, Spanish, Arabic or Russian.
<sub>Free hosting: if nobody has used it for a while, the first search takes about a minute to wake the server.</sub>

![Prajna live, answering a question with NVIDIA Nemotron and cited sources](docs/live-demo.jpg)

**It runs every day without anyone touching it.** A GitHub Actions job:
- 📰 **[Prajna Daily](DIGEST.md)** is a global tech-trends digest. Each day it picks what's trending in tech from the Hacker News front page, new GitHub repos by stars, Hugging Face daily papers (or new arXiv AI papers) and tech-only Wikipedia most-read. NVIDIA NIM sorts the topics into categories (AI & ML, Chips & Hardware, Software & Dev Tools, Open Source, Security, Science & Space, Big Tech & Startups, Gadgets), with keyword rules as the fallback. Prajna then researches each topic and publishes cited answers with category filters and "why it's trending" signals ([web version](https://pateldixit28603.github.io/prajna-ai-search/)).
- 📊 **[Benchmark](EVAL.md)** re-runs a fixed set of 24 questions in English, Hindi, Roman-script Hindi, Russian, Spanish, Chinese and Arabic, across encyclopedia, academic and tech topics. It tracks answer accuracy, retrieval recall, citation coverage and validity, faithfulness and latency, with the [full history](backend/eval/results/history.csv) kept so you can see the trend.

---

## What it does

| Feature | How |
|---|---|
| **Original sources** | An *Originals* tab (and an *Original sources* button) on every answer that cites Wikipedia: for each sentence, the passage of the article that states it and **the references Wikipedia itself gives right there** (news article, book with pages, journal paper, official page), with links, archived copies, DOI / ISBN and the exact footnote. Prajna reads the article's real page (MediaWiki parse API), splits it in code at every footnote marker and resolves footnotes from Wikipedia's embedded citation data (shortened footnotes to the book in the bibliography); **NVIDIA Nemotron Rerank 8B** finds the passage that states each sentence, code adds shared words and a number check. Sentences are *Traced*, *No reference on Wikipedia*, *Citation needed* (flagged by Wikipedia's editors), *Not found* or *Already a primary source*. No model writes a reference. Shared words and numbers without NVIDIA. `POST /api/origins` |
| **Free pictures** 🆕 | A *Pictures* tab (and a *Free pictures* button) on every answer: **photos, maps and diagrams you are allowed to reuse, each with its author, licence and a ready credit line**. Prajna reads the files shown in the Wikipedia articles the answer cites (MediaWiki API, with each file's Commons record: author, licence, licence URL, description, date) plus a **Wikimedia Commons** search, and keeps only freely licensed pictures (fair-use files such as most logos, icons, audio, video and PDFs are left out and counted). **NVIDIA Nemotron Rerank 8B** orders them by fit (when NVIDIA has it up); **Nemotron 3.5 Lightning** (Bolt as backup) rates how well each one illustrates the question and which answer sentence it shows, checked in code (the picture's record and the sentence must share a word). Credit lines (title, author, source, licence) are built in code from the record; **Copy credit** keeps links when pasted into Word or Google Docs. Without NVIDIA, pictures are ordered and matched by shared words. `POST /api/pictures` |
| **Interest: why the buzz?** | An *Interest* tab (and a *Why the buzz?* button) on every answer that cites Wikipedia: **how many people are reading about it right now, and what happened on the days it spiked**. Prajna reads each cited article's daily readers for the last 90 days and its monthly readers since 2016 from the **Wikimedia Pageviews API** (human readers only). Code computes the usual day (median), this week against it (*Surging*, *Rising*, *Steady*, *Cooling*), the spikes (days far above the usual level, robust to noise, with the whole burst), the busiest month on record and the last 12 months against the 12 before. For each spike Prajna reads **Wikipedia's Current events** pages for the days around it (the news items that link to or name the article, each with its own news outlets) and the article's edits that week. **NVIDIA Nemotron Rerank 8B** orders the news items; **Nemotron 3.5 Lightning** (Bolt as backup) writes one *Most likely why* line per spike, only from the numbered news items, checked in code (real items, at least one news item, no new numbers). Without NVIDIA the news is shown as recorded. `POST /api/interest` |
| **Held up? (later research)** 🆕 | A *Held up?* tab (and a *Has it held up?* button) on every answer that cites a research paper (OpenAlex or arXiv): **what later research says about the papers behind the answer**. Prajna finds each paper's OpenAlex record (the published version preferred over the arXiv preprint) and shows whether it was **retracted**, whether it is **published** in a journal or conference or a **preprint only**, its citations per year and a free full-text link. It then reads the works that **cite** it (OpenAlex `cites:` filter: the most cited, the recent ones, and those talking of retraction, correction, replication or limitations). **NVIDIA Nemotron Rerank 8B** picks the ones closest to what the answer uses the paper for; **Nemotron 3.5 Lightning** (Bolt as backup) says whether each one *confirms*, *builds on*, *questions* or only *mentions* it, quoting the abstract's own words (a stance whose quote isn't really in the abstract is not shown). Each paper is *Retracted*, *Questioned by later work*, *Holding up*, *Widely cited* or *Too early to tell*, decided in code. `POST /api/heldup` |
| **Edit watch** 🆕 | An *Edit watch* tab (and a *Recently edited?* button) on every answer that cites Wikipedia: was the text behind each sentence **edited in the last 30 days**, and is the article **being fought over**? Prajna reads each cited article's last 30 days of edits from the MediaWiki API (time, size, edit summary, revert tags, protection, dispute and current-event tags) and the wikitext of today's version and of the version from 30 days ago. **NVIDIA Nemotron Rerank 8B** finds the sentence of today's article that states each answer sentence; code then looks it up in the old version (word 3-grams + every number): *Unchanged for 30 days*, *Edited recently* (with what it said before and which figures changed), *New in the last 30 days* or *Not found*. Each article is *Quiet*, *Active*, *Busy* or *Contested* (editors undoing each other, vandalism reverts not counted), computed in code; **Nemotron 3.5 Lightning** (Bolt as backup) sums up what editors changed, only from their edit summaries, each point linked to its edits. Links to every change since then. `POST /api/editwatch` |
| **Find sources** | On the *Fact-check* page (`/#cite`), switch to **Find sources** and paste a sentence from your essay or report. Prajna searches Wikipedia, OpenAlex and arXiv (Nemotron plans the searches, Rerank 8B picks passages when NVIDIA has it up), **Nemotron Lightning** says for every passage whether it backs your sentence, says otherwise or is only on the topic, and every reference is formatted **in code from the source's own record** in **APA 7, MLA 9, Chicago, Harvard or BibTeX**, with your sentence returned with in-text citations and a ready reference list. No model writes a title, an author or a DOI, so references can't be made up. Without NVIDIA the closest sources are still listed with ready citations, marked as not judged |
| **Quote check** | On the *Fact-check* page (`/#factcheck`), switch to **Quote**, paste a quote and who it's credited to (or *"quote — Name"*). Prajna looks it up on **Wikiquote**: the speaker's page, Wikiquote's search and up to 3 pages **Nemotron Lightning** suggests (only names to look up). Every page is split into its sections (Quotes, Disputed, Misattributed, Quotes about ...) and quote entries with their source lines; code matches the quote on runs of words, **Rerank 8B** orders the closest entries when NVIDIA has it up, and Nemotron says whether a loose match is the same saying reworded. The verdict (**Sourced quote / Misattributed / Unverified attribution / Said about them / Not found under X / No record found**) comes from the section the entry sits in, with the recorded wording (differences highlighted) and its source |
| **Check a text** | On the *Fact-check* page (`/#factcheck`), switch to **Whole text** and paste a paragraph, an article or another chatbot's answer (up to 4,000 characters). Nemotron Lightning lists every checkable claim with the exact words it comes from; code keeps a claim only if those words are in your text and it adds no new numbers or facts. Each claim then gets a full fact-check (Rerank 8B passages, stances by Nemotron, verdict counted in code), and your text comes back marked green / red / amber with a report such as *"3 of 4 claims supported · 1 contradicted"*. Without NVIDIA the most checkable sentences are checked and shown with their evidence |
| **Update check** 🆕 | *Is this answer still true?* An *Update check* tab (and a *Still true?* button) on every answer, and a *Check for updates* card on every shared link: the same question goes through the full pipeline again today (Nemotron plans, the open sources are searched again, Embed 1B + Rerank 8B rank, **Nemotron 3.5 Lightning** writes a fresh cited answer without seeing the old one). **NVIDIA Nemotron Rerank 8B** and shared words match the two answers point by point (citations compared by page address), and every point is *Still says this*, *Changed* (same topic, different figures, shown *Then* vs *Today* with both sources), *No longer said* or *New today*. Sources are compared too (still used, new, not used today) and, for answers made on the server, how much of each kept page's text was edited since. `POST /api/updatecheck` (`{turn_id, thread_id}` or `{snapshot}`) |
| **Ask these sources** | Under every answer, a box to ask a follow-up that **only that answer's sources** may answer: no new web search. BM25 and shared words pick candidate passages from the text Prajna read from each source, **NVIDIA Nemotron Rerank 8B** reorders them by meaning, and **Nemotron 3.5 Lightning** answers from the best 6 with a `[n]` on every sentence, or says *These sources don't say* (with a *Search the web for it* button). Every sentence is then checked in code against its source (shared words and every number); one the source doesn't back is removed and listed, and each kept sentence shows the source's own words under it. Without NVIDIA the best matching source sentences are quoted as they are. `POST /api/asksources` |
| **Source mix: independent voices** | The *Sources* tab of every answer (and a *Source mix* button) now says how independent the sources really are. Each source gets a kind (encyclopedia, research paper, docs, Q&A, community, web) and an origin in code (a Wikipedia edition, a paper's lead author, the website that published it); **NVIDIA Nemotron Embed 1B** compares the passages of every pair of sources, and two that are near-identical, or share long runs of identical words, are marked as echoes. Same origin or echo = one voice. **NVIDIA Nemotron Rerank 8B** then reads every point of the answer against every passage, cited or not, so each point shows how many independent voices back it: *2+ independent voices*, *One voice* or *Not clearly backed*, plus sources that back a point the answer didn't cite. A *Corroborated* score sums it up. Identical wording and shared words only without NVIDIA. `POST /api/sourcemix` |
| **Second opinion** | A *Second opinion* tab (and button) on every answer: a second, independent NVIDIA model (**Nemotron 3 Ultra** first, then **Nemotron 3.5 Super VL** and **Nemotron 3 Nano Omni**, then the Nemotron model that did not write the answer) answers the same question from the same numbered passages without seeing the first answer. **NVIDIA Nemotron Rerank 8B** matches the two answers point by point, code adds shared words and compares the numbers, and every point is marked *Both say this*, *They differ* (same topic, different figures, shown side by side with both citations) or *Only one says it*, with a consensus score. Without NVIDIA the second opinion is the sources' own sentences. `POST /api/secondopinion` |
| **Easy read** | An *Easy read* tab (and button) on every answer: the same answer in short sentences and everyday words, at two levels (*Simple*, *For a child*). **NVIDIA Nemotron 3.5 Lightning** (Bolt as backup) rewrites it and names the answer sentence(s) each new sentence comes from; code removes any sentence with a number or a name that is not in the answer, or that can't be traced; **NVIDIA Nemotron Rerank 8B** checks and corrects each trace. Every sentence keeps the `[n]` sources of the sentences it comes from (tap it to see them), left-out points are listed, and the Flesch-Kincaid reading grade before and after is computed in code. Long sentences are split in code without NVIDIA. `POST /api/easyread` |
| **Coverage: what's missing** | A *Coverage* tab (and a *What's missing?* button) on every answer. **NVIDIA Nemotron** (Bolt, with Lightning standing in) lists the 3-6 parts a complete answer to the question needs, from the question alone, never from the answer. **NVIDIA Nemotron Rerank 8B** then reads each part against every passage Prajna retrieved and every sentence of the answer, using the question's own match as the yardstick; code adds the share of the part's own words. Each part is *Answered* (with the sentence, its `[n]` and the source's words), *No source* (the answer says it, no passage backs it), *Left out* (a source covers it, the answer skipped it, with the quote) or *Not covered* (nothing found yet), plus a 0-100 coverage score and a *Search this* button for every open part. Planned search queries and shared words without NVIDIA. `POST /api/coverage` |
| **Citation check** | A *Citations* tab (and a *Check citations* button) on every answer audits each `[n]`: does the cited source really back the sentence it is attached to? **NVIDIA Nemotron Rerank 8B** reads every sentence against every passage Prajna retrieved; code adds the share of words in common and checks that every number in the sentence (years, amounts) is really in the source. Each sentence gets *Backed*, *Partly backed* or *Not found in source* with the source's own words, a missing number is named (*36,000 is not in the text Prajna read*), and when another retrieved source backs a sentence much better, it is suggested (*A better source for this sentence: [5]*). A 0-100 support score sums it up. Word overlap and numbers only without NVIDIA. `POST /api/citecheck` |
| **Trends** 🆕 | A *Trends* tab on every answer charts the numbers behind it over time, straight from **Wikidata's record**: population, GDP, inflation, life expectancy, revenue, profit, employees, market value, visitors and more, one point per dated statement, each with the reference Wikidata gives (World Bank, an annual report, a census). Ask *"India vs China population"* and both countries share one chart. **NVIDIA Nemotron Rerank 8B** picks the item the question is about (Apple Inc., not the fruit) and orders the measures by relevance; the names in the question are looked up by their exact Wikipedia title. Code computes the trend (*Rose 220% from 1960 to 2023, about 1.9% a year; highest in 2020*) and checks the answer's own figures against the record for the same year (*Matches* / *Differs from Wikidata*), drawn on the chart as ◇. Hover for any year, click for its source, Table view and Copy CSV. Word overlap without NVIDIA. `POST /api/trends` |
| **Connections** | A *Connections* tab on every answer: the people, companies, places and works the answer names, drawn as a graph and linked by **Wikidata's own statements** (*Nvidia · founded by · Jensen Huang*, *CEO since 1993*), not by the model. Nemotron 3.5 Bolt only finds the names (code keeps only words that are really in the answer), Rerank 8B picks the right Wikipedia page for ambiguous names and orders the links by relevance to the question, and every link says whether a sentence of the answer states it too (with its `[n]` sources) or is extra context, with a link to the Wikidata statement. One small Wikidata SPARQL query (the item API is the fallback); text rules find the names without NVIDIA. `POST /api/connections` |
| **Key terms** | Every answer explains its own jargon. Nemotron 3.5 Bolt picks the specialist terms (code keeps only words that are really in the answer); each is defined by the **opening sentences of its Wikipedia article**, not by the model's memory, and NVIDIA Rerank 8B reads the sentence that uses the term to pick the right page (*Transformer* in an AI answer is the deep-learning architecture, not the electrical device). The terms are underlined in the answer (hover or tap for the definition) and listed in a *Key terms* panel with *Ask about it*. Without NVIDIA, acronyms, bold words and Wikipedia sources are used. API: `POST /api/glossary` |
| **Mind map** | A *Mind map* tab on every answer: the answer's key facts grouped into 3-5 coloured branches around the topic, drawn as a left-to-right tree (an outline on phones). Click any fact to see the **exact words from its source** that back it, with a link. Nemotron 3.5 Lightning groups the facts; code keeps a fact only if its quote is really in the cited passage and its numbers, names and key words are backed by it; NVIDIA Rerank 8B orders the branches by relevance to the question. *Copy outline* gives Markdown with source links. Without NVIDIA, one branch per source holds the answer's sentences that cite it. API: `POST /api/mindmap` |
| **Places map** | A *Map* tab on every answer: each real place the answer names, pinned on an OpenStreetMap map and numbered in the order the answer mentions them. Every pin shows the sentence that names it with its `[n]` sources, a one-line reason it matters, straight-line distance from the first place, coordinates and links to Wikipedia, OpenStreetMap and Wikidata. Nemotron 3.5 Bolt lists the places; code keeps only names that are really in the answer; Wikipedia gives the coordinates and NVIDIA Rerank 8B settles ambiguous names (Paris, France vs Paris, Texas). Without NVIDIA, places come from the Wikipedia sources and "in/at/near X" phrases. API: `POST /api/places` |
| **Quiz me** | A *Quiz* tab and a *Quiz me* button on every answer: up to 5 multiple-choice questions on its key facts. After each pick you see right or wrong, a short explanation and the **exact quote from the source** that proves the right option, with a link. Nemotron Lightning writes the questions; code keeps only those whose quote is really in the cited passage and whose right option is backed by it (numbers must match), and shuffles the options. Without NVIDIA, fill-in-the-blank questions are built in code from the answer's cited numbers. API: `POST /api/quiz` |
| **Laptop intro & 3D home** 🆕 | The site opens like a laptop (lid opens, screen boots, camera flies in; once per session, skippable, off for reduced motion). The home page has a draggable 3D orbit of open sources and NVIDIA models around a NIM core, a fanned deck of tool cards (hover to fan, click to bring forward), light beams along the answer pipeline, and a live search-progress panel. CSS and SVG only, with a *Calm motion* switch in ⌘K |
| **Voice mode & new light design** 🆕 | *Talk to Prajna* (or **V**): ask out loud, hear a short, conversational answer (written by Nemotron Bolt) in a human-sounding **NVIDIA Magpie TTS** neural voice (Aria or Leo; English, Hindi, Chinese, Spanish, Arabic), and keep talking hands-free. A **Listen** button reads any answer aloud (citations and code skipped, 4 speeds), and a mic in every search box dictates your question. Speech recognition runs in the browser (Web Speech API); the browser's own voice is the backup. Light theme by default with a Light / Dark / Auto switch, a ⌘K command menu and *Surprise me*. APIs: `POST /api/speak`, `POST /api/tts` |
| **Freshness check** 🆕 | Every answer gets a *Freshness check* panel: how fast this kind of answer goes stale (*Stable*, *Changes over years*, *within months*, *daily*, rated by Nemotron Bolt), which statements describe something that changes over time, and for each one the date of the newest source it cites, marked *Current* or *Check for updates*. Plus when the answer was made, the newest and oldest source, an age bar of all sources, and every source's date (Wikipedia/MDN last edit, publish date for papers and posts). Dates and verdicts are counted in code; keyword rules take over without NVIDIA. API: `POST /api/freshness` |
| **Public scorecard** 🆕 | A *Scorecard* page (`/#scorecard`, also the *Scorecard* button next to the NVIDIA status, the sidebar and the home page). Prajna's own daily benchmark, in the app: answer accuracy, retrieval recall, citation coverage and validity, faithfulness and speed, each with the change since the last run and a trend chart over every run; all 24 test questions with pass / warning / fail, what each must mention and an **Ask now** button to rerun it live; results by kind of question; and today's live health check of every NVIDIA model, data source and feature. The server reads the newest results from GitHub (cached 30 min) and falls back to the copy in the build. No model calls. API: `GET /api/benchmark` |
| **Share & export (signed permalinks)** 🆕 | A *Share* button on every answer gives a link that **carries the whole answer** (question, answer, numbered sources with their passages, which NVIDIA model did each step, what was checked, and when), compressed into the link itself, so it keeps working after the server restarts. Prajna **signs** it (HMAC-SHA256): whoever opens it sees *Verified: unchanged* or a warning that the text was edited. Also **Download Markdown** (every `[n]` links to its source) and **Save as PDF** (a clean, light print layout with sources and an "as of" date) |
| **Perspective map** 🆕 | A *Perspectives* page (`/#perspectives`). One topic, read in the English, Chinese, Hindi, Spanish, Arabic and Russian Wikipedias: which editions cover it, where they differ (English paraphrase + each edition's own words, every quote looked up in the original), what they all agree on, what each one leads with, and the years each opening mentions. Nemotron Lightning compares all six in one call; quotes and years are checked in code |
| **Debate mode** 🆕 | A *Debate* page (`/#debate`). Two Nemotron agents argue for and against a motion from the same 10 reranked passages, then rebut each other. Every point is checked against the passage it cites (backed / weakly cited / no evidence) and the verdict is counted in code, not declared by a model |
| **Answer → infographic** 🆕 | An *Infographic* button on every answer: Nemotron Bolt picks the headline numbers and key points, every number is checked against its cited passage (unfound ones are dropped), and the browser draws a shareable card with the sources on it (Download PNG) |
| **Fact card (Wikidata)** 🆕 | Answers about one specific thing (a company, person, place, building, mission, software…) get a **fact card** under the answer: picture, description and the key structured facts from Wikidata (CC0): founded, founders, CEO, headquarters, employees, population, elevation, developer, license and more. Each fact shows the reference Wikidata gives for it ("imported from Wikipedia" doesn't count) and an *as of* year for figures that change. The card is **checked against the answer**: dates and figures the answer gives are marked *Answer matches* or *Answer says 1994* (Wikidata: 1993). Nemotron Rerank 8B picks the entity from the Wikipedia pages the answer read; the rest is plain Wikidata JSON, cached with the answer |
| **Code answers in Search** 🆕 | Coding questions (auto-detected in *All*, or pick the *Code* focus) also search the official docs (MDN Web Docs) and Stack Overflow questions that have an **accepted** answer. Nemotron answers with cited explanations plus one minimal runnable example. JavaScript and HTML examples get a **Run / Preview** button that executes them in a sandbox in your browser (no network), with the console output shown under the code. Citations, evidence, translations and the Glass box skip code, so `arr[1]` is never mistaken for source 1 |
| **Code review** 🆕 | A *Review code* page (`/#code`). Paste up to 400 lines and get what the code does (with a clickable line-by-line walkthrough), a bug list and a fix. Python's real parser (`ast`) and rule checks (mutable defaults, `is` with literals, bare `except`, `eval`, `shell=True`, unused imports; `==`/`var`/`innerHTML`/`eval` for JS/TS; bracket balance for brace languages; hard-coded keys everywhere) run first, each linked to the official docs. Nemotron must quote the code for every finding; Prajna finds the quote in the file, corrects wrong line numbers and drops findings about code that isn't there. The fix is re-parsed and re-scanned ("6 issues → 0") and shown as a diff |
| **Prajna Build (websites)** 🆕 | A *Build site* page (`/#build`). Describe a website in a sentence and get one self-contained HTML file with a live preview (desktop / tablet / phone). Prajna researches the topic first (Bolt + Embed 1B + Rerank 8B), so the facts on the page are real and link to a Sources section. Nemotron writes the code, then Prajna checks it in code (viewport, headings, alt text, labels, external requests, broken source links, cut-off files) and gives a score. Edit by typing, keep versions, download the .html |
| **Source agreement** 🆕 | An *Agreement* tab on every answer. Each key claim is checked against every source: a headline ("Sources disagree on 1 of 5 claims"), an agreement meter, a *Where sources disagree* panel quoting both sides with highlighted passages, and a claim × source matrix (✓ same / ✗ different / · silent). Nemotron Lightning labels the whole matrix in one call; the verdicts and score are counted in code. Runs on demand and is cached with the answer; without NVIDIA it falls back to word overlap and says it can't detect disagreement |
| **Timeline mode** 🆕 | A *Timeline* page (`/#timeline`). Name a topic (or search "History of the Internet" and tap *See as a dated timeline*) and get its key events in date order, each cited. Bolt plans, Embed 1B + Rerank 8B pick 10 passages, Nemotron Lightning pulls out the dated events, and code parses and sorts the dates, removes invented citations and checks that every event's year really appears in the passage it cites (*date in source* vs *date not in source*). Long gaps are marked, years are highlighted in the sources, Copy as Markdown included |
| **Compare mode** 🆕 | A *Compare* page (`/#compare`). Name two things (or search "CUDA vs OpenCL" and tap *See as a cited table*) and get a side-by-side table where every cell links to the passage it came from. Each side is researched separately (Bolt plans, Embed 1B + Rerank 8B rank), Nemotron Lightning fills 4-6 aspects (or the ones you name), and code removes invented citations and marks every cell as cited, uncited or not in sources. Copy as Markdown included |
| **Glass-box mode** 🆕 | A *Glass box* tab on every answer shows exactly how it was made: the queries Nemotron Bolt planned, what each open source returned (and which ones failed), the passage count, Embed 1B and Rerank 8B with their timings, the reranker's top 8 passages with scores and whether the answer cited them, which model wrote the answer (and whether the backup took over), time to first word, the number of NVIDIA calls and every fallback. Built from data the pipeline already has, so it adds no model call and is saved with the thread |
| **Fact-check mode** 🆕 | A *Fact-check* page (`/#factcheck`). Paste a claim and get **Supported / Contradicted / Disputed / Not enough evidence**, a source-agreement meter, and the evidence for and against side by side. Rerank 8B picks the most relevant passages, Nemotron Lightning labels each one (supports / contradicts / not decisive) with a reason, and the verdict is counted from those labels in code, not written by the model |
| **Evidence view** 🆕 | Hover or tap any `[n]` citation to see the exact passage Prajna read from that source, with the supporting sentence highlighted and how many of the claim's key words it contains. Works in every answer language and in saved threads |
| **Answer in 6 languages** | One click re-renders any answer in English, 简体中文, हिन्दी, Español, العربية (right-to-left) or Русский with the NIM LLM. No new search, and every `[n]` citation is checked and restored so it points at the same source. Pick the language before searching too (auto-detected from the script by default); non-English questions also search that language's Wikipedia (ru/zh/hi/es/ar). The choice is saved with the thread |
| **Prajna Studio (create images)** | A dedicated *Create image* page (`/#create`). Type a command in any language, pick one of 9 styles and a shape. **Best of 3:** Nemotron 3.5 Lightning (Bolt as backup) writes three different detailed takes (faithful / another angle / another light), NVIDIA FLUX.2 klein paints all three in parallel, and an NVIDIA vision model (**Nemotron 3.5 Super VL**; NV-CLIP where offered) scores each image for match and visible defects and shows the best first; the other two stay one tap away. With `GEMINI_API_KEY` set, Google Gemini paints a single take instead (better text, faces and hands; FLUX is the backup). Includes a gallery, full-size preview, variations, download and saved history. `IMAGE_TAKES` (1-4) sets the number of takes |
| **Research mode** 🆕 | A *Research* tab on every answer: key, foundational (most-cited) and rising papers with citation counts and free full-text links, a "read next" list, and a publications-per-year timeline, all from OpenAlex (CC0) |
| **Conversational search** | Threads with follow-ups; the LLM rewrites "its price?" into a standalone query |
| **Open data sources** | Wikipedia (any language, auto-Hindi for Devanagari), OpenAlex (250M+ papers, CC0), arXiv, Hacker News, plus your own local index |
| **Hybrid retrieval** | BM25 (lexical) ⊕ NVIDIA `nemotron-3.5-embed-1b` embeddings (semantic), fused with Reciprocal Rank Fusion |
| **Neural reranking** | NVIDIA `nemotron-3.5-rerank-8b` cross-encoder picks the best passages |
| **Grounded answers** | NVIDIA Nemotron LLM streams Markdown answers with `[n]` citations (reasoning `<think>` blocks are filtered out) |
| **Focus modes** | All · Encyclopedia · Academic · Tech · Code · My index |
| **Local knowledge base** | Ingest the Simple-English Wikipedia dump, chosen Wikipedia articles, or your own `.md/.txt/.jsonl` |
| **Runs anywhere** | Hosted NVIDIA API (no GPU) **or** fully self-hosted NIM containers on your own GPU |
| **Graceful degradation** | No key? It still works in *extractive mode* (cited sentence extraction) |

## Architecture

```mermaid
flowchart LR
    U[User / React UI] -- SSE stream --> API[FastAPI /api/search]
    API --> P1[1. Query planning<br/>NIM fast LLM]
    P1 --> P2[2. Parallel fan-out]
    P2 --> W[Wikipedia] & OA[OpenAlex] & AX[arXiv] & HN[Hacker News] & LI[(Local index<br/>BM25 + vectors)]
    W & OA & AX & HN & LI --> P3[3. Chunk passages]
    P3 --> P4[4. Hybrid rank<br/>BM25 ⊕ NeMo embeddings · RRF]
    P4 --> P5[5. NeMo reranker]
    P5 --> P6[6. Nemotron LLM<br/>cited answer, streamed]
    P6 --> P7[7. Follow-up questions]
    P7 --> DB[(SQLite threads)]
```

```
prajna/
├── backend/
│   ├── app/
│   │   ├── main.py            FastAPI app, SSE search endpoint, threads API, serves built UI
│   │   ├── pipeline.py        the 7-stage answer engine
│   │   ├── nvidia.py          NIM client: chat stream, embeddings, rerank, <think> filter
│   │   ├── prompts.py         all prompts in one place
│   │   ├── fallback.py        extractive answers when no NVIDIA endpoint is configured
│   │   ├── store.py           SQLite conversation history
│   │   ├── ratelimit.py       per-IP sliding-window limiter
│   │   ├── sources/           wikipedia.py, openalex.py, arxiv.py, hackernews.py
│   │   └── retrieval/         bm25.py, fusion.py (RRF, cosine, MMR), text.py, local_index.py
│   ├── scripts/ingest.py      build the local open-data index
│   ├── eval/                  benchmark questions, run_eval.py, results/history.csv
│   └── tests/                 19 tests, all NVIDIA + network calls mocked
├── frontend/                  React 18 + TypeScript + Tailwind v4
├── deploy/docker-compose.gpu.yml   self-hosted NIM LLM + embed + rerank on your GPU
├── docker-compose.yml         app with hosted NVIDIA API
└── Dockerfile                 multi-stage: builds UI, serves it from FastAPI
```

## Quick start (local dev)

**Requirements:** Python 3.11+, Node 20+, and a free NVIDIA API key from [build.nvidia.com](https://build.nvidia.com). Click a model, then **Get API Key**. The key starts with `nvapi-`.

```bash
cp .env.example .env              # paste your NVIDIA_API_KEY
make install                      # venv + npm install
make dev-api                      # terminal 1 -> http://localhost:8000
make dev-web                      # terminal 2 -> http://localhost:5173
```

Optional: build a local knowledge base.

```bash
make ingest-demo                                                  # a few full Wikipedia articles
cd backend && .venv/bin/python -m scripts.ingest hf-wikipedia --limit 20000   # Simple English Wikipedia dump (Hugging Face)
cd backend && .venv/bin/python -m scripts.ingest files ~/my-notes            # your own .md/.txt/.jsonl
```

## Deploy (live link, auto-updates from GitHub)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/pateldixit28603/prajna-ai-search)

`render.yaml` sets up a free Render web service from this repo's Dockerfile. Render redeploys on every push to `main`. Enter `NVIDIA_API_KEY` when Render asks for it. `OPENALEX_API_KEY` is optional but recommended: OpenAlex (Academic search and Research mode) has required a free API key for steady use since February 2026 (get one at openalex.org). Free instances sleep when idle, so the first request after a while takes about a minute.

After each push, the **Live site check** workflow (`.github/workflows/deploy.yml`) waits until the live `/api/health` reports the new commit in `version`, and fails if Render didn't deploy it. To make every push trigger a deploy even when Render's auto-deploy is off, add the service's Deploy Hook URL as the repository secret `RENDER_DEPLOY_HOOK_URL`. If you deploy to a new URL, update `SITE` in that workflow.

## Project conventions

- All website/UI text is in English: labels, placeholders, examples, buttons and messages. Answers can still be shown in the 6 answer languages, and the language picker uses English names (Chinese, Hindi, …).
- Keep the UI professional and consistent: dark theme, NVIDIA green accent, and a layout that works at phone width.
- Exactly 6 answer languages: English, Chinese, Hindi, Spanish, Arabic and Russian. Hinglish was removed on the owner's request (2026-12-02) and must not come back; Roman-script Hindi questions are answered in English.
- Product direction (owner, 2026-12-02): work like other search engines, but keep adding what Claude, ChatGPT, Perplexity and Google don't offer by default, and say in the CHANGELOG which gap each feature fills. Prajna must also be good at real coding and building websites, so keep improving **Prajna Build** (`/#build`). Done: the `build:html` probe and **Code review** (`/#code`, explain + find bugs for pasted code). Also done: code answers in Search (MDN + Stack Overflow accepted answers, runnable JS/HTML examples). Next up: multi-page sites; one-click publish of a built site to a shareable link.

## Production (Docker)

```bash
docker compose up --build                                   # hosted NVIDIA API, no GPU needed
docker compose -f deploy/docker-compose.gpu.yml up --build  # 100% self-hosted on your NVIDIA GPU
```

The GPU stack runs three NIM containers (`llama-3.1-8b-instruct`, `llama-3.2-nv-embedqa-1b-v2`, `llama-3.2-nv-rerankqa-1b-v2`). It needs the NVIDIA Container Toolkit and an NGC key. The app talks to them over the same OpenAI-compatible APIs, so you don't change any code. Only the env vars change.

## Where NVIDIA is used

| Stage | Model (default, configurable) | Endpoint |
|---|---|---|
| Query planning + follow-ups | `nvidia/nemotron-3.5-bolt-e4b` | `POST /v1/chat/completions` |
| Answer generation (streaming) | `nvidia/nemotron-3.5-lightning-30b-a3b` | `POST /v1/chat/completions` (`stream: true`) |
| Passage + query embeddings | `nvidia/nemotron-3.5-embed-1b` | `POST /v1/embeddings` (`input_type: query/passage`) |
| Fact card entity match | `nvidia/nemotron-3.5-rerank-8b` (word overlap without NVIDIA) | `POST /v1/ranking` |
| Timeline events | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) | `POST /v1/chat/completions` |
| Code review (explain, findings, fix) | `nvidia/nemotron-3.5-lightning-30b-a3b` (`CODE_MODEL`; backups: answer model, Bolt) | `POST /v1/chat/completions` |
| Compare tables | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) | `POST /v1/chat/completions` |
| Quiz questions | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) | `POST /v1/chat/completions` |
| Mind map: group facts / order branches | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) / `nvidia/nemotron-3.5-rerank-8b` | `POST /v1/chat/completions` / ranking |
| Citation check: score each sentence against its sources | `nvidia/nemotron-3.5-rerank-8b` | ranking |
| Original sources: find the Wikipedia passage that states each sentence | `nvidia/nemotron-3.5-rerank-8b` (word overlap without NVIDIA) | ranking |
| Edit watch: find the article sentence behind each answer sentence; sum up the edit summaries | `nvidia/nemotron-3.5-rerank-8b`; `nvidia/nemotron-3.5-lightning-30b-a3b` (Bolt as backup) (word overlap / largest edits without NVIDIA) | ranking, chat |
| Trends: pick the item and order the measures for the question | `nvidia/nemotron-3.5-rerank-8b` | ranking |
| Key terms: pick terms / pick the right page | `nvidia/nemotron-3.5-bolt-e4b` (backup: Lightning) / `nvidia/nemotron-3.5-rerank-8b` | `POST /v1/chat/completions` / ranking |
| Places map: find places / pick the right page | `nvidia/nemotron-3.5-bolt-e4b` (backup: Lightning) / `nvidia/nemotron-3.5-rerank-8b` | `POST /v1/chat/completions` / ranking |
| Quote check (pages to look up, reworded-quote judge) | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) | `POST /v1/chat/completions` |
| Find sources (does each passage back your sentence?) | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) | `POST /v1/chat/completions` |
| Fact-check stance labels | `nvidia/nemotron-3.5-lightning-30b-a3b` (backup: Bolt) | `POST /v1/chat/completions` |
| Reranking | `nvidia/nemotron-3.5-rerank-8b` | hosted `…/retrieval/…/reranking` or local `/v1/ranking` |

Hosted models get retired over time. The daily job runs `python -m scripts.nim_check`, which probes every configured endpoint, discovers the live catalog and records what works in [`nim_status.json`](backend/eval/results/nim_status.json). Retired endpoints are skipped automatically by a circuit breaker, so a retired model never breaks search.

You can swap in a bigger answer model by setting `LLM_MODEL`, for example `nvidia/nemotron-3-ultra-550b-a55b`. Any chat model listed at build.nvidia.com works. If the answer model fails before writing anything (a timeout or an outage), Prajna retries once with `LLM_BACKUP_MODEL` (default: Nemotron 3.5 Bolt), and only then falls back to an extractive answer. When NVIDIA reports a hosted model as unavailable (for example *DEGRADED function cannot be invoked*, or retired), Prajna skips it for 10 minutes (`LLM_DOWN_SECONDS`) and the other Nemotron model stands in for every task it did; `LLM_SPARE_MODELS` (default: Nemotron 3 Ultra) is the last resort if both are down. A model that is up but very slow is handled too: query planning and follow-up questions ask the other Nemotron model as well if the fast model is silent for 3.5 s (`LLM_HEDGE_SECONDS`) and take the first good reply, and a model that times out twice within 5 minutes (`LLM_SLOW_STRIKES`, `LLM_SLOW_WINDOW`) is skipped for 5 minutes (`LLM_SLOW_SECONDS`). `/api/health` shows which models are down under `model_status`.

## API

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | NVIDIA status, models, local-index stats, focus modes |
| `POST` | `/api/search` | `{query, focus, thread_id?}` → **SSE** events: `status`, `lang`, `queries`, `sources`, `token`, `replace`, `evidence`, `followups`, `trace` (Glass-box mode), `done`, `error` |
| `POST` | `/api/factcheck` | `{claim, focus?, lang?}` → verdict, confidence, stance counts, agreement, summary, evidence (stance + reason + passage per source), models, timings |
| `POST` | `/api/quotecheck` | `{quote, author?}` → verdict (sourced / misattributed / disputed / about / elsewhere / not_found), label, headline, matches (Wikiquote page, section, recorded wording, source lines, wording diff, similarity), pages_checked, models, timings |
| `POST` | `/api/cite` | `{text, focus?: all\|academic\|wiki, lang?}` → status, headline, references (support, kind, title, authors, year, venue, DOI, passage, Nemotron reason, citations in apa/mla/chicago/harvard/bibtex, in-text), cited_text per style, counts, models, timings |
| `POST` | `/api/textcheck` | `{text, focus?, lang?}` → claims (quote, restated claim, offsets, full fact-check result each), summary (counts per verdict, score, headline), dropped, mode, models, timings |
| `POST` | `/api/compare` | `{a, b}` or `{query: "A vs B"}`, plus `focus?, lang?, aspects?` → rows (aspect + cited cell per side), summary, coverage, evidence tagged by side, models, timings |
| `POST` | `/api/quiz` | `{turn_id, thread_id, refresh?}` → up to 5 multiple-choice questions on a stored answer, each with the source `[n]` and the quote that proves the right option; mode `nvidia` or `extractive` (cached on the answer) |
| `POST` | `/api/share` | `{turn_id, thread_id, lang?}` → signed snapshot of a stored answer (for a `/#s=…` link) + Markdown export |
| `POST` | `/api/share/verify` | `{snapshot}` → `verified` / `modified` / `unsigned` / `unknown`, + Markdown |
| `GET` | `/api/threads` | recent threads |
| `GET` | `/api/threads/{id}` | full thread with turns, sources, timings |
| `DELETE` | `/api/threads/{id}` | delete thread |

Interactive docs: `http://localhost:8000/docs`.

## Tests and benchmark

```bash
make test                                        # 20 tests: parsers, BM25, RRF, MMR, chunker, <think> filter,
                                                 # NVIDIA path (mocked), SSE API, threads, digest + eval jobs
cd backend && python -m eval.run_eval            # live benchmark -> EVAL.md
cd backend && python -m scripts.daily_digest     # today's digest -> DIGEST.md + site/
```

To switch the daily job from extractive mode to full NVIDIA NIM answers, add a repository secret named `NVIDIA_API_KEY` under *Settings → Secrets and variables → Actions*. Add an `OPENALEX_API_KEY` secret the same way so the benchmark's academic questions keep working.

## Data sources and licenses

| Source | License | Notes |
|---|---|---|
| Wikipedia | CC BY-SA 4.0 | Attribution is shown in the source cards. Set `CONTACT_EMAIL` per the Wikimedia User-Agent policy |
| OpenAlex | CC0 | Uses the polite pool via `mailto` |
| arXiv | per-paper | API terms: keep request rates low |
| Hacker News (Algolia) | public API | |

## Roadmap ideas

- Swap the NumPy vector store for Milvus with NVIDIA cuVS (GPU vector search) above roughly 1M chunks
- Add NemoGuard content-safety and jailbreak-detection NIMs as input/output rails
- Image search via Wikimedia Commons; multimodal answers with a VLM NIM
- Redis-backed rate limiting and caching for multi-instance deploys
- User accounts and shareable thread links
