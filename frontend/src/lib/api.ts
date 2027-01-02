export type Source = {
  id: string;
  n: number;
  title: string;
  url: string;
  domain: string;
  snippet: string;
  source: string;
  published?: string | null;
  authors: string[];
  extra: Record<string, unknown>;
};

/** The passage behind one [n] citation: the k-th occurrence of [n] in the answer. */
export type Evidence = {
  n: number; k: number; claim: string; passage: string; highlight: [number, number] | null;
  overlap: number; matched: string[]; cut_before: boolean; cut_after: boolean;
};

export type Turn = {
  question: string;
  answer: string;
  sources: Source[];
  followups: string[];
  queries: string[];
  status: string;
  stage: "planning" | "reading" | "writing" | "done" | "error";
  warnings: string[];
  meta?: { total?: number; ttft?: number; nvidia?: boolean; timings?: Record<string, number>; lang?: string; kind?: string; model?: string | null };
  error?: string;
  /** language the answer was written in (detected from the question, or chosen) */
  lang?: string;
  /** stored turn id, used to cache translations server-side */
  turnId?: number;
  /** answer re-rendered in other languages, keyed by language code */
  translations?: Record<string, string>;
  /** language currently shown for this answer */
  shownLang?: string;
  /** supporting passage for each citation, from the retrieved (NVIDIA-reranked) passages */
  evidence?: Evidence[];
  /** Glass-box mode: how this answer was made (stages, NVIDIA models, timings, rerank scores) */
  trace?: Trace;
  /** "image" turns hold a generated picture instead of an answer */
  kind?: "answer" | "image";
  image?: ImageResult;
};

export type TraceStatus = "ok" | "backup" | "fallback" | "partial" | "extractive" | "skipped";
export type TraceStage = {
  id: string; title: string; kind: "nvidia" | "local"; what: string; model: string | null;
  status: TraceStatus; ms: number | null; note: string; metrics: { label: string; value: number | string }[];
};
export type Trace = {
  v: number; total_ms: number | null; ttft_ms: number | null; queries: string[]; focus?: string;
  sources: { name: string; label: string; docs: number; calls: number; ms: number | null; error: string }[];
  stages: TraceStage[];
  ranked: { rank: number; title: string; source: string; score: number; text: string; n: number | null; cited: boolean }[];
  score_kind: "rerank" | "rrf"; nvidia_calls: number; nvidia_stages: { ok: number; total: number };
};

export type ImageResult = {
  image: string; model: string; seed: number; aspect: string; prompt: string; enhanced: boolean; total: number;
  style?: string; idea?: string; provider?: "gemini" | "nvidia" | "backup"; fallback_from?: string | null; backup_reason?: "filter" | "down" | null;
  thread_id?: string; turn_id?: number;
  /** Best-of-N: every take that was painted, best NV-CLIP match first (empty for a single image). */
  takes?: { image: string; prompt: string; model: string; score: number | null; flaw?: string }[];
  picked_by?: string | null; score?: number | null; writer?: string | null; subject?: string;
};

export type Paper = {
  id: string; title: string; year: number | null; cited_by: number; authors: string[];
  venue: string | null; url: string; oa_url: string | null; abstract: string;
};

export type Research = {
  query: string; total_works: number; key_papers: Paper[]; foundational: Paper[]; rising: Paper[];
  read_next: Paper[]; timeline: { year: number; count: number }[]; peak_year: number | null; warnings: string[];
};

async function errorOf(r: Response) {
  try {
    const j = await r.json();
    if (j?.detail) return String(j.detail);
  } catch { /* not json */ }
  return r.status === 429 ? "Too many requests — wait a moment." : `Server error (${r.status})`;
}

/** Literature map for a topic (OpenAlex): key / foundational / rising papers, read-next, timeline. */
export async function getResearch(q: string): Promise<Research> {
  const r = await fetch(`${BASE}/api/research?q=${encodeURIComponent(q)}`);
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

/** Generate an image with NVIDIA visual GenAI (FLUX / Stable Diffusion). */
export async function createImage(body: {
  prompt: string; aspect: string; enhance: boolean; seed?: number; thread_id?: string | null; style?: string;
}): Promise<ImageResult> {
  const r = await fetch(`${BASE}/api/image`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type ThreadSummary = { id: string; title: string; focus: string; updated_at: number };

export type Health = {
  status: string;
  version?: string;
  nvidia: boolean;
  models: Record<string, string>;
  local_index: { chunks: number; documents: number; dense: boolean } | null;
  focus_modes: Record<string, string>;
  image_provider?: "gemini" | "nvidia";
  image_status?: { not_answering: Record<string, { retry_in_s: number; reason: string }>; blocking_all?: boolean; skipped: string[]; backup?: boolean; backup_in_use?: boolean } | null;
};

const BASE = import.meta.env.VITE_API_URL ?? "";

export async function getHealth(): Promise<Health> {
  return (await fetch(`${BASE}/api/health`)).json();
}

export async function listThreads(): Promise<ThreadSummary[]> {
  return (await fetch(`${BASE}/api/threads`)).json();
}

export async function getThread(id: string) {
  const r = await fetch(`${BASE}/api/threads/${id}`);
  if (!r.ok) throw new Error("not found");
  return r.json();
}

export async function deleteThread(id: string) {
  await fetch(`${BASE}/api/threads/${id}`, { method: "DELETE" });
}

export type TranslateResult = { lang: string; dir: "ltr" | "rtl"; text: string; ok: boolean; message: string; citations_ok: boolean };

/** Re-render an answer in another language with the NIM LLM (no new search; citations preserved). */
export async function translateAnswer(body: {
  text: string; lang: string; n_sources: number; turn_id?: number; thread_id?: string | null;
}): Promise<TranslateResult> {
  const r = await fetch(`${BASE}/api/translate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(r.status === 429 ? "Too many requests — wait a moment." : `Server error (${r.status})`);
  return r.json();
}

/** POST /api/search and parse the Server-Sent-Events stream. */
export async function streamSearch(
  body: { query: string; focus: string; thread_id?: string | null; lang?: string | null },
  onEvent: (e: any) => void,
  signal?: AbortSignal,
) {
  const res = await fetch(`${BASE}/api/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal,
  });
  if (!res.ok || !res.body) {
    const msg = res.status === 429 ? "Too many searches — wait a moment." : `Server error (${res.status})`;
    onEvent({ type: "error", message: msg });
    return;
  }
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true });
    let i: number;
    while ((i = buf.indexOf("\n\n")) !== -1) {
      const block = buf.slice(0, i);
      buf = buf.slice(i + 2);
      for (const line of block.split("\n")) {
        if (line.startsWith("data:")) {
          try {
            onEvent(JSON.parse(line.slice(5).trim()));
          } catch {
            /* ignore partial */
          }
        }
      }
    }
  }
}

