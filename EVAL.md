# Prajna benchmark

_Last run: 2026-12-23 01:14 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **92%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **76%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.6s / 14.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 8.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.6s |
| rag | all | ✅ | ✅ | 89% | 75% | 8 | 4.8s |
| bm25 | wiki | ✅ | ✅ | 83% | 80% | 6 | 5.9s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 80% | 8 | 3.2s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 4.7s |
| isro-chandrayaan3 | wiki | ❌ | ❌ | 0% | – | 0 | 0.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 53% | 50% | 8 | 9.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 8 | 1.6s |
| llm-hallucination | academic | ✅ | ✅ | 93% | 100% | 8 | 14.2s |
| small-lms | academic | ✅ | ✅ | 88% | 100% | 8 | 7.7s |
| vector-db | all | ✅ | ✅ | 89% | 76% | 8 | 19.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 7.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 4.7s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 67% | 8 | 4.3s |
| tcp-udp | wiki | ❌ | ✅ | 100% | 33% | 8 | 2.7s |
| inflation | wiki | ✅ | ✅ | 83% | 40% | 8 | 4.6s |
| ru-nvidia | wiki | ✅ | ✅ | 80% | 75% | 8 | 2.4s |
| es-moon | wiki | ✅ | ✅ | 50% | 0% | 8 | 2.5s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.6s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
