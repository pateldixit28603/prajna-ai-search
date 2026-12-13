# Prajna benchmark

_Last run: 2026-12-13 03:03 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **88%** | expected facts appear in the answer |
| Retrieval recall | **88%** | expected facts appear in retrieved sources |
| Citation coverage | **82%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **91%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.7s / 8.3s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.9s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.9s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.2s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| bm25 | wiki | ✅ | ✅ | 86% | 100% | 2 | 5.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 5.8s |
| photosynthesis | wiki | ❌ | ✅ | 88% | 100% | 6 | 5.5s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 33% | 6 | 4.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.0s |
| hinglish-cuda | wiki | ❌ | ❌ | 0% | – | 0 | 0.2s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 100% | 6 | 2.2s |
| llm-hallucination | academic | ✅ | ✅ | 82% | 100% | 8 | 5.9s |
| small-lms | academic | ✅ | ✅ | 87% | 100% | 8 | 9.5s |
| vector-db | all | ✅ | ✅ | 75% | 100% | 8 | 6.6s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 6 | 4.7s |
| hn-rust | tech | ✅ | ✅ | 25% | 100% | 1 | 4.0s |
| hn-local-llm | tech | ✅ | ✅ | 63% | 100% | 8 | 6.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 80% | 6 | 8.3s |
| inflation | wiki | ✅ | ✅ | 100% | 83% | 6 | 3.2s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 6 | 3.8s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 4.8s |
| zh-nvidia | wiki | ❌ | ❌ | 0% | – | 6 | 3.9s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
