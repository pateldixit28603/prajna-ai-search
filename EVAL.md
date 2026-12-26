# Prajna benchmark

_Last run: 2026-12-26 17:06 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **89%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **80%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **8.2s / 15.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.3s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 6.8s |
| rag | all | ✅ | ✅ | 95% | 50% | 8 | 28.4s |
| bm25 | wiki | ✅ | ✅ | 71% | 100% | 6 | 8.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 15.6s |
| gita-chapters | wiki | ✅ | ✅ | 88% | 100% | 8 | 7.9s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 33% | 8 | 15.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 5.3s |
| llm-hallucination | academic | ✅ | ✅ | 85% | 100% | 8 | 10.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 9.9s |
| vector-db | all | ✅ | ✅ | 90% | 78% | 8 | 13.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.6s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 10.6s |
| hn-local-llm | tech | ✅ | ✅ | 81% | 100% | 8 | 14.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 33% | 8 | 8.2s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 11.4s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 4.4s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 8.3s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 3.0s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
