# Prajna benchmark

_Last run: 2026-12-01 00:11 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **92%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **80%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **87%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.3s / 8.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 7 | 2.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 60% | 8 | 3.5s |
| rag | all | ✅ | ✅ | 90% | 100% | 8 | 4.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 2.6s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.0s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 2.5s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 86% | 6 | 3.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 78% | 43% | 8 | 4.9s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.6s |
| llm-hallucination | academic | ❌ | ❌ | 0% | – | 0 | 1.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 6 | 4.7s |
| vector-db | all | ✅ | ✅ | 78% | 71% | 8 | 8.7s |
| dense-retrieval | academic | ❌ | ❌ | 0% | – | 0 | 1.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 50% | 1 | 3.0s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| inflation | wiki | ✅ | ✅ | 90% | 100% | 8 | 3.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 67% | 8 | 3.4s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 3.8s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.2s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 32.8s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
