# Prajna benchmark

_Last run: 2026-12-31 01:19 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **72%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **5.1s / 9.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| transformer-paper | all | ✅ | ✅ | 100% | 50% | 8 | 3.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 6.2s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| photosynthesis | wiki | ✅ | ✅ | 78% | 86% | 8 | 4.3s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 1.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 6.6s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.1s |
| hinglish-cuda | wiki | ✅ | ✅ | 75% | 0% | 8 | 5.5s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 0% | 8 | 2.8s |
| llm-hallucination | academic | ✅ | ✅ | 80% | 100% | 8 | 4.6s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 8.0s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 7.0s |
| dense-retrieval | academic | ✅ | ✅ | 94% | 100% | 8 | 7.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 67% | 8 | 12.6s |
| hn-local-llm | tech | ✅ | ✅ | 72% | 85% | 8 | 9.2s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 7.5s |
| inflation | wiki | ✅ | ✅ | 80% | 50% | 8 | 7.6s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.9s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.1s |
| ar-moon | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
