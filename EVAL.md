# Prajna benchmark

_Last run: 2026-12-24 18:00 UTC · mode: **NVIDIA NIM (24/24 answers by the LLM)** · 24 questions · runs automatically every day via GitHub Actions._

| Metric | Score | What it measures |
|---|---|---|
| Answer accuracy | **100%** | expected facts appear in the answer |
| Retrieval recall | **100%** | expected facts appear in retrieved sources |
| Citation coverage | **97%** | answer sentences carrying a [n] citation |
| Citation validity | **100%** | citations that point at a real source |
| Faithfulness (lexical) | **79%** | cited sentences supported by the cited passages |
| Latency p50 / p95 | **8.6s / 17.1s** | end-to-end, incl. live API calls |

## Per question

| id | focus | answer | sources | cites | faithful | sources used | time |
|---|---|---|---|---|---|---|---|
| nvidia-founded | wiki | ✅ | ✅ | 100% | 100% | 6 | 10.4s |
| cuda | wiki | ✅ | ✅ | 100% | 100% | 8 | 6.5s |
| transformer-paper | all | ✅ | ✅ | 100% | 100% | 8 | 4.5s |
| rag | all | ✅ | ✅ | 100% | 50% | 8 | 17.6s |
| bm25 | wiki | ✅ | ✅ | 80% | 100% | 6 | 10.1s |
| everest | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.5s |
| photosynthesis | wiki | ✅ | ✅ | 100% | 83% | 8 | 9.7s |
| gita-chapters | wiki | ✅ | ✅ | 100% | 100% | 6 | 1.6s |
| taj-mahal | wiki | ✅ | ✅ | 100% | 100% | 8 | 5.4s |
| isro-chandrayaan3 | wiki | ✅ | ✅ | 100% | 100% | 6 | 4.4s |
| hinglish-cuda | wiki | ✅ | ✅ | 80% | 25% | 8 | 14.8s |
| hindi-gandhi | wiki | ✅ | ✅ | 100% | 0% | 8 | 9.8s |
| llm-hallucination | academic | ✅ | ✅ | 100% | 100% | 8 | 4.4s |
| small-lms | academic | ✅ | ✅ | 100% | 100% | 8 | 10.1s |
| vector-db | all | ✅ | ✅ | 92% | 82% | 8 | 17.1s |
| dense-retrieval | academic | ✅ | ✅ | 100% | 100% | 8 | 8.1s |
| hn-rust | tech | ✅ | ✅ | 80% | 75% | 8 | 5.2s |
| hn-local-llm | tech | ✅ | ✅ | 100% | 100% | 8 | 3.9s |
| tcp-udp | wiki | ✅ | ✅ | 100% | 50% | 6 | 15.3s |
| inflation | wiki | ✅ | ✅ | 100% | 100% | 8 | 12.0s |
| ru-nvidia | wiki | ✅ | ✅ | 100% | 100% | 8 | 8.0s |
| es-moon | wiki | ✅ | ✅ | 100% | 25% | 8 | 8.7s |
| zh-nvidia | wiki | ✅ | ✅ | 100% | 0% | 8 | 7.2s |
| ar-moon | wiki | ✅ | ✅ | 100% | 100% | 8 | 13.1s |

History: [`backend/eval/results/history.csv`](backend/eval/results/history.csv). Questions: [`backend/eval/questions.jsonl`](backend/eval/questions.jsonl).
