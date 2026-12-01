# Prajna benchmark

_Last run: 2026-12-01 00:55 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **94%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **88%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.1s / 9.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 9.2s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 3.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 5 | 3.0s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.8s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 47% | 43% | 8 | 5.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.9s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.9s |
| small-lms | academic | ✅ | ✅ | 94% | 93% | 8 | 9.7s |
| vector-db | all | ✅ | ✅ | 90% | 67% | 8 | 10.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 4.9s |
| hn-local-llm | tech | ✅ | ✅ | 80% | 100% | 8 | 4.6s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.2s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.1s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 4.3s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 67% | 8 | 4.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
