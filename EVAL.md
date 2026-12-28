# Prajna benchmark

_Last run: 2026-12-28 01:15 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **92%** | expected facts appear in retrieved sources |
| Citation coverage | **97%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **78%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **7.0s / 18.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 9.5s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| transformer-paper | all | ✅ | ✅ | 100% | 83% | 8 | 15.0s |
| rag | all | ✅ | ✅ | 89% | 100% | 8 | 12.7s |
| bm25 | wiki | ✅ | ✅ | 83% | 100% | 6 | 3.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.2s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 88% | 8 | 5.5s |
| gita-chapters | wiki | ✅ | ❌ | 100% | 100% | 6 | 4.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.5s |
| hinglish-cuda | wiki | ✅ | ✅ | 86% | 33% | 8 | 6.7s |
| hindi-gandhi | wiki | ✅ | ❌ | 100% | 22% | 8 | 7.0s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 12.3s |
| small-lms | academic | ✅ | ✅ | 89% | 100% | 8 | 14.9s |
| vector-db | all | ✅ | ✅ | 100% | 50% | 8 | 18.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 9.2s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 9.7s |
| hn-local-llm | tech | ✅ | ✅ | 88% | 100% | 8 | 23.0s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 64% | 8 | 17.4s |
| inflation | wiki | ✅ | ✅ | 90% | 67% | 8 | 5.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.7s |
| es-moon | wiki | ✅ | ✅ | 100% | 0% | 8 | 2.0s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 6.9s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.9s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
