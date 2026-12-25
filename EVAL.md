# Prajna benchmark

_Last run: 2026-12-25 18:00 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **85%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **73%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **6.5s / 16.8s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 11.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 3.0s |
| transformer-paper | all | ✅ | ✅ | 100% | 80% | 8 | 5.4s |
| rag | all | ✅ | ✅ | 94% | 100% | 8 | 8.3s |
| bm25 | wiki | ✅ | ✅ | 80% | 75% | 6 | 9.4s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 2.1s |
| photosynthesis | wiki | ✅ | ✅ | 60% | 100% | 8 | 7.0s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.3s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 6.6s |
| hinglish-cuda | wiki | ✅ | ✅ | 85% | 45% | 8 | 8.6s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 3.2s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 5.1s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 6.5s |
| vector-db | all | ✅ | ✅ | 71% | 100% | 8 | 14.4s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 86% | 8 | 12.0s |
| hn-rust | tech | ✅ | ✅ | 100% | 75% | 8 | 5.4s |
| hn-local-llm | tech | ✅ | ✅ | 75% | 89% | 8 | 11.4s |
| tcp-udp | wiki | ✅ | ✅ | 67% | 50% | 8 | 20.7s |
| inflation | wiki | ✅ | ✅ | 62% | 88% | 8 | 4.9s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 0% | 6 | 16.8s |
| es-moon | wiki | ✅ | ✅ | 50% | 0% | 8 | 6.5s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 6.8s |
| ar-moon | wiki | ✅ | ✅ | 0% | – | 6 | 4.5s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
