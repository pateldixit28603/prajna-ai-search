import { AlertTriangle, ArrowLeft, Check, Copy, Cpu, ExternalLink, FileDown, Link2, Loader2, Printer, RotateCcw, Share2, ShieldAlert, ShieldCheck, ShieldQuestion, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { langDir, langName } from "../lib/langs";
import {
  asOf, createShare, decodeSnapshot, downloadText, encodeSnapshot, fileName, shareLink, snapshotSources, verifyShare,
  type ShareSnapshot, type VerifyStatus,
} from "../lib/share";
import Answer from "./Answer";
import { SourceList } from "./Sources";
import UpdateCheck from "./UpdateCheck";

const fmtKB = (n: number) => (n < 1024 ? `${n} characters` : `${(n / 1024).toFixed(1)} KB`);

/** "Share" button on an answer: a signed permalink that carries the whole answer, plus Markdown / PDF export. */
export function ShareButton({ turnId, threadId, lang }: { turnId?: number; threadId: string | null; lang?: string }) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [res, setRes] = useState<{ link: string; data: string; markdown: string; signed: boolean; q: string; lang: string } | null>(null);
  const [copied, setCopied] = useState("");
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => { if (open) panel.current?.scrollIntoView({ behavior: "smooth", block: "nearest" }); }, [open, res]);

  const make = async () => {
    if (turnId == null || !threadId) return;
    setBusy(true);
    setErr("");
    try {
      const r = await createShare(turnId, threadId, lang);
      const data = await encodeSnapshot(r.snapshot);
      const link = shareLink(data);
      setRes({ link, data, markdown: r.markdown.replace(/Shared from \[Prajna\]\([^)]*\)\s*$/, `Shared from [Prajna](${link})\n`),
               signed: r.signed, q: r.snapshot.q, lang: r.snapshot.lang });
    } catch (e) {
      setErr((e as Error).message || "Could not create the link.");
    } finally {
      setBusy(false);
    }
  };

  const toggle = () => {
    const next = !open;
    setOpen(next);
    if (next && (!res || res.lang !== (lang ?? res.lang))) make();
  };

  const copy = async (what: "link" | "md") => {
    if (!res) return;
    await navigator.clipboard.writeText(what === "link" ? res.link : res.markdown);
    setCopied(what);
    setTimeout(() => setCopied(""), 1500);
  };

  const nativeShare = async () => {
    if (!res) return;
    try { await navigator.share({ title: res.q, text: `${res.q} · cited answer from Prajna`, url: res.link }); } catch { /* dismissed */ }
  };

  if (turnId == null || !threadId) return null;
  return (
    <>
      <button onClick={toggle} aria-expanded={open}
        className={`flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text ${open ? "bg-panel text-text" : ""}`}
        title="Share a link to this answer, or export it as Markdown or PDF">
        <Share2 size={13} /> Share
      </button>
      {open && (
        <div ref={panel} className="order-last w-full basis-full scroll-mb-44 rounded-xl border border-line bg-panel/70 p-3.5 text-[13px] text-text" role="region" aria-label="Share this answer">
          <div className="flex items-start gap-2">
            <Link2 size={15} className="mt-0.5 shrink-0 text-nv" />
            <div className="min-w-0 flex-1">
              <p className="font-medium">Share this answer</p>
              <p className="mt-0.5 text-xs text-muted">
                The link holds the full answer, its sources and how it was made. Nothing is stored on a server, so it keeps working.
                {res?.signed ? " It is signed by Prajna: anyone who opens it can see whether it was edited." : ""}
              </p>
            </div>
            <button onClick={() => setOpen(false)} aria-label="Close" className="rounded p-0.5 text-muted hover:text-text"><X size={15} /></button>
          </div>
          {busy ? (
            <p className="mt-3 flex items-center gap-2 text-xs text-muted"><Loader2 size={13} className="animate-spin text-nv" /> Creating the link…</p>
          ) : err ? (
            <p className="mt-3 flex items-center gap-2 text-xs text-amber-300/90"><AlertTriangle size={13} /> {err}
              <button onClick={make} className="underline underline-offset-2">Try again</button></p>
          ) : res && (
            <>
              <div className="mt-3 flex gap-2">
                <input readOnly value={res.link} onFocus={(e) => e.currentTarget.select()} aria-label="Share link"
                  className="min-w-0 flex-1 rounded-lg border border-line bg-ink px-2.5 py-1.5 font-mono text-xs text-muted outline-none focus:border-nv/60" />
                <button onClick={() => copy("link")} className="flex shrink-0 items-center gap-1.5 rounded-lg bg-nv px-3 py-1.5 text-xs font-semibold text-ink hover:brightness-110">
                  {copied === "link" ? <Check size={13} /> : <Copy size={13} />} {copied === "link" ? "Copied" : "Copy link"}
                </button>
              </div>
              <div className="mt-2.5 flex flex-wrap items-center gap-1.5 text-xs">
                {typeof navigator.share === "function" && (
                  <button onClick={nativeShare} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text"><Share2 size={12} /> Share…</button>
                )}
                <a href={res.link} target="_blank" rel="noreferrer" className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text"><ExternalLink size={12} /> Open</a>
                <button onClick={() => downloadText(fileName(res.q, ".md"), res.markdown)} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text"><FileDown size={12} /> Markdown</button>
                <button onClick={() => copy("md")} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text">
                  {copied === "md" ? <Check size={12} className="text-nv" /> : <Copy size={12} />} {copied === "md" ? "Copied" : "Copy Markdown"}
                </button>
                <a href={`${res.link}~print`} target="_blank" rel="noreferrer" className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text"><Printer size={12} /> Save as PDF</a>
                <span className="ms-auto text-[11px] text-muted">{res.lang !== "en" ? `${langName(res.lang)} · ` : ""}link size {fmtKB(res.link.length)}</span>
              </div>
            </>
          )}
        </div>
      )}
    </>
  );
}

