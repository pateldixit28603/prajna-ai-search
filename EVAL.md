# Prajna benchmark

_Last run: 2026-11-30 00:55 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **92%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **91%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.4s / 7.0s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.5s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 6.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.9s |
| photosynthesis | wiki | ✅ | ✅ | 80% | 88% | 6 | 5.1s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.3s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 50% | 8 | 6.1s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.7s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 90% | 8 | 5.7s |
| small-lms | academic | ✅ | ✅ | 100% | 75% | 8 | 4.6s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 3.9s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 3.5s |
| tcp-udp | wiki | ✅ | ✅ | 80% | 75% | 8 | 3.7s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 4.1s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 4.3s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
