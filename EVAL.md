# Prajna benchmark

_Last run: 2026-12-09 00:56 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **90%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **86%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **3.8s / 7.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 2.6s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 4.9s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 3.0s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.9s |
| photosynthesis | wiki | ✅ | ✅ | 78% | 86% | 6 | 4.5s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.2s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 2.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 67% | 0% | 8 | 6.2s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.8s |
| llm-hallucination | academic | ✅ | ✅ | 87% | 100% | 8 | 7.7s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| vector-db | all | ✅ | ✅ | 100% | 83% | 8 | 7.9s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.7s |
| hn-rust | tech | ✅ | ✅ | 100% | 88% | 2 | 4.7s |
| hn-local-llm | tech | ✅ | ✅ | 90% | 100% | 8 | 6.8s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 80% | 8 | 3.2s |
| inflation | wiki | ✅ | ✅ | 100% | 90% | 7 | 6.5s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 4.5s |
| es-moon | wiki | ✅ | ✅ | 67% | 50% | 8 | 3.4s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 3.4s |
| ar-moon | wiki | ✅ | ✅ | 83% | 80% | 8 | 4.3s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
