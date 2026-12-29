# Prajna benchmark

_Last run: 2026-12-29 01:12 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **82%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.9s / 46.5s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 14.6s |
| rag | all | ✅ | ✅ | 100% | 83% | 8 | 15.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 3.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 89% | 8 | 15.3s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 3.7s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.0s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 33% | 8 | 69.9s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 6.1s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 12.5s |
| vector-db | all | ✅ | ✅ | 71% | 70% | 8 | 46.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 11.3s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 15.6s |
| hn-local-llm | tech | ✅ | ✅ | 93% | 100% | 8 | 15.9s |
| tcp-udp | wiki | ✅ | ✅ | 43% | 17% | 8 | 5.8s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.1s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 6.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 75% | 8 | 10.2s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