export type Stance = "supports" | "contradicts" | "neutral" | "unknown";
export type FactEvidence = {
  n: number; source_n: number | null; title: string; url: string; domain: string; source: string;
  published?: string | null; passage: string; highlight: [number, number] | null;
  cut_before: boolean; cut_after: boolean; score: number | null; stance: Stance; reason: string;
};
export type FactCheckResult = {
  claim: string; verdict: "supported" | "contradicted" | "disputed" | "not_enough_evidence" | "unverified";
  label: string; confidence: "high" | "medium" | "low" | "none";
  counts: { supports: number; contradicts: number; neutral: number }; agreement: number | null;
  summary: string; evidence: FactEvidence[]; queries: string[]; sources: number; warnings: string[];
  nvidia: boolean; lang?: string;
  models: { plan: string | null; embed: string | null; rerank: string | null; judge: string | null };
  timings: Record<string, number>;
};

/** Fact-check a claim: verdict plus evidence for and against, judged by NVIDIA Nemotron. */
export async function factCheck(body: { claim: string; focus: string }): Promise<FactCheckResult> {
  const r = await fetch(`${BASE}/api/factcheck`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type TextClaim = {
  i: number; quote: string; claim: string; start: number; end: number;
  result: FactCheckResult | null; error?: string;
};
export type TextCheckResult = {
  text: string; claims: TextClaim[]; dropped: number; mode: "nvidia" | "code"; warnings: string[]; focus: string;
  summary: {
    counts: Record<"supported" | "contradicted" | "disputed" | "not_enough_evidence" | "unverified" | "error", number>;
    total: number; judged: number; score: number | null; headline: string;
    verdict: "holds_up" | "issues" | "mixed" | "unclear";
  };
  models: { extract: string | null; judge: string | null };
  timings: Record<string, number>;
};

/** Check a whole text: Nemotron lists its checkable claims, then each one is fact-checked. */
export async function textCheck(body: { text: string; focus: string }): Promise<TextCheckResult> {
  const r = await fetch(`${BASE}/api/textcheck`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type QuoteSeg = { t: string; same: boolean };
export type QuoteMatch = {
  page: string; url: string; section: string; kind: "sourced" | "disputed" | "misattributed" | "about"; kind_label: string;
  text: string; notes: string[]; similarity: number; wording: "exact" | "close" | "reworded"; rerank: number | null;
  note: string | null; on_author_page: boolean; diff: QuoteSeg[]; quote_diff: QuoteSeg[]; best: boolean;
};
export type QuoteCheckResult = {
  quote: string; author: string | null; author_page: { title: string; url: string } | null;
  verdict: "sourced" | "disputed" | "misattributed" | "about" | "elsewhere" | "not_found";
  label: string; headline: string; speaker: string | null; matches: QuoteMatch[];
  pages_checked: { title: string; url: string }[]; entries_compared: number; mode: "nvidia" | "code";
  models: { hints: string | null; rerank: string | null; judge: string | null }; hints: string[];
  warnings: string[]; timings: Record<string, number>;
};

/** Did they really say it? A quote checked against Wikiquote's sourced record. */
export async function quoteCheck(body: { quote: string; author?: string }): Promise<QuoteCheckResult> {
  const r = await fetch(`${BASE}/api/quotecheck`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type CiteStyle = "apa" | "mla" | "chicago" | "harvard" | "bibtex";
export type CiteSupport = "backs" | "mixed" | "related" | "disagrees" | "unjudged";
export type CiteReference = {
  n: number; support: CiteSupport; support_label: string; kind: "article" | "preprint" | "encyclopedia";
  source: string; title: string; authors: string[]; more_authors: boolean; year: string; venue: string; doi: string;
  url: string; domain: string; cited_by: number | null; passage: string; highlight: [number, number] | null;
  cut_before: boolean; cut_after: boolean; reason: string; stance: string; score: number | null; key: string;
  citations: Record<CiteStyle, string>; in_text: Record<CiteStyle, string>; references_url: string | null;
};
export type CiteResult = {
  text: string; lang: string; focus: string; status: "backed" | "contested" | "related_only" | "none" | "unjudged";
  label: string; headline: string; references: CiteReference[]; styles: Record<CiteStyle, string>;
  cited_text: Record<CiteStyle, string> | null; counts: Record<CiteSupport, number>; skipped: number;
  queries: string[]; sources: number; warnings: string[]; nvidia: boolean; accessed: string;
  models: { plan: string | null; embed: string | null; rerank: string | null; judge: string | null };
  timings: Record<string, number>;
};

/** Find sources: real references for a sentence, formatted in APA, MLA, Chicago, Harvard and BibTeX. */
export async function findSources(body: { text: string; focus?: string }): Promise<CiteResult> {
  const r = await fetch(`${BASE}/api/cite`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type CompareCell = { text: string; cites: number[]; status: "cited" | "uncited" | "missing" };
export type CompareRow = { aspect: string; a: CompareCell; b: CompareCell };
export type CompareEvidence = Omit<FactEvidence, "stance" | "reason"> & { side: "a" | "b" };
export type CompareResult = {
  a: string; b: string; lang?: string; focus: string; rows: CompareRow[]; summary: string;
  coverage: { cited: number; uncited: number; missing: number; total: number };
  evidence: CompareEvidence[]; nvidia: boolean;
  queries: { a: string[]; b: string[] }; sources: { a: number; b: number }; warnings: string[];
  models: { plan: string | null; embed: string | null; rerank: string | null; write: string | null };
  timings: Record<string, number>;
};

/** Compare two things side by side: a table where every cell is cited, written by NVIDIA Nemotron. */
export async function compareThings(body: { a: string; b: string; focus: string; aspects?: string[] }): Promise<CompareResult> {
  const r = await fetch(`${BASE}/api/compare`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

/** Same rules as the backend's split_pair: "Rust vs Go", "compare X and Y", "difference between X and Y". */
export function splitPair(text: string): [string, string] | null {
  let t = text.trim().replace(/[?.!\s]+$/, "");
  const lead = t.match(/^\s*(?:compare|comparison of|differences? between|what(?:'s| is) the difference between)\s+/i);
  if (lead) t = t.slice(lead[0].length);
  let parts = t.split(/\s+(?:vs\.?|versus|v\.|compared (?:to|with))\s+/i);
  if (parts.length !== 2 && lead) {
    const m = t.match(/^(.+?)\s+(?:and|with|to)\s+(.+)$/i);
    parts = m ? [m[1], m[2]] : [];
  }
  if (parts.length !== 2) return null;
  const [a, b] = parts.map((p) => p.trim().replace(/^[\s,:;"']+|[\s,:;"']+$/g, "").replace(/^(?:the|a|an)\s+/i, ""));
  if (!a || !b || a.length > 80 || b.length > 80 || a.toLowerCase() === b.toLowerCase()) return null;
  return [a, b];
}

export type TimelineDate = { year: number; month: number | null; day: number | null; label: string; sort: number; precision: "year" | "month" | "day" };
export type TimelineEvent = { date: TimelineDate; title: string; detail: string; cites: number[]; status: "verified" | "unverified" | "uncited" };
export type TimelineEvidence = {
  n: number; source_n: number | null; title: string; url: string; domain: string; source: string;
  published: string | null; passage: string; score: number | null; used?: boolean;
};
export type TimelineResult = {
  topic: string; lang?: string; focus: string; events: TimelineEvent[]; summary: string;
  stats: { events: number; verified: number; unverified: number; uncited: number; from: string | null; to: string | null };
  evidence: TimelineEvidence[]; nvidia: boolean; queries: string[]; sources: number; warnings: string[];
  models: { plan: string | null; embed: string | null; rerank: string | null; write: string | null };
  timings: Record<string, number>;
};

/** Build a dated, cited timeline of a topic; NVIDIA Nemotron extracts the events, dates are checked in code. */
export async function buildTimeline(body: { topic: string; focus: string }): Promise<TimelineResult> {
  const r = await fetch(`${BASE}/api/timeline`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

const TIMELINE_Q = /^\s*(?:(?:a |the )?(?:brief |short |full )?(?:history|timeline|chronology|evolution|origins?) of\b|when (?:did|was|were)\b|how did .+ (?:develop|evolve|start|begin|happen)\b|key (?:events|dates|milestones)\b|milestones? (?:of|in)\b)/i;

/** Same rules as the backend's is_timeline_query + topic_of: "History of the Internet" -> "the Internet". */
export function timelineTopic(text: string): string | null {
  if (!TIMELINE_Q.test(text || "")) return null;
  const t = text.trim().replace(/[?.!\s]+$/, "");
  const m = t.match(/^\s*(?:(?:a |the )?(?:brief |short |full )?(?:history|timeline|chronology|evolution|origins?) of)\s+(.+)$/i);
  return (m ? m[1] : t).trim() || null;
}

export type AgreementStatus = "consensus" | "single" | "disputed" | "contradicted" | "unsupported";
export type AgreementSide = {
  n: number; title: string; url: string; domain: string; says: string;
  passage: string; highlight: [number, number] | null; cut_before: boolean; cut_after: boolean;
};
export type AgreementResult = {
  claims: {
    c: number; text: string; cited: number[]; status: AgreementStatus; label: string;
    supports: number[]; contradicts: number[]; sites: number; cells: Record<string, "agree" | "differ" | "silent">;
  }[];
  sources: { n: number; title: string; url: string; domain: string; source: string; published?: string | null; agree: number; differ: number }[];
  disagreements: { c: number; claim: string; for: AgreementSide[]; against: AgreementSide[] }[];
  counts: Record<AgreementStatus, number>;
  agreement: number | null; consensus_share: number | null;
  mode: "nvidia" | "lexical"; model: string | null; note: string; lang: string; ms: number; cached?: boolean;
};

/** Where the sources of a saved answer agree and disagree, claim by claim (NVIDIA Nemotron, cached on the answer). */
export async function getAgreement(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<AgreementResult> {
  const r = await fetch(`${BASE}/api/agreement`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type QuizQuestion = { q: string; options: string[]; answer: number; cite: number; quote: string; why: string };
export type QuizResult = {
  questions: QuizQuestion[]; dropped: number; question: string;
  sources: { n: number; title: string; domain: string; url: string }[];
  mode: "nvidia" | "extractive"; model: string | null; note: string; cached?: boolean;
};

/** Quiz me: multiple-choice questions on a saved answer, each proven by a quote from its source (cached on the answer). */
export async function getQuiz(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<QuizResult> {
  const r = await fetch(`${BASE}/api/quiz`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type MindMapFact = { text: string; cite: number; quote: string };
export type MindMapBranch = { label: string; facts: MindMapFact[]; relevance?: number };
export type MindMapResult = {
  center: string; branches: MindMapBranch[]; dropped: number; facts: number; question: string;
  sources: { n: number; title: string; domain: string; url: string }[];
  mode: "nvidia" | "extractive"; model: string | null; rerank: string | null; note: string; cached?: boolean;
};

/** Mind map: a saved answer's key facts grouped into branches, each fact proven by a quote from its source (cached on the answer). */
export async function getMindMap(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<MindMapResult> {
  const r = await fetch(`${BASE}/api/mindmap`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type Place = {
  n: number; name: string; title: string; description: string; why: string; country: string;
  lat: number; lon: number; url: string; wikidata: string | null; osm: string; thumb: string | null;
  mentions: { text: string; cites: number[] }[]; km_from_first: number;
};
export type PlacesResult = {
  places: Place[]; dropped: number; unmatched: number; span_km: number;
  mode: "nvidia" | "lexical"; model: string | null; rerank: string | null;
  sources: { n: number; title: string; domain: string; url: string }[];
  question: string; note: string; warnings: string[]; ms: number; attribution: string; cached?: boolean;
};

/** Places map: the real places a saved answer names, with coordinates and the sentence that names each (cached on the answer). */
export async function getPlaces(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<PlacesResult> {
  const r = await fetch(`${BASE}/api/places`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type GlossaryTerm = {
  n: number; term: string; title: string; description: string; definition: string; field: string; use: string;
  url: string; wikidata: string | null; thumb: string | null; usage: { text: string; cites: number[] } | null;
};
export type GlossaryResult = {
  terms: GlossaryTerm[]; dropped: number; unmatched: number; unmatched_terms: string[];
  mode: "nvidia" | "lexical"; model: string | null; rerank: string | null;
  question: string; note: string; warnings: string[]; ms: number; attribution: string; cached?: boolean;
};

/** Key terms: the specialist words a saved answer uses, each defined by Wikipedia's own opening sentences (cached on the answer). */
export async function getGlossary(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<GlossaryResult> {
  const r = await fetch(`${BASE}/api/glossary`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type ConnNode = {
  n: number; qid: string; name: string; title: string; description: string; kind: string; aliases: string[];
  thumb: string | null; url: string; wikidata: string; degree: number;
};
export type ConnLink = {
  n: number; from: string; to: string; pid: string; label: string; when: string; url: string; score?: number;
  in_answer: { text: string; cites: number[] } | null;
};
export type ConnectionsResult = {
  nodes: ConnNode[]; links: ConnLink[]; stated: number; unlinked: string[]; dropped: number; unmatched: number;
  unmatched_names: string[]; mode: "nvidia" | "lexical"; model: string | null; via: "sparql" | "api" | "none";
  rerank: string | null; link_rerank: boolean; question: string; note: string; warnings: string[]; ms: number;
  attribution: string; cached?: boolean;
};

/** Connections: how the things a saved answer names are linked, each link a Wikidata statement (cached on the answer). */
export async function getConnections(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<ConnectionsResult> {
  const r = await fetch(`${BASE}/api/connections`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type BuildFact = { n: number; title: string; url: string; source: string; domain: string; text: string };
export type BuildCheck = { id: string; label: string; ok: boolean; detail: string; level: "ok" | "warn" | "error" | "info" };
export type BuildResult = {
  html: string; checks: BuildCheck[]; score: number; facts: BuildFact[]; nvidia: boolean; note: string;
  models: { plan: string | null; embed: string | null; rerank: string | null; code: string | null };
  timings: Record<string, number>; lines: number; bytes: number; edited: boolean;
};

/** Prajna Build: stream a self-contained website (research → code → checks). */
export async function streamBuild(
  body: { prompt: string; current_html?: string; ground?: boolean; kind?: string },
  onEvent: (e: any) => void,
  signal?: AbortSignal,
) {
  const res = await fetch(`${BASE}/api/build`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal,
  });
  if (!res.ok || !res.body) {
    onEvent({ type: "error", message: res.status === 429 ? "Build limit reached (6 per minute). Wait a moment." : await errorOf(res) });
    return;
  }
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true });
    let i: number;
    while ((i = buf.indexOf("\n\n")) !== -1) {
      const block = buf.slice(0, i);
      buf = buf.slice(i + 2);
      for (const line of block.split("\n")) {
        if (line.startsWith("data:")) {
          try { onEvent(JSON.parse(line.slice(5).trim())); } catch { /* ignore partial */ }
        }
      }
    }
  }
}

export type CodeSeverity = "bug" | "security" | "performance" | "style";
export type CodeFinding = {
  line: number | null; stated_line?: number; col?: number | null; quote?: string; severity: CodeSeverity; title: string;
  why: string; fix?: string; status: "verified" | "moved" | "line-only"; by: ("nemotron" | "static")[];
  rule: string | null; doc: string;
};
export type CodeParser = { name: string; ok: boolean; detail: string } | null;
export type CodeFix = {
  code: string; parser: CodeParser; static_before: number; static_after: number; remaining: string[]; partial: boolean;
  added: number; removed: number; diff: { type: "add" | "del" | "ctx" | "hunk"; text: string }[];
};
export type CodeReview = {
  language: string; language_label: string; lines: number; chars: number; summary: string;
  walkthrough: { from: number; to: number; text: string }[]; findings: CodeFinding[];
  dropped: { title: string; quote: string; stated_line: number }[]; counts: Record<CodeSeverity, number>;
  headline: string; parser: CodeParser;
  verified: { pinned: number; moved: number; dropped: number; model_total: number; confirmed: number; static: number };
  fix: CodeFix | null; nvidia: boolean; model: string | null; note: string; timings: Record<string, number>;
};

/** Explain + review pasted code: real parser and rules, then NVIDIA Nemotron; every finding pinned to a real line. */
export async function reviewCode(body: { code: string; language: string }): Promise<CodeReview> {
  const r = await fetch(`${BASE}/api/codecheck`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type FactValue = { text: string; qid?: string; url?: string };
export type Fact = {
  pid: string; label: string; values: FactValue[]; more: number; as_of: string;
  ref: { label: string; url: string } | null; referenced: boolean; kind: string;
  check: { status: "match" | "differs"; answer_says: string | null } | null;
};
export type FactCardResult = {
  entity: {
    id: string; label: string; description: string; url: string; wikipedia: string | null;
    image: string | null; image_page: string | null; website: string | null;
  } | null;
  facts: Fact[];
  check: { match: number; differs: number; checked: number } | null;
  referenced?: number;
  picked_by: {
    mode: "nvidia" | "lexical"; model: string | null; origin: "sources" | "search"; chosen: string;
    candidates: { id: string; label: string; description: string; score: number | null }[];
  } | null;
  warnings: string[]; note: string; ms: number; cached?: boolean;
};

/** Wikidata fact card for the entity a saved answer is about, checked against the answer (cached on the answer). */
export async function getFacts(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<FactCardResult> {
  const r = await fetch(`${BASE}/api/facts`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

/** "google/gemini-2.5-flash-image" -> "Google Gemini 2.5 Flash Image"; "black-forest-labs/flux.2-klein-4b" -> "NVIDIA · flux.2-klein-4b" */
export function imageModelLabel(img: { model: string; provider?: string }) {
  const name = img.model.split("/").pop() ?? img.model;
  if (img.provider === "backup" || img.model.startsWith("pollinations/")) return "Free backup · Pollinations.ai";
  if (img.provider === "gemini" || img.model.startsWith("google/"))
    return "Google " + name.split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ");
  return `NVIDIA · ${name}`;
}

export type Edition = {
  lang: string; label: string; dir: "ltr" | "rtl"; exists: boolean; title: string | null; intro: string;
  url: string | null; chars: number; years: number[]; article_bytes?: number | null; error?: boolean;
};
export type PerspectiveResult = {
  topic: string; found: boolean; title?: string; home?: string; editions: Edition[];
  years: { year: number; langs: string[]; all: boolean }[];
  common: { text: string; langs: string[] }[];
  per_edition: Record<string, { emphasis: string; unique: string[] }>;
  differences: { aspect: string; views: { lang: string; says: string; quote: string; quote_found: boolean }[] }[];
  model: string | null; nvidia: boolean; warnings: string[]; note: string;
  stats?: { editions: number; differences: number; quotes: number; quotes_found: number };
  timings?: Record<string, number>; ms: number;
};

/** How six language editions of Wikipedia describe one topic (NVIDIA Nemotron compares them). */
export async function getPerspectives(topic: string): Promise<PerspectiveResult> {
  const r = await fetch(`${BASE}/api/perspectives`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ topic }),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type DebatePoint = { text: string; cites: number[]; overlap: number; status: "backed" | "cited" | "none"; target?: number | null };
export type DebateEvidence = { n: number; title: string; url: string; domain: string; source: string; passage: string; score: number | null };
export type DebateTally = { backed: number; cited: number; none: number; score: number };
export type DebateVerdict = {
  winner: "for" | "against" | null; label: string; margin: number; tally: { for: DebateTally; against: DebateTally };
  note: string; models: { for: string | null; against: string | null; moderator: string | null; rerank: string | null }; total: number;
};

/** Debate mode: stream of evidence, opening statements, rebuttals and the evidence-count verdict. */
export async function streamDebate(body: { motion: string; focus?: string }, onEvent: (e: any) => void, signal?: AbortSignal) {
  const res = await fetch(`${BASE}/api/debate`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal,
  });
  if (!res.ok || !res.body) {
    onEvent({ type: "error", message: res.status === 429 ? "Debate limit reached (4 per minute). Wait a moment." : await errorOf(res) });
    return;
  }
  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let buf = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    let i;
    while ((i = buf.indexOf("\n\n")) >= 0) {
      const chunk = buf.slice(0, i);
      buf = buf.slice(i + 2);
      const line = chunk.split("\n").find((l) => l.startsWith("data: "));
      if (line) {
        try { onEvent(JSON.parse(line.slice(6))); } catch { /* ignore */ }
      }
    }
  }
}

export type InfographicResult = {
  title: string; subtitle: string; takeaway: string; question: string;
  stats: { value: string; label: string; cite: number }[];
  points: { text: string; cite: number | null }[];
  sources: { n: number; title: string; domain: string; url: string }[];
  dropped: number; mode: "nvidia" | "extractive"; model: string | null; note: string; cached?: boolean;
};

/** A shareable, cited infographic of a saved answer (numbers checked against the sources). */
export async function getInfographic(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<InfographicResult> {
  const r = await fetch(`${BASE}/api/infographic`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

// ---------------------------------------------------------------- Scorecard (public benchmark)
export type ScoreMetric = {
  key: string; label: string; what: string; unit: "pct" | "s"; higher_is_better: boolean;
  value: number | null; previous: number | null; delta: number | null; trend: "better" | "worse" | "flat"; spark: number[];
};
export type ScoreQuestion = {
  id: string; question: string; focus: string; expect: string[]; lang: string | null; english: string | null; status: "pass" | "weak" | "fail" | "error"; issues: string[];
  answer_hit: boolean; source_hit: boolean; citation_coverage: number | null; faithfulness: number | null;
  n_sources: number; latency: number | null; nvidia: boolean; rerank: boolean;
};
export type ScoreCheck = { check: string; group: "model" | "data" | "feature"; label: string; kind: string; status: "ok" | "fail" | "off"; detail: string };
export type Scorecard = {
  summary: { date: string; mode: string; nvidia: boolean; questions: number; errors: number; avg_sources: number | null };
  metrics: ScoreMetric[];
  history: ({ date: string; nvidia: boolean } & Record<string, number | null | string | boolean>)[];
  questions: ScoreQuestion[];
  counts: { pass: number; weak: number; fail: number; error: number };
  focus: { focus: string; label: string; questions: number; answer_accuracy: number; faithfulness: number | null; latency_p50: number | null }[];
  health: { date: string; checks: ScoreCheck[]; ok: number; total: number };
  streak: { perfect_days: number; days_tracked: number; runs: number; first_day: string | null };
  data_source: "github" | "bundled";
  fetched_at: string;
};

export async function getScorecard(refresh = false): Promise<Scorecard> {
  const r = await fetch(`${BASE}/api/benchmark${refresh ? "?refresh=true" : ""}`);
  if (!r.ok) throw new Error(`The scorecard could not be loaded (HTTP ${r.status}).`);
  return r.json();
}

export type FreshSource = {
  n: number; title: string; url: string; domain: string; source: string;
  date: string | null; precision?: "day" | "month" | "year"; kind: "edited" | "published" | null;
  display: string | null; days: number | null; age: string | null;
  band: "fresh" | "recent" | "aging" | "old" | null; band_label: string | null;
};
export type FreshStatement = {
  c: number; text: string; cited: number[]; why: string; status: "current" | "stale" | "undated" | "uncited"; label: string;
  newest: { n: number; display: string; kind: string; age: string; days: number } | null;
};
type FreshRef = { n: number; display: string; kind: string; age: string } | null;
export type FreshnessResult = {
  volatility: "live" | "fast" | "slow" | "stable"; why: string; headline: string; tone: "good" | "warn" | "info";
  label: string; shelf_days: number | null; shelf_text: string;
  newest: FreshRef; oldest: FreshRef;
  bands: Record<"fresh" | "recent" | "aging" | "old", number>; dated: number; total: number;
  counts: Record<"current" | "stale" | "undated" | "uncited", number>;
  statements: FreshStatement[]; sources: FreshSource[];
  answered: string | null; today: string;
  mode: "nvidia" | "rules"; model: string | null; note: string; warnings: string[]; ms: number; cached?: boolean;
};

/** How current the sources behind a saved answer are, and how fast this kind of answer goes stale. */
export async function getFreshness(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<FreshnessResult> {
  const r = await fetch(`${BASE}/api/freshness`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type Spoken = { text: string; mode: "nvidia" | "extractive" | "empty" | "chat"; model: string | null; lang: string; cached?: boolean };

/** Voice mode: a short, natural spoken version of a saved answer, written by NVIDIA Nemotron Bolt. */
export async function getSpoken(body: { turn_id: number; thread_id: string; lang?: string | null }): Promise<Spoken> {
  const r = await fetch(`${BASE}/api/speak`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type CiteVerdict = "backed" | "partial" | "weak";
export type CiteScore = {
  n: number; score: number; rerank: number | null; overlap: number; quote: string; missing: string[];
  verdict: CiteVerdict; no_text?: boolean;
};
export type CiteItem = {
  i: number; text: string; cites: CiteScore[]; verdict: CiteVerdict | "uncited"; score: number | null;
  better: { n: number; score: number; quote: string } | null;
};
export type CiteCheckResult = {
  mode: "nvidia" | "extractive"; model: string | null; question: string; items: CiteItem[];
  summary: {
    backed: number; partial: number; weak: number; uncited: number; sentences: number; cited: number;
    citations: number; citations_backed: number; better: number; score: number | null;
  };
  sources: { n: number; title: string; url: string; domain: string }[];
  warnings: string[]; thresholds: { backed: number; partial: number }; cached?: boolean;
};

/** Citation check: does each [n] in a saved answer really back its sentence? (NVIDIA Rerank 8B + code, cached on the answer) */
export async function getCiteCheck(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<CiteCheckResult> {
  const r = await fetch(`${BASE}/api/citecheck`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type OriginStatus = "traced" | "unreferenced" | "citation_needed" | "not_found" | "primary";
export type OriginRef = {
  kind: string; title: string; authors: string[]; work: string; publisher: string; date: string; url: string;
  archive_url: string; doi: string; isbn: string; page: string; text: string; used_by: number[]; n: number;
  note_label: string; note_url: string;
};
export type OriginItem = {
  i: number; text: string; cites: number[]; status: OriginStatus; n: number;
  page_title?: string; page_url?: string; score?: number; rerank?: number | null; refs?: number[];
  notes?: { label: string; url: string }[]; passage?: string; section?: string; section_url?: string;
  flags?: string[]; missing?: string[]; lead_unreferenced?: boolean; lead_quote?: string;
};
export type OriginsResult = {
  mode: "nvidia" | "lexical"; model: string | null; question: string; items: OriginItem[]; originals: OriginRef[];
  summary: {
    traced: number; unreferenced: number; citation_needed: number; not_found: number; primary: number;
    sentences: number; wiki_sentences: number; originals: number; kinds: Record<string, number>; with_url: number;
    score: number | null;
  };
  pages: { n: number; title: string; url: string; ok: boolean; passages: number; footnotes: number }[];
  sources: { n: number; title: string; url: string; domain: string }[];
  warnings: string[]; seconds: number; cached?: boolean;
};

/** Original sources: the references Wikipedia itself gives for each sentence that cites it (NVIDIA Rerank 8B finds the passage). */
export async function getOrigins(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<OriginsResult> {
  const r = await fetch(`${BASE}/api/origins`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type EditStatus = "unchanged" | "reworded" | "new" | "not_found";
export type EditVerdict = "quiet" | "active" | "busy" | "contested";
export type EditItem = {
  i: number; text: string; cites: number[]; n: number; status: EditStatus; page_title: string; quiet_page?: boolean;
  now?: string; section?: string; before?: string; kept?: number; numbers_changed?: string[]; score?: number; rerank?: number | null;
};
export type EditActivity = {
  edits: number; edits_7d: number; edits_1d: number; editors: number; anon: number; reverts: number; vandalism: number; disputes: number; disputes_7d: number;
  bytes: number; truncated: boolean; last_edit: string | null; flags: string[]; citation_needed: number; protection: string;
  verdict: EditVerdict;
};
export type EditPage = {
  n: number; ok: boolean; title: string; url: string; history_url?: string; diff_url?: string; since?: string | null;
  activity?: EditActivity; summary?: { text: string; edits: { revid: number; timestamp: string; comment: string }[] }[];
  edits?: { revid: number; timestamp: string; user: string; anon: boolean; delta: number; comment: string; revert: boolean; vandalism: boolean; url: string }[];
  sentences?: number;
};
export type EditWatchResult = {
  mode: "nvidia" | "lexical" | "history"; model: string | null; rerank: string | null; question: string; window_days: number;
  items: EditItem[]; pages: EditPage[];
  summary: { unchanged: number; reworded: number; new: number; not_found: number; sentences: number; checked: number; pages: number;
    edits: number; reverts: number; disputes: number; score: number | null; verdict: "stable" | "changed" | "busy" | "contested" | "none" };
  checked_at: string; warnings: string[]; seconds: number; cached?: boolean;
};

/** Edit watch: was the Wikipedia text behind this answer edited in the last 30 days, or is the article contested? */
export async function getEditWatch(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<EditWatchResult> {
  const r = await fetch(`${BASE}/api/editwatch`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type InterestTrend = "surging" | "rising" | "steady" | "cooling" | "unknown";
export type InterestNews = {
  date: string; category: string; text: string; topics: string[]; sources: { url: string; name: string }[];
  match: "links" | "topic" | "names"; score?: number;
};
export type InterestSpike = {
  date: string; start: string; end: string; views: number; ratio: number; days: number; burst_views: number; ongoing: boolean;
  news: InterestNews[]; news_total: number; why: string; why_items: number[];
  edits: { count: number; truncated: boolean; notes: string[]; url: string } | null;
  portal_urls: { date: string; url: string }[];
};
export type InterestPage = {
  n: number; ok: boolean; title: string; url: string; lang?: string;
  daily?: { date: string; views: number }[]; views_90d?: number; per_day?: number; usual?: number; level?: number;
  trend?: { verdict: InterestTrend; ratio: number | null; week: number | null; usual: number | null };
  spikes?: InterestSpike[]; months?: { month: string; views: number }[]; peak_month?: { month: string; views: number } | null;
  year?: number | null; prev_year?: number | null; yoy?: number | null; pageviews_url?: string;
};
export type InterestResult = {
  mode: "nvidia" | "records"; model: string | null; rerank: string | null; question: string; days: number;
  pages: InterestPage[];
  summary: { verdict: InterestTrend | "spiked" | "none"; pages: number; lead: number | null; views_90d: number; spikes: number };
  news_found: boolean; checked_at: string; warnings: string[]; seconds: number; cached?: boolean;
};

/** Interest: how many people read the Wikipedia articles behind this answer, the spikes, and what happened on those days. */
export async function getInterest(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<InterestResult> {
  const r = await fetch(`${BASE}/api/interest`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type PictureLicence = "public" | "by" | "by-sa" | "other";
export type Picture = {
  id: number; title: string; name: string; description: string; thumb: string; thumb_w?: number | null; thumb_h?: number | null;
  url: string; page: string; width: number; height: number; mime: string; kind: "photo" | "diagram" | "other";
  artist: string; source_note: string; license: string; license_url: string | null; license_kind: PictureLicence;
  attribution: boolean; restrictions: string; date: string;
  from: { n: number; title: string; url: string } | null; lead: boolean; score: number; rerank?: number;
  fit: number | null; sentence: { i: number; text: string; cites: number[] } | null; credit_text: string; credit_html: string;
};
export type PicturesResult = {
  mode: "nvidia" | "words"; model: string | null; rerank: string | null; question: string; search: string;
  pictures: Picture[];
  articles: { n: number; title: string; url: string; ok: boolean; files: number; kept: number }[];
  summary: { pictures: number; found: number; unrelated: number; public: number; by: number; by_sa: number; other: number;
    photos: number; diagrams: number; illustrating: number; non_free_skipped: number };
  checked_at: string; warnings: string[]; seconds: number; cached?: boolean;
};

/** Free pictures: freely licensed images for this answer from Wikimedia Commons, each with its credit line. */
export async function getPictures(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<PicturesResult> {
  const r = await fetch(`${BASE}/api/pictures`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type BookAccess = "public" | "borrowable" | "printdisabled" | "no_ebook" | "unknown";
export type BookLevel = "intro" | "general" | "specialist" | "reference";
export type BookWiki = { n: number; title: string; url: string; notes: number; pages: string[] };
export type Book = {
  id: number; work: string; title: string; subtitle: string; authors: string[]; year: number | null; editions: number;
  pages: number | null; publisher: string; subjects: string[]; first_sentence: string; languages: string[];
  access: BookAccess; ia: string; isbn: string; cover: string; want: number; rating: number | null; ratings: number;
  ol_url: string; source: "wikipedia" | "search"; topic?: string; wiki: BookWiki | null; also: BookWiki[];
  score: number; rerank?: number; fit: number | null; level: BookLevel | null; unrated?: boolean;
  links: { read: string; openlibrary: string; library: string }; apa: string;
};
export type BooksResult = {
  mode: "nvidia" | "words"; model: string | null; rerank: string | null; question: string; books: Book[]; topics: string[];
  articles: { n: number; title: string; url: string }[];
  summary: { books: number; found: number; unrelated: number; free: number; borrow: number; wiki: number; wiki_notes: number;
    not_in_library: number; searched: number };
  checked_at: string; warnings: string[]; seconds: number; cached?: boolean;
};

/** Books: real books to read next on this answer's topic, with where to read or borrow them free. */
export async function getBooks(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<BooksResult> {
  const r = await fetch(`${BASE}/api/books`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type DatasetSource = "huggingface" | "zenodo";
export type LicenceKind = "open" | "noncommercial" | "restricted" | "unknown";
export type Dataset = {
  n: number; source: DatasetSource; id: string; title: string; by: string; authors?: string[]; description: string;
  licence: string; licence_kind: LicenceKind; gated: boolean; access?: string; updated: string; created: string;
  size: string; bytes: number | null; formats: string[]; tasks: string[]; languages: string[]; modality: string[];
  keywords: string[]; downloads: number | null; likes: number | null; files: number | null; doi: string; url: string;
  download: string; code: string; query: string; score: number; rerank?: number; fit: number | null; unrated?: boolean;
  apa: string;
};
export type DatasetsResult = {
  mode: "nvidia" | "words"; planner: string | null; model: string | null; rerank: string | null; question: string;
  datasets: Dataset[]; keywords: string[]; search: string;
  summary: { datasets: number; found: number; unrelated: number; open: number; download: number; doi: number;
    by_source: Record<DatasetSource, number> };
  checked_at: string; warnings: string[]; seconds: number; cached?: boolean;
};

/** Datasets: real open datasets on this answer's topic (Hugging Face + Zenodo), with licence, size and a download. */
export async function getDatasets(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<DatasetsResult> {
  const r = await fetch(`${BASE}/api/datasets`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type HeldStance = "confirms" | "builds" | "questions" | "mentions" | "unjudged";
export type HeldVerdict = "retracted" | "questioned" | "holding" | "cited" | "early";
export type HeldLater = {
  id: string; title: string; year: number | null; url: string; venue: string | null; cited_by: number; authors: string[];
  score: number; rerank: number | null; found_by: string; stance: HeldStance; quote: string; notice_kind: string; about: boolean;
  abstract: string; dropped: string; retracted: boolean; openalex_url: string;
};
export type HeldPaper = {
  n: number; ok: boolean; title: string; url: string; openalex_url?: string; all_citing_url?: string; year?: number | null; authors?: string[];
  status?: { kind: "published" | "preprint" | "retracted" | "unknown"; venue: string | null; type: string; retracted: boolean; oa_url: string | null };
  cited_by?: number;
  citations?: { years: { year: number; count: number; partial: boolean }[]; trend: "rising" | "steady" | "fading" | "new" | "quiet" | "none"; last_full: number | null; last_full_year: number | null };
  used_for?: { i: number; text: string }[]; later?: HeldLater[]; stances?: Record<HeldStance, number>; verdict?: HeldVerdict;
};
export type HeldUpResult = {
  mode: "nvidia" | "partial" | "lexical" | "none"; model: string | null; rerank: string | null; question: string; papers: HeldPaper[];
  summary: { retracted: number; questioned: number; holding: number; cited: number; early: number; papers: number; later_read: number;
    citing_works: number; preprints: number; rate_limited?: boolean; verdict: "retracted" | "questioned" | "holding" | "early" | "mixed" | "none" };
  checked_at: string; warnings: string[]; seconds: number; cached?: boolean;
};

/** Held up? What later research says about the papers behind this answer (OpenAlex + NVIDIA Rerank 8B + Nemotron). */
export async function getHeldUp(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<HeldUpResult> {
  const r = await fetch(`${BASE}/api/heldup`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

/** Sources that are research papers (OpenAlex or arXiv records): the ones Held up? can follow forward in time. */
export const isPaper = (s: { source: string }) => s.source === "openalex" || s.source === "arxiv";

export type CoverageStatus = "answered" | "skipped" | "unsourced" | "gap";
export type CoverageItem = {
  i: number; q: string; status: CoverageStatus; answer_score: number; source_score: number; rerank: number | null;
  answer: { text: string; cites: number[]; score: number } | null;
  source: { n: number; quote: string; score: number } | null;
};
export type CoverageResult = {
  mode: "nvidia" | "partial" | "lexical"; model: string | null; rerank: string | null; question: string;
  items: CoverageItem[];
  summary: { answered: number; skipped: number; unsourced: number; gap: number; aspects: number; score: number | null };
  dropped: number; sources: { n: number; title: string; url: string; domain: string }[];
  warnings: string[]; threshold: number; cached?: boolean;
};

/** Coverage: the parts a complete answer needs (NVIDIA Nemotron), checked against the answer and its sources (Rerank 8B). */
export async function getCoverage(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<CoverageResult> {
  const r = await fetch(`${BASE}/api/coverage`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type EasyLevel = "simple" | "child";
export type Readability = {
  sentences: number; words: number; words_per_sentence: number;
  grade: number | null; band: "Easy" | "Plain" | "Fairly hard" | "Hard" | null; long_words_pct: number | null;
};
export type EasySentence = { i: number; text: string; from: number[]; cites: number[]; score: number | null; rerank: number | null };
export type EasyReadResult = {
  mode: "nvidia" | "partial" | "code"; model: string | null; rerank: string | null;
  level: EasyLevel; levels: Record<EasyLevel, string>; lang: string;
  sentences: EasySentence[]; original: { i: number; text: string; cites: number[] }[];
  removed: { text: string; reason: string }[]; left_out: number[];
  before: Readability; after: Readability;
  summary: { points: number; kept: number; sentences: number; removed: number; traced: number; cited: number };
  target_grade: number; threshold: number; sources: { n: number; title: string; url: string; domain: string }[];
  warnings: string[]; cached?: boolean;
};

/** Easy read: the answer in plain words (NVIDIA Nemotron), every sentence checked in code and traced back (Rerank 8B). */
export async function getEasyRead(body: { turn_id: number; thread_id: string; level: EasyLevel; refresh?: boolean }): Promise<EasyReadResult> {
  const r = await fetch(`${BASE}/api/easyread`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type OpinionStatus = "agree" | "differs" | "only_first" | "only_second";
export type OpinionPoint = {
  i: number; text: string; cites: number[]; status: OpinionStatus; match: number | null; score: number;
  rerank: number | null; numbers: { first: string[]; second: string[] } | null;
};
export type OpinionSecond = { j: number; text: string; cites: number[]; status: OpinionStatus; match: number | null; score: number };
export type SecondOpinionResult = {
  mode: "nvidia" | "partial" | "code"; first_model: string | null; model: string | null; model_name: string | null;
  rerank: string | null; lang: string; answer: string; points: OpinionPoint[]; second: OpinionSecond[];
  summary: { points: number; second_points: number; agree: number; differs: number; only_first: number; only_second: number; consensus: number; verdict: string };
  agree_at: number; seconds: number | null; total_seconds: number;
  sources: { n: number; title: string; url: string; domain: string }[]; warnings: string[]; cached?: boolean;
};

/** Second opinion: an independent NVIDIA model answers from the same sources; Rerank 8B matches the two point by point. */
export async function getSecondOpinion(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<SecondOpinionResult> {
  const r = await fetch(`${BASE}/api/secondopinion`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type UpdateStatus = "still" | "changed" | "dropped" | "new";
export type UpdatePoint = {
  i: number; text: string; cites: number[]; status: UpdateStatus; match: number | null; score: number;
  rerank: number | null; numbers: { first: string[]; second: string[] } | null;
};
export type UpdateNew = { j: number; text: string; cites: number[]; status: UpdateStatus; match: number | null; score: number };
export type UpdateSource = { n: number; title: string; url: string; domain: string; published?: string | null };
export type UpdateCheckResult = {
  mode: "nvidia" | "partial" | "code"; lang: string; question: string; from: "answer" | "link";
  made_at: string; checked_at: string; age: string; age_seconds: number;
  old_model: string | null; model: string | null; model_name: string | null; rerank: string | null;
  queries: string[]; answer: string; points: UpdatePoint[]; new: UpdateNew[];
  summary: { points: number; new_points: number; still: number; changed: number; dropped: number; new: number; holds: number;
    verdict: string; edited_pages: number; note: string };
  old_sources: UpdateSource[]; sources: Source[];
  source_diff: {
    kept: { old_n: number; n: number; title: string; url: string; domain: string; changed?: number }[];
    added: { n: number; title: string; url: string; domain: string }[];
    gone: { old_n: number; title: string; url: string; domain: string }[];
    edited: { n: number; old_n: number; title: string; url: string; changed: number }[];
    compared_text: boolean;
  };
  total_seconds: number; warnings: string[]; cached?: boolean; signature: string | null;
};

/** Update check: the same question asked again today, compared point by point with the old answer. */
export async function getUpdateCheck(body: { turn_id?: number; thread_id?: string; snapshot?: unknown; refresh?: boolean }): Promise<UpdateCheckResult> {
  const r = await fetch(`${BASE}/api/updatecheck`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type TrendPoint = { t: number; year: number; date: string; value: number; text: string; ref: { label: string; url: string } | null };
export type TrendCheck = {
  text: string; cites: number[]; says: string; says_value: number; t: number; status: "match" | "differs";
  wikidata: string; wikidata_date: string;
};
export type TrendLine = {
  entity: string; label: string; points: TrendPoint[]; checks: TrendCheck[];
  summary: { first: string; first_date: string; last: string; last_date: string; change_pct: number | null; cagr: number | null;
    direction: "up" | "down" | "flat"; peak: { text: string; date: string } | null; points: number; referenced: number; text: string };
};
export type TrendMeasure = {
  pid: string; label: string; unit: string; unit_kind: "money" | "percent" | "years" | "count";
  lines: TrendLine[]; skipped: string[]; asked: boolean; score: number | null; url: string;
};
export type TrendsResult = {
  entities: { id: string; label: string; official: string; description: string; url: string; wikipedia: string | null; has_data: boolean }[];
  measures: TrendMeasure[]; mode: "nvidia" | "lexical"; rerank: string | null;
  picked_by: { mode: string; model: string | null; origin: string; chosen: string;
    candidates: { id: string; label: string; description: string; score?: number | null }[] } | null;
  check?: { match: number; differs: number }; question: string; note: string; warnings: string[]; ms: number;
  source: string; attribution: string; cached?: boolean;
};

/** Trends: the measures behind a saved answer over time, from Wikidata, each point with its reference (cached on the answer). */
export async function getTrends(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<TrendsResult> {
  const r = await fetch(`${BASE}/api/trends`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type MixSource = {
  n: number; title: string; url: string; domain: string; kind: string; origin: string; year: number | null;
  has_text: boolean; voice: number | null;
};
export type MixVoice = { id: number; label: string; origins: string[]; kind: string; members: number[]; reason: string };
export type MixEcho = { a: number; b: number; cosine: number | null; shared: number; why: string };
export type MixBacking = { n: number; score: number; quote: string; cited: boolean; voice: number | null };
export type MixPoint = {
  i: number; text: string; cites: number[]; backing: MixBacking[]; voices: number[];
  status: "corroborated" | "single" | "unbacked"; extra: number[];
};
export type SourceMixResult = {
  mode: "nvidia" | "code"; embed: string | null; rerank: string | null;
  sources: MixSource[]; voices: MixVoice[]; echoes: MixEcho[]; points: MixPoint[];
  closest: { a: number; b: number; cosine: number }[];
  summary: {
    corroborated: number; single: number; unbacked: number; sources: number; voices: number; echoes: number;
    points: number; kinds: { kind: string; count: number }[]; score: number | null; verdict: string;
  };
  warnings: string[]; thresholds: { echo_cosine: number; echo_wording: number }; cached?: boolean;
};

/** Source mix: independent voices behind an answer (Embed 1B finds echoes) and the points 2+ of them back (Rerank 8B). */
export async function getSourceMix(body: { turn_id: number; thread_id: string; refresh?: boolean }): Promise<SourceMixResult> {
  const r = await fetch(`${BASE}/api/sourcemix`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}

export type AskSentence = {
  text: string; cites: number[]; n: number | null; support: number | null; quote: string; missing_numbers: string[];
  status: "quoted" | "partial" | "gap";
};
export type AskRemoved = AskSentence & { reason: string };
export type AskSourcesResult = {
  question: string; verdict: "answered" | "partial" | "not_found"; mode: "nvidia" | "partial" | "code";
  model: string | null; model_name: string | null; rerank: string | null;
  sentences: AskSentence[]; removed: AskRemoved[];
  read: { sources: number; chunks: number; top: number };
  passages: { n: number; title: string; text: string; score: number; rerank: number | null }[];
  used: { n: number; title: string; url: string; domain: string }[];
  seconds: number; warnings: string[]; cached?: boolean;
};

/** Ask these sources: a follow-up answered only from the answer's own sources (no new search), every sentence checked. */
export async function askSources(body: { turn_id: number; thread_id: string; question: string; refresh?: boolean }): Promise<AskSourcesResult> {
  const r = await fetch(`${BASE}/api/asksources`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await errorOf(r));
  return r.json();
}