const BADGE: Record<VerifyStatus | "checking" | "offline", { icon: typeof ShieldCheck; cls: string; title: string; text: string }> = {
  checking: { icon: Loader2, cls: "border-line text-muted", title: "Checking signature…", text: "Asking Prajna whether this text is unchanged." },
  verified: { icon: ShieldCheck, cls: "border-nv/50 bg-nv-soft text-nv", title: "Verified: unchanged", text: "The question, answer and sources are exactly what Prajna produced. Any edit to the link would break this signature." },
  modified: { icon: ShieldAlert, cls: "border-amber-500/50 bg-amber-500/10 text-amber-300", title: "Does not match Prajna's signature", text: "This text was changed after it was shared, or it was signed with an older server key. Treat it with care and ask again for a fresh answer." },
  unsigned: { icon: ShieldQuestion, cls: "border-line text-muted", title: "Not signed", text: "This link carries no signature, so Prajna can't confirm it is unedited." },
  unknown: { icon: ShieldQuestion, cls: "border-line text-muted", title: "Can't be checked here", text: "This server has no signing key, so the signature can't be checked." },
  offline: { icon: ShieldQuestion, cls: "border-line text-muted", title: "Signature not checked", text: "Prajna's server didn't answer, so the signature couldn't be checked. The answer below is shown as it is in the link." },
};

