# Prajna benchmark

_Last run: 2026-12-12 00:58 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **90%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **4.9s / 9.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.1s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 7.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 80% | 8 | 5.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.8s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 3.5s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.0s |
| photosynthesis | wiki | ✅ | ✅ | 70% | 86% | 6 | 3.4s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 3.4s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 4.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.9s |
| hinglish-cuda | wiki | ✅ | ✅ | 71% | 20% | 8 | 5.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 4.6s |
| llm-hallucination | academic | ✅ | ✅ | 78% | 100% | 8 | 10.0s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.6s |
| vector-db | all | ✅ | ✅ | 100% | 100% | 8 | 6.7s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 4.6s |
| hn-local-llm | tech | ✅ | ✅ | 90% | 100% | 8 | 9.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 75% | 8 | 3.5s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 5.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.3s |
| es-moon | wiki | ✅ | ✅ | 67% | 100% | 8 | 5.3s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 5.0s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
