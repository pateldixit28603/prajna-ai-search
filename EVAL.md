# Prajna benchmark

_Last run: 2026-12-12 04:20 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **86%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **84%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.5s / 11.2s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 5 | 6.5s |
| transformer-paper | all | ✅ | ✅ | 75% | 100% | 8 | 5.0s |
| rag | all | ✅ | ✅ | 100% | 100% | 8 | 8.4s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 4 | 7.3s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.4s |
| photosynthesis | wiki | ✅ | ✅ | 70% | 86% | 6 | 11.2s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 50% | 6 | 5.8s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 13.9s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.8s |
| hinglish-cuda | wiki | ✅ | ✅ | 29% | 0% | 8 | 9.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 100% | 8 | 7.8s |
| llm-hallucination | academic | ✅ | ✅ | 88% | 93% | 8 | 8.5s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.0s |
| vector-db | all | ✅ | ✅ | 89% | 88% | 8 | 8.4s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| hn-rust | tech | ✅ | ✅ | 100% | 100% | 7 | 4.6s |
| hn-local-llm | tech | ✅ | ✅ | 92% | 100% | 8 | 10.8s |
| tcp-udp | wiki | ✅ | ✅ | 50% | 71% | 8 | 6.0s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 7 | 6.3s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 50% | 8 | 6.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 5.6s |
| zh-nvidia | wiki | ✅ | ✅ | 0% | – | 8 | 5.9s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 9.4s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
