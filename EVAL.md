# Prajna benchmark

_Last run: 2026-12-15 01:07 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **87%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **90%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.2s / 20.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 15.5s |
| rag | all | ✅ | ✅ | 93% | 92% | 8 | 18.7s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 2.7s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.3s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.2s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 40% | 8 | 6.3s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.0s |
| llm-hallucination | academic | ✅ | ✅ | 86% | 100% | 8 | 20.0s |
| small-lms | academic | ✅ | ✅ | 83% | 100% | 8 | 18.7s |
| vector-db | all | ✅ | ✅ | 90% | 89% | 8 | 25.5s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 16.5s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 8 | 15.0s |
| hn-local-llm | tech | ✅ | ✅ | 88% | 86% | 8 | 20.2s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 25% | 8 | 3.6s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.4s |
| es-moon | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.2s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 2.8s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 8 | 3.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
