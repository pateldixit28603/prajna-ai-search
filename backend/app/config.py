"""Central configuration, read from environment variables (or a .env file).

Every NVIDIA endpoint is configurable, so the same code runs against:
  * the hosted NVIDIA API catalog (build.nvidia.com) with an `nvapi-...` key, or
  * self-hosted NIM containers on your own NVIDIA GPU (see deploy/docker-compose.gpu.yml).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    """Tiny .env loader so we don't need python-dotenv."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


BASE_DIR = Path(__file__).resolve().parent.parent
_load_dotenv(BASE_DIR / ".env")
_load_dotenv(BASE_DIR.parent / ".env")


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    # ---- NVIDIA NIM -------------------------------------------------------
    nvidia_api_key: str = field(default_factory=lambda: os.getenv("NVIDIA_API_KEY", ""))
    # OpenAI-compatible LLM endpoint (hosted or local NIM)
    llm_base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", "https://integrate.api.nvidia.com/v1"))
    llm_model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"))
    # Smaller/faster model for query rewriting + follow-up questions
    llm_fast_model: str = field(default_factory=lambda: os.getenv("LLM_FAST_MODEL", "nvidia/nemotron-3.5-bolt-e4b"))
    # Extra JSON merged into every chat request. Nemotron 3.5 models "think" by default, which burns the
    # token budget before the answer; disabling it gives direct answers ~7x faster (see scripts/llm_probe.py).
    llm_extra_body: dict = field(default_factory=lambda: json.loads(
        os.getenv("LLM_EXTRA_BODY", '{"chat_template_kwargs": {"enable_thinking": false}}') or "{}"))
    # NeMo Retriever embeddings (OpenAI-compatible /embeddings)
    embed_base_url: str = field(default_factory=lambda: os.getenv("EMBED_BASE_URL", "https://integrate.api.nvidia.com/v1"))
    # Used only when the answer model fails before writing anything (timeout, outage, retired endpoint).
    llm_backup_model: str = field(default_factory=lambda: os.getenv("LLM_BACKUP_MODEL", "nvidia/nemotron-3.5-bolt-e4b"))
    # Last-resort chat models, used only when every model above is unavailable (NVIDIA marks a hosted model
    # DEGRADED, retires it, ...). Comma-separated; empty to disable.
    llm_spare_models: list[str] = field(default_factory=lambda: [m.strip() for m in os.getenv(
        "LLM_SPARE_MODELS", "nvidia/nemotron-3-ultra-550b-a55b").split(",") if m.strip()])
    # Second opinion: independent models asked to answer the same question from the same sources (the model that
    # wrote the answer is always skipped; the regular Nemotron models follow as backups). Comma-separated.
    second_opinion_models: list[str] = field(default_factory=lambda: [m.strip() for m in os.getenv(
        "SECOND_OPINION_MODELS", "nvidia/nemotron-3-ultra-550b-a55b,nvidia/nemotron-3.5-super-vl-120b-a12b,"
        "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning").split(",") if m.strip()])
    # How long a model NVIDIA reported as unavailable is skipped before it is tried again (seconds).
    llm_down_seconds: float = field(default_factory=lambda: float(os.getenv("LLM_DOWN_SECONDS", "600")))
    # A busy NVIDIA endpoint (429 Too Many Requests, 502/503/504, a dropped connection) is asked once more after
    # this many seconds (429: NVIDIA's Retry-After, at most 4 s) before Prajna gives up on that model.
    llm_retry_delay: float = field(default_factory=lambda: float(os.getenv("LLM_RETRY_DELAY", "1.2")))
    # Slow-model guard. Query planning and follow-ups ask the fast model; if it is still silent after
    # LLM_HEDGE_SECONDS its stand-in is asked too and the first good reply wins. A model that times out
    # LLM_SLOW_STRIKES times within LLM_SLOW_WINDOW seconds is skipped for LLM_SLOW_SECONDS.
    llm_hedge_seconds: float = field(default_factory=lambda: float(os.getenv("LLM_HEDGE_SECONDS", "3.5")))
    llm_slow_strikes: int = field(default_factory=lambda: int(os.getenv("LLM_SLOW_STRIKES", "2")))
    llm_slow_window: float = field(default_factory=lambda: float(os.getenv("LLM_SLOW_WINDOW", "300")))
    llm_slow_seconds: float = field(default_factory=lambda: float(os.getenv("LLM_SLOW_SECONDS", "300")))
    # Prajna Build (website builder): model that writes the HTML/CSS/JS. Falls back to llm_model, then the backup.
    code_model: str = field(default_factory=lambda: os.getenv("CODE_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"))
    embed_model: str = field(default_factory=lambda: os.getenv("EMBED_MODEL", "nvidia/nemotron-3.5-embed-1b"))
    # NeMo Retriever reranker. Hosted catalog URL by default; for a local NIM use http://localhost:8002/v1/ranking
    rerank_url: str = field(default_factory=lambda: os.getenv(
        "RERANK_URL",
        "https://ai.api.nvidia.com/v1/retrieval/nvidia/nemotron-3.5-rerank-8b/reranking",
    ))
    rerank_model: str = field(default_factory=lambda: os.getenv("RERANK_MODEL", "nvidia/nemotron-3.5-rerank-8b"))
    # Per-request limits for Embed / Rerank (normally < 1 s). Past these a call counts as a timeout, and two
    # timeouts within LLM_SLOW_WINDOW make Prajna skip the model for LLM_SLOW_SECONDS (keyword ranking instead).
    embed_timeout: float = field(default_factory=lambda: float(os.getenv("EMBED_TIMEOUT", "10")))
    rerank_timeout: float = field(default_factory=lambda: float(os.getenv("RERANK_TIMEOUT", "10")))

    # Visual GenAI (image generation). Models are tried in order; ones that 404 are skipped.
    image_base_url: str = field(default_factory=lambda: os.getenv("IMAGE_BASE_URL", "https://ai.api.nvidia.com/v1/genai"))
    image_status_url: str = field(default_factory=lambda: os.getenv(
        "IMAGE_STATUS_URL", "https://api.nvcf.nvidia.com/v2/nvcf/pexec/status"))
    # FLUX.2 klein normally answers in 3-5 s (30-90 s on a bad NVIDIA day); past this it counts as not answering
    image_timeout: float = field(default_factory=lambda: float(os.getenv("IMAGE_TIMEOUT", "55")))
    # ...and is skipped this long (requests fail at once with a clear message), then tried again
    image_retry_seconds: float = field(default_factory=lambda: float(os.getenv("IMAGE_RETRY_SECONDS", "120")))
    image_models: list[str] = field(default_factory=lambda: [m.strip() for m in os.getenv(
        "IMAGE_MODELS",
        "black-forest-labs/flux.2-klein-4b,black-forest-labs/flux.1-schnell,black-forest-labs/flux.1-dev,"
        "stabilityai/stable-diffusion-3-medium").split(",") if m.strip()])

    # Best-of-N for NVIDIA images: Nemotron writes N different takes, FLUX paints them in parallel and
    # NVIDIA NV-CLIP picks the one that matches the idea best (the others are shown as alternatives).
    image_takes: int = field(default_factory=lambda: max(1, min(4, int(os.getenv("IMAGE_TAKES", "3")))))
    clip_model: str = field(default_factory=lambda: os.getenv("CLIP_MODEL", "nvidia/nvclip"))
    clip_base_url: str = field(default_factory=lambda: os.getenv("CLIP_BASE_URL", "https://integrate.api.nvidia.com/v1"))
    # Vision judges that look at each take (match to the idea + visible defects) when NV-CLIP isn't offered
    image_judge_models: list[str] = field(default_factory=lambda: [m.strip() for m in os.getenv(
        "IMAGE_JUDGE_MODELS", "nvidia/nemotron-3.5-super-vl-120b-a12b,nvidia/nemotron-3-nano-omni-30b-a3b-reasoning,"
        "google/gemma-3-12b-it").split(",") if m.strip()])

    # Free backup painter when NVIDIA's image model blocks or fails (Pollinations.ai: no key needed, about one
    # picture every 45 s per server without a key; POLLINATIONS_API_KEY raises the limit). USE_IMAGE_BACKUP=0 turns it off.
    image_backup: bool = field(default_factory=lambda: _bool("USE_IMAGE_BACKUP", True))
    pollinations_base_url: str = field(default_factory=lambda: os.getenv("POLLINATIONS_BASE_URL", "https://image.pollinations.ai"))
    pollinations_api_key: str = field(default_factory=lambda: os.getenv("POLLINATIONS_API_KEY", ""))
    pollinations_model: str = field(default_factory=lambda: os.getenv("POLLINATIONS_MODEL", ""))

    # Google Gemini image models (tried first when GEMINI_API_KEY is set; NVIDIA FLUX is the backup)
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", ""))
    gemini_base_url: str = field(default_factory=lambda: os.getenv(
        "GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta"))
    gemini_image_models: list[str] = field(default_factory=lambda: [m.strip() for m in os.getenv(
        "GEMINI_IMAGE_MODELS", "gemini-2.5-flash-image").split(",") if m.strip()])

    # ---- Retrieval --------------------------------------------------------
    max_sources: int = field(default_factory=lambda: int(os.getenv("MAX_SOURCES", "8")))
    per_source_limit: int = field(default_factory=lambda: int(os.getenv("PER_SOURCE_LIMIT", "6")))
    chunk_words: int = field(default_factory=lambda: int(os.getenv("CHUNK_WORDS", "180")))
    chunk_overlap: int = field(default_factory=lambda: int(os.getenv("CHUNK_OVERLAP", "40")))
    http_timeout: float = field(default_factory=lambda: float(os.getenv("HTTP_TIMEOUT", "12")))
    use_query_rewrite: bool = field(default_factory=lambda: _bool("USE_QUERY_REWRITE", True))
    use_dense: bool = field(default_factory=lambda: _bool("USE_DENSE", True))
    use_rerank: bool = field(default_factory=lambda: _bool("USE_RERANK", True))

    # ---- Storage ----------------------------------------------------------
    data_dir: Path = field(default_factory=lambda: Path(os.getenv("DATA_DIR", str(BASE_DIR / "data"))))
    # OpenAlex needs a free API key for steady use (https://openalex.org/settings/api); optional
    openalex_api_key: str = field(default_factory=lambda: os.getenv("OPENALEX_API_KEY", ""))
    # HMAC secret that signs shared answer links (falls back to a key derived from NVIDIA_API_KEY)
    share_secret: str = field(default_factory=lambda: os.getenv("SHARE_SECRET", ""))
    contact_email: str = field(default_factory=lambda: os.getenv("CONTACT_EMAIL", "prajna@example.com"))
    cors_origins: list[str] = field(default_factory=lambda: [
        o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()
    ])

    @property
    def nvidia_enabled(self) -> bool:
        """True when we can talk to an NVIDIA endpoint (hosted needs a key; local NIM does not)."""
        local = "localhost" in self.llm_base_url or "127.0.0.1" in self.llm_base_url or "nim-" in self.llm_base_url
        return bool(self.nvidia_api_key) or local

    @property
    def user_agent(self) -> str:
        return f"PrajnaSearch/1.0 (open-source AI search; {self.contact_email})"


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
