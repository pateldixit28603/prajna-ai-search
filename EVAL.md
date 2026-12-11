# Prajna benchmark

_Last run: 2026-12-11 01:38 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **88%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **86%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **17.7s / 34.7s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 13.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 14.4s |
| transformer-paper | all | ✅ | ✅ | 67% | 100% | 8 | 7.4s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 23.5s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 4 | 17.8s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 15.8s |
| photosynthesis | wiki | ✅ | ✅ | 78% | 86% | 6 | 25.0s |
| gita-chapters | wiki | ✅ | ✅ | 33% | 100% | 6 | 12.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 11.8s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 15.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 47% | 43% | 8 | 32.7s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 34.7s |
| llm-hallucination | academic | ✅ | ✅ | 87% | 100% | 8 | 45.3s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 27.7s |
| vector-db | all | ✅ | ✅ | 100% | 83% | 8 | 34.0s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 17.1s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 6 | 24.3s |
| hn-local-llm | tech | ✅ | ✅ | 81% | 100% | 8 | 14.4s |
| tcp-udp | wiki | ✅ | ✅ | 54% | 57% | 8 | 11.2s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 10.1s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 28.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 20% | 8 | 29.8s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 19.5s |
| ar-moon | wiki | ✅ | ✅ | 80% | 75% | 8 | 17.7s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