/** A shared answer, opened from a /#s=... link. Rendered entirely from the link; the server only checks the signature. */
export function SharedAnswer({ data, onAsk, onClose }: { data: string; onAsk: (q: string) => void; onClose: () => void }) {
  const print = data.endsWith("~print");
  const payload = print ? data.slice(0, -6) : data;
  const [snap, setSnap] = useState<ShareSnapshot | null>(null);
  const [bad, setBad] = useState(false);
  const [status, setStatus] = useState<VerifyStatus | "checking" | "offline">("checking");
  const [md, setMd] = useState("");

  useEffect(() => {
    let live = true;
    setSnap(null); setBad(false); setStatus("checking"); setMd("");
    decodeSnapshot(payload).then((s) => {
      if (!live) return;
      setSnap(s);
      document.title = `${s.q} · Prajna`;
      verifyShare(s).then((r) => { if (live) { setStatus(r.status); setMd(r.markdown.replace(/Shared from Prajna[^\n]*\s*$/, `Shared from [Prajna](${shareLink(payload)})\n`)); } })
        .catch(() => live && setStatus("offline"));
    }).catch(() => live && setBad(true));
    return () => { live = false; document.title = "Prajna"; };
  }, [payload]);

  useEffect(() => {
    if (print && snap && status !== "checking") {
      const t = setTimeout(() => window.print(), 400);
      return () => clearTimeout(t);
    }
  }, [print, snap, status]);

  if (bad) return (
    <section className="flex flex-1 flex-col items-center justify-center px-4 text-center">
      <AlertTriangle size={28} className="text-amber-400" />
      <h1 className="mt-3 font-display text-2xl font-semibold">This shared link is damaged</h1>
      <p className="mt-2 max-w-md text-sm text-muted">Part of the link may be missing (some apps cut long links). Ask the sender to copy it again, or search the question yourself.</p>
      <button onClick={onClose} className="mt-5 rounded-lg bg-nv px-4 py-2 text-sm font-semibold text-ink">Go to Prajna search</button>
    </section>
  );
  if (!snap) return <section className="flex flex-1 items-center justify-center"><Loader2 className="animate-spin text-nv" /></section>;

  const b = BADGE[status];
  const Icon = b.icon;
  const sources = snapshotSources(snap);
  const c = snap.checks;
  const writer = snap.models.find((m) => m.step === "Write answer");
  return (
    <div className="scroll-thin flex-1 overflow-y-auto print:overflow-visible">
      <article className="mx-auto max-w-3xl px-4 pt-6 pb-24 md:px-6 print:max-w-none print:p-0">
        <div className="flex flex-wrap items-center gap-2 print:hidden">
          <button onClick={onClose} className="flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs text-muted hover:bg-panel hover:text-text"><ArrowLeft size={13} /> Prajna search</button>
          <span className="rounded-full border border-line px-2.5 py-0.5 text-[11px] text-muted">Shared answer</span>
        </div>

        <div className={`mt-4 flex items-start gap-2.5 rounded-xl border p-3 ${b.cls}`} role="status">
          <Icon size={17} className={`mt-0.5 shrink-0 ${status === "checking" ? "animate-spin" : ""}`} />
          <div className="min-w-0 text-[13px]">
            <p className="font-semibold">{b.title}</p>
            <p className="mt-0.5 text-xs opacity-85">{b.text}</p>
          </div>
        </div>

        <h1 dir="auto" className="mt-6 font-display text-[1.7rem] leading-tight font-semibold tracking-tight md:text-3xl">{snap.q}</h1>
        <p className="mt-2 text-xs text-muted">
          Answered {asOf(snap.at)} · facts are as of that date
          {writer ? ` · written by NVIDIA ${writer.model}${writer.backup ? " (backup model)" : ""}` : snap.nvidia ? "" : " · extractive answer (no AI model)"}
          {snap.orig ? ` · ${langName(snap.lang)}, translated from ${langName(snap.orig)}` : ""}
          {snap.secs != null ? ` · ${snap.secs}s` : ""}
        </p>

        <div className="mt-6">
          <Answer text={snap.a} sources={sources} streaming={false} dir={langDir(snap.lang)} />
        </div>

        <div className="mt-6 flex flex-wrap items-center gap-2 text-xs print:hidden">
          <button onClick={() => onAsk(snap.q)} className="flex items-center gap-1.5 rounded-lg bg-nv px-3 py-1.5 font-semibold text-ink hover:brightness-110"><RotateCcw size={13} /> Ask again for a fresh answer</button>
          <button disabled={!md} onClick={() => downloadText(fileName(snap.q, ".md"), md)} title={md ? undefined : "Needs Prajna's server"}
            className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-muted hover:border-nv/50 hover:text-text disabled:opacity-50"><FileDown size={13} /> Markdown</button>
          <button onClick={() => window.print()} className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-muted hover:border-nv/50 hover:text-text"><Printer size={13} /> Save as PDF</button>
        </div>

        <div className="print:hidden"><UpdateCheck snapshot={snap} onAsk={onAsk} auto={false} /></div>

        <section className="mt-8">
          <h2 className="mb-3 text-sm font-medium">Sources <span className="font-mono text-xs text-muted">{sources.length}</span></h2>
          <SourceList sources={sources} />
        </section>

        <section className="mt-8 rounded-xl border border-line bg-panel/50 p-4 print:break-inside-avoid">
          <h2 className="flex items-center gap-2 text-sm font-medium"><Cpu size={15} className="text-nv" /> How this answer was made</h2>
          {snap.models.length > 0 ? (
            <ul className="mt-3 flex flex-wrap gap-1.5">
              {snap.models.map((m) => (
                <li key={m.step} className="rounded-lg border border-line bg-ink/60 px-2.5 py-1 text-xs">
                  <span className="text-muted">{m.step}:</span> <span className="font-medium">{m.model}</span>{m.backup ? <span className="text-amber-300"> (backup)</span> : null}
                </li>
              ))}
            </ul>
          ) : <p className="mt-2 text-xs text-muted">No NVIDIA model step was recorded for this answer.</p>}
          <ul className="mt-3 space-y-1 text-xs text-muted">
            {c.sentences > 0 && <li><b className="font-medium text-text">{c.cited} of {c.sentences}</b> sentences cite a source; {c.sources_used} of {sources.length} sources are used.</li>}
            {c.evidence > 0 && <li><b className="font-medium text-text">{c.evidence}</b> citations were matched to the exact passage Prajna read.</li>}
            {c.agreement && <li>Source agreement: <b className="font-medium text-text">{c.agreement.claims}</b> claims checked, <b className={`font-medium ${c.agreement.disputed ? "text-amber-300" : "text-text"}`}>{c.agreement.disputed} disputed</b>.</li>}
            {c.facts && <li>Wikidata fact card ({c.facts.entity}): <b className="font-medium text-text">{c.facts.match} match</b>, <b className={`font-medium ${c.facts.differs ? "text-amber-300" : "text-text"}`}>{c.facts.differs} differ</b>.</li>}
          </ul>
        </section>
        <p className="mt-6 text-center text-[11px] text-muted">Prajna · open-source answer engine on NVIDIA NIM · {window.location.host}</p>
      </article>
    </div>
  );
}
